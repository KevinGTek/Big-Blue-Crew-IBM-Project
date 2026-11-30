Sprint Planning, Ticket & QA Standards
Compliance Note: 100% synthetic engineering standards for RAG grounding.
Sprint Ticket Structure
Every generated sprint ticket must include:

Ticket ID: Prefix NMP- followed by sequential number (e.g., NMP-101).
Title: Action-oriented summary under 80 characters.
Component / Module: Exact path from system_architecture.md.
Priority: P0 (Blocker), P1 (High), P2 (Medium), or P3 (Low).
Estimated Hours & Owner Role: Derived from estimation_and_rate_card.md.
Acceptance Criteria: 2–3 testable pass/fail checks.
Definition of Done (DoD)
Unit and integration tests passing in CI.
Security checklist verified (RBAC negative tests for unauthorized roles; CSV formula-injection tests for exports).
Audit log event emitted for all admin and export actions.
Peer code review completed (including automated /review check in IBM Bob IDE).
Scope-Change & Client Review Policy
Any client request exceeding 16 engineering hours or impacting authentication/permissions requires a 30-minute Scope & Timeline Review with the Technical Project Manager and client stakeholder before sprint commitment.
Client-facing cost summaries must itemize engineering hours, QA/security hours, PM coordination, optional contingency buffer, and delivery risks clearly.