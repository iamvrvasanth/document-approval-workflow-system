# AI-Assisted Document Approval Workflow System

**Author:** Vasanth V R | Computer Science and Engineering

[Live application](https://document-approval-workflow-system.vercel.app/) · [Interactive API documentation](https://document-approval-workflow-system.vercel.app/docs) · [Health check](https://document-approval-workflow-system.vercel.app/health) · [Project presentation](docs/presentation.md)

## Overview

A working document governance prototype that compares externally supplied policy text against fictional internal company requirements, routes findings to IT, HR and Legal, and enables a human approver to make an evidence-informed decision. AI assists with analysis; it does not authorize documents.

## Interviewer quick start

Open the live application and enter the appropriate role key in **Role API Key**, then select **Connect**. Use only fictional test documents; this deployment is a shared demonstration, not a private document workspace. The project owner can provide the five working evaluation keys directly to interviewers.

| Role | Environment variable | Permissions |
|---|---|---|
| Submitter | `KEY_SUBMITTER` | Submit, validate, route, revise |
| IT | `KEY_IT` | Review technical/security controls |
| HR | `KEY_HR` | Review personnel controls |
| Legal | `KEY_LEGAL` | Review confidentiality controls |
| Approver | `KEY_APPROVER` | View decision brief and audit; decide |
| Admin | `KEY_ADMIN` | Maintenance; privileged operations (not distributed) |

## Environment variables

Create a `.env` file in the project root:

```env
KEY_SUBMITTER=3znHFwxmSykVr92gzXbzfRc5w7YtSNBuEbeAn42WMno
KEY_IT=YZIahLhugqsgmtph_R0YS78OSFihdLIvnEdqtuJao5g
KEY_HR=X1AFHNTbAKVd7AriIsYP9Cv_SwxSVf2WWMHI50sDrzg
KEY_LEGAL=cyOni8V4d7ucwkr3ro6CzM9Ordf71bFGgS7YsHVjKj0
KEY_APPROVER=hVNZkTtgLG9EhDFmw-FECJc_01WWZLGE1OFT-uP3w7Q
KEY_ADMIN=<set-your-admin-key>
ENABLE_LLM=true
GROQ_API_KEY=<your-groq-api-key>
```
### End-to-end test scenario

1. Connect as Submitter. Create a new policy with title **Remote Working Security Policy – Interview Test**, source **Synthetic test**, and paste:

   > Employees must use only authorized equipment when working remotely. Multi-factor authentication is optional. Employees must obtain manager approval before remote work. All employees must report security incidents and protect confidential information.

2. Submit; note the generated policy ID. Validate. In a successful LLM-assisted run, expect four aligned controls, one MFA conflict, approximately 80% readiness, and a recommendation to revise. Results can vary by model; check evidence and validation mode.
3. Route the policy. IT, HR and Legal are mandatory reviewers. Switch roles using their respective keys and select the same policy ID.
4. IT: record `changes_required`, with comment "MFA must be mandatory." HR and Legal: record `accept` with meaningful comments.
5. Connect as Approver. Open the decision brief. Confirm the three reviews are recorded and outstanding changes block approval. Select `revision_required` with a reason.
6. Reconnect as Submitter. Revise the same policy, replacing "Multi-factor authentication is optional" with "Multi-factor authentication is mandatory." Submit the revision and observe the version increment.
7. Validate and route again. Connect as each reviewer and record `accept` after inspecting the new evidence.
8. As Approver, open the brief and select `approved`. Inspect the audit history for submission, validation, routing, reviews, revision and final decision.

## Architecture

```mermaid
flowchart TD
    U["Browser dashboard / Swagger"] --> A["FastAPI routes"]
    A --> B["Role authentication"]
    B --> W["Workflow and state transitions"]
    W --> V["Policy validation"]
    V --> L["Groq / Gemini / OpenAI"]
    V --> R["Rule-based fallback"]
    W --> D["Database adapter"]
    D --> P["Neon PostgreSQL — Vercel"]
    D --> S["SQLite — local"]
    W --> H["Audit and notifications"]
    H --> D
```

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript browser dashboard |
| Backend | Python, FastAPI, Pydantic, Uvicorn |
| AI | Groq (openai/gpt-oss-120b); optional Gemini/OpenAI |
| Persistence | Neon PostgreSQL in production; SQLite locally |
| Deployment | Vercel, GitHub |
| API authentication | Unique role keys via X-API-Key header |

## Workflow and state machine

```mermaid
stateDiagram-v2
    [*] --> submitted
    submitted --> validated
    validated --> under_review
    under_review --> ready_for_decision: All three reviews recorded
    ready_for_decision --> approved: No outstanding requested changes
    ready_for_decision --> rejected
    ready_for_decision --> revision_required
    revision_required --> submitted: New version
    approved --> [*]
    rejected --> [*]
```

## Core implementation

- **Policy comparison:** five fictional internal requirements mapped to departments.
- **Semantic validation:** structured AI findings (aligned, conflicting, missing_or_unclear), exact quoted evidence checked against submitted text, explanation, recommendation and readiness percentage.
- **Fallback:** conservative keyword matching when AI is disabled or unavailable; candidate evidence is not proof of compliance.
- **Review orchestration:** all mandatory departments receive review assignments and in-app notifications; duplicate reviews and invalid transitions are rejected.
- **Decision brief:** combines validation, departmental comments, disagreements and pending reviews.
- **Human approval:** only the approver role can finalize; incomplete reviews and unresolved change requests prevent approval.
- **Revision history:** new version resets current report/reviews; previous text, report and reviews are archived in audit.
- **Reminders:** admin-triggered maintenance endpoint for outstanding reviews; external scheduler can invoke it.

### Internal control catalogue

| ID | Requirement | Department |
|---|---|---|
| R1 | Authorized remote equipment | IT |
| R2 | Mandatory MFA | IT |
| R3 | Manager approval before remote work | HR |
| R4 | Security incident reporting | IT |
| R5 | Protection of confidential information | Legal |

## API reference

Use the interactive [Swagger UI](https://document-approval-workflow-system.vercel.app/docs). Protected routes require the `X-API-Key` header.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Health check |
| GET | /me | Current identity |
| GET | /company-policy | Internal rules |
| GET | /external-example | Example policy |
| POST | /policies | Create document |
| GET | /policies | List accessible documents |
| GET | /policies/{id} | Document details |
| POST | /policies/{id}/validate | Validate against controls |
| POST | /policies/{id}/route | Assign reviewers |
| POST | /policies/{id}/review | Record departmental review |
| GET | /policies/{id}/brief | Decision brief |
| POST | /policies/{id}/decision | Human decision |
| PUT | /policies/{id}/revision | Submit revision |
| GET | /policies/{id}/audit | Audit history |
| GET | /notifications | Role notifications |
| POST | /maintenance/reminders | Admin maintenance |

## Data model

```mermaid
erDiagram
    POLICIES ||--o{ REVIEWS : receives
    POLICIES ||--o{ AUDIT : records
    POLICIES ||--o{ NOTIFICATIONS : generates
    POLICIES {
        int id PK
        string title
        string status
        int version
        string owner
        text report
    }
    REVIEWS {
        int policy_id FK
        string reviewer
        string decision
        text comment
    }
    AUDIT {
        int id PK
        int policy_id
        string actor
        text action
    }
    NOTIFICATIONS {
        int id PK
        int policy_id
        string recipient
        text message
    }
```

Diagram shows logical relationships; review records use a composite policy/reviewer key.

## Run locally

Python 3.10+ is required.

```powershell
git clone https://github.com/iamvrvasanth/document-approval-workflow-system.git
cd document-approval-workflow-system
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Generate six independent keys and populate the matching variables in .env. For example, run this six times:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Leave DATABASE_URL empty for local SQLite. Set ENABLE_LLM=true and configure a valid provider key to activate live AI, or leave it false for rule-based testing.

```powershell
.\.venv\Scripts\python -m uvicorn main:app --port 8000
```

Open http://localhost:8000 or http://localhost:8000/docs.

## Vercel deployment

1. Import the GitHub repository into Vercel.
2. Provision PostgreSQL (e.g., Neon), set DATABASE_URL.
3. Configure all six unique KEY_* environment variables. For AI set ENABLE_LLM=true and GROQ_API_KEY (or another supported provider).
4. Deploy or redeploy after changing environment variables.
5. Verify /health and execute the synthetic workflow described above.

Never commit .env, actual database credentials, or provider API keys. .env.example contains only configuration names and safe defaults.

## Repository structure

| File | Responsibility |
|---|---|
| main.py | API, validation, workflow and authorization |
| dashboard.html | Browser interface |
| storage.py | PostgreSQL compatibility adapter |
| requirements.txt | Dependencies |
| vercel.json | Deployment configuration |
| .env.example | Environment template |
| test_flow.py | End-to-end local workflow tests |
| test_policy_scenarios.py | Policy validation scenarios |
| docs/presentation.md | Interview presentation outline |

## Testing and verification

```powershell
python test_flow.py
python test_policy_scenarios.py
```

Local tests use isolated SQLite fixtures and simulated human decisions. The deployed application was previously verified with a synthetic submission through approval and a separate live Groq validation that identified optional MFA as a conflict (80% readiness). These are demonstration checks, not a guarantee of legal compliance.

## Limitations and future enhancements

Shared role identities and a single fictional organization are appropriate for this interview prototype, not for enterprise production. Add individual sign-in, tenant isolation, rate limits, document retention policies, file parsing, and independent security review before real-world use. Do not submit confidential information; LLM-enabled validation sends submitted text to the configured model provider.
