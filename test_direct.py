import os,tempfile
with tempfile.TemporaryDirectory() as d:
    os.environ["POLICY_DB"]=os.path.join(d,"test.db")
    os.environ.pop("OPENAI_API_KEY",None)
    import main as m
    p=m.upload(m.Upload(title="External policy",text=m.SAMPLE,source=m.SOURCE),"submitter")["id"]
    assert len(m.check(p,"submitter")["findings"])==5
    m.route(p,"submitter")
    try:
        m.decide(p,m.Decision(decision="approved",reason="test"),"submitter")
        raise AssertionError("Unauthorized approval")
    except m.HTTPException as e: assert e.status_code==403
    for u in ["it","hr","legal"]: m.review(p,m.Review(comment="Need changes",decision="changes_required"),u)
    m.decide(p,m.Decision(decision="revision_required",reason="Complete requirements"),"approver")
    m.revise(p,m.Upload(title="Updated policy",text="Manager approval, MFA, authorized equipment, report security incidents, protect confidential information."),"submitter")
    m.check(p,"submitter");m.route(p,"submitter")
    for u in ["it","hr","legal"]: m.review(p,m.Review(comment="Verified manually",decision="accept"),u)
    assert m.decide(p,m.Decision(decision="approved",reason="Verified"),"approver")["status"]=="approved"
    print("PASS: direct backend workflow")
