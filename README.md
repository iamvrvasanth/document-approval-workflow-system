# Policy Approval Backend

API-only local prototype. Python 3.10+, FastAPI, SQLite; optional OpenAI semantic validation. No frontend.
Company rules are fictional; the external example is a paraphrase of UK DWP remote working security policy, not a full downloaded policy.

## Start in PowerShell
cd backend
python -m pip install -r requirements.txt
$env:KEY_SUBMITTER = "local-submit-secret"
$env:KEY_IT = "local-it-secret"
$env:KEY_HR = "local-hr-secret"
$env:KEY_LEGAL = "local-legal-secret"
$env:KEY_APPROVER = "local-approver-secret"
$env:KEY_ADMIN = "local-admin-secret"
# Optional: set OPENAI_API_KEY and OPENAI_MODEL to enable semantic comparison.
# Enable only for documents authorized for transmission to the model provider.
python -m uvicorn main:app --host 127.0.0.1 --port 8000
Open http://127.0.0.1:8000/docs for interactive Swagger API testing. Use X-API-Key in each request.

## Flow
GET /company-policy and /external-example
POST /policies: title, text, source (paste external policy content)
POST /policies/{id}/validate
POST /policies/{id}/route
POST /policies/{id}/review with each IT, HR, Legal key: comment, decision (accept or changes_required)
GET /policies/{id}/brief
POST /policies/{id}/decision as approver: decision (approved/rejected/revision_required), reason
PUT /policies/{id}/revision if requested; repeat validation and reviews.
GET /notifications for assigned user's inbox.
POST /maintenance/reminders as admin (invoke periodically with an external scheduler).
GET /policies/{id}/audit as admin or approver.

## Test
python test_flow.py

## Limits
Demo single company, fixed control owners, SQLite, API keys and local inbox only. External content is pasted, not fetched automatically. Baseline matches candidate evidence only; it cannot certify compliance. Optional LLM comparison has not been live tested. No production authentication, email delivery, PDF parsing, scheduled worker, LangGraph, tenant isolation or semantic feedback summarization yet. Brief includes original comments and disagreement based on reviewer decisions. Human approval never occurs automatically. Do not deploy as-is to production.

## Gemini configuration
Set GEMINI_API_KEY and optionally GEMINI_MODEL (default: gemini-2.5-flash) in the environment before starting the server. Gemini takes precedence over Groq and OpenAI. Never commit API keys. Live LLM validation is unverified; inspect mode to distinguish llm_assisted from rule_based_fallback.

Run python test_policy_scenarios.py for simulated human approval, revision and rejection scenarios.
