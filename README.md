# Document Approval Workflow System

FastAPI workflow with a browser dashboard, role-isolated API access, evidence comparison, mandatory IT/HR/Legal reviews, decision brief, human decision, revision history, notifications and audit trail.

## Run locally
Python 3.10+:
```powershell
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn main:app --port 8000
```
Before starting, populate .env with six different strong role keys. Open http://localhost:8000 (dashboard) or /docs (Swagger). SQLite is the local default. No secrets are committed. Use only synthetic or authorized documents. ENABLE_LLM=true explicitly enables transmission to the configured model provider; without it the conservative rule-based evidence matcher runs.

## Vercel
Import this repository in Vercel. Provision a PostgreSQL database and set DATABASE_URL and all six KEY_* variables in Vercel project environment settings. Optional Gemini/Groq/OpenAI configuration mirrors .env.example. Deploy; the dashboard works at the deployment root. Never use ephemeral SQLite in production. Share role keys securely with authorized reviewers, not in the repository. Do not publish real confidential policies. A scheduler can invoke POST /maintenance/reminders with the admin key.

## Workflow
Submit → validate → route → IT/HR/Legal review → decision brief → human decision. Requested revisions must be submitted before validation can restart; previous evidence and reviews are archived in audit. A reviewer cannot approve the document and approval is blocked when changes are outstanding.

## Tests
Run python test_flow.py and python test_policy_scenarios.py. These use isolated SQLite fixtures and simulated human decisions. PostgreSQL and live LLM integration require provisioned services. Evidence matching is not compliance certification. This is a single-company interview demonstration, not an enterprise identity or legal compliance service.
