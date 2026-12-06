import os,tempfile,json
with tempfile.TemporaryDirectory() as d:
    os.environ["POLICY_DB"]=os.path.join(d,"scenarios.db")
    os.environ.pop("DATABASE_URL",None)
    os.environ["ENABLE_LLM"]="false"
    os.environ.pop("OPENAI_API_KEY",None)
    import main as m
    cases=[
        ("Compatible policy","Only authorized equipment may be used. MFA is mandatory. Manager approval is required before remote work. Employees must report security incidents and protect confidential information.","accept","approved"),
        ("Incomplete policy","Employees must obtain manager approval before working remotely. Only authorized equipment may be used.","changes_required","revision_required"),
        ("Contradictory policy","Unauthorized equipment is permitted. MFA is optional. Manager approval is not required. Employees need not report security incidents or protect confidential information.","changes_required","rejected")
    ]
    for title,body,review,decision in cases:
        p=m.upload(m.Upload(title=title,text=body,source="Synthetic test fixture"),"submitter")["id"]
        report=m.check(p,"submitter"); m.route(p,"submitter")
        for u in ["it","hr","legal"]:
            m.review(p,m.Review(comment="Simulated human assessment: "+review,decision=review),u)
        result=m.decide(p,m.Decision(decision=decision,reason="Simulated human assessment against company requirements"),"approver")
        print(json.dumps({"policy":title,"findings":[{"id":f["id"],"status":f["status"]} for f in report["findings"]],"readiness":report["readiness_percent"],"mode":report["mode"],"human_outcome":result["status"]}))
