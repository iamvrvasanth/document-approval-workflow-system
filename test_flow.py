import os, tempfile, unittest
from fastapi.testclient import TestClient
with tempfile.TemporaryDirectory() as directory:
    os.environ["POLICY_DB"]=os.path.join(directory,"test.db")
    for user in ["submitter","it","hr","legal","approver","admin"]:
        os.environ["KEY_"+user.upper()]="test-"+user
    os.environ.pop("DATABASE_URL",None)
    os.environ["ENABLE_LLM"]="false"
    os.environ.pop("OPENAI_API_KEY",None)
    from main import app
    client=TestClient(app)
    def h(user): return {"X-API-Key":"test-"+user}
    def post(path,user,data=None):
        r=client.post(path,headers=h(user),json=data)
        assert r.status_code in (200,201),r.text
        return r.json()
    sample=client.get("/external-example",headers=h("submitter")).json()
    p=post("/policies","submitter",{"title":"Remote policy",**sample})["id"]
    report=post(f"/policies/{p}/validate","submitter")
    assert len(report["findings"])==5
    post(f"/policies/{p}/route","submitter")
    assert client.post(f"/policies/{p}/decision",headers=h("submitter"),json={"decision":"approved","reason":"test"}).status_code==403
    assert client.post(f"/policies/{p}/decision",headers=h("approver"),json={"decision":"approved","reason":"test"}).status_code==409
    for user in ["it","hr","legal"]:
        post(f"/policies/{p}/review",user,{"comment":"Reviewed; changes required","decision":"changes_required"})
    post(f"/policies/{p}/decision","approver",{"decision":"revision_required","reason":"Address missing requirements"})
    r=client.put(f"/policies/{p}/revision",headers=h("submitter"),json={"title":"Updated policy","text":"Manager approval and MFA required. Authorized equipment required. Report security incidents and protect confidential information."})
    assert r.status_code==200,r.text
    post(f"/policies/{p}/validate","submitter")
    post(f"/policies/{p}/route","submitter")
    for user in ["it","hr","legal"]:
        post(f"/policies/{p}/review",user,{"comment":"Manually checked against company policy","decision":"accept"})
    assert post(f"/policies/{p}/decision","approver",{"decision":"approved","reason":"Human verified company rules"})["status"]=="approved"
    print("PASS: submission, validation, routing, authorization, revisions and final human approval")
