# Project presentation — Document Approval Workflow System

## 1. Problem
Manual external-policy assessment leads to fragmented reviews, inconsistent evidence and slow decisions.

## 2. Solution
A FastAPI application combining policy comparison, department-specific reviews and human-controlled final decisions.

## 3. Architecture
Browser dashboard → FastAPI → Neon PostgreSQL; FastAPI → Groq LLM (optional). Local SQLite supports development.

## 4. Validation
Five fictional company controls: authorized equipment, mandatory MFA, manager approval, incident reporting and confidentiality. AI returns structured findings and exact evidence; fallback identifies candidate evidence.

## 5. Workflow
Submission → validation → IT/HR/Legal review → decision brief → approval, rejection or revision. Revision repeats the workflow with version history.

## 6. Security
Unique role API keys, environment variables, role checks, transactional updates and audit events. AI never makes final decisions.

## 7. Demonstration
Submit a policy with optional MFA; examine the conflict; request revision; change MFA to mandatory; revalidate and obtain all three reviews; approve.

## 8. Deployment and testing
Vercel hosts the dashboard/API; Neon stores persistent records; Groq provides semantic validation. Automated local scenario tests and live synthetic workflow checks demonstrate implementation.

## 9. Limitations and future work
Single-company demo with shared role identities; production would require individual accounts, rate limits, tenant isolation and retention controls.
