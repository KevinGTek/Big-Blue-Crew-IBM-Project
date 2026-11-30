NovaMetrics Portal — Synthetic System Architecture Reference
Compliance Note: 100% synthetic project documentation for RAG grounding. Contains zero real client data or PII.
Application Overview
NovaMetrics Portal is a fictional B2B analytics web application built for small-to-midsize digital agency clients.

Frontend: React 18 + TypeScript + Tailwind CSS (apps/web)
Backend API: Python FastAPI REST service (services/api)
Database: PostgreSQL 15 with Alembic migrations (db/migrations)
Auth & Sessions: JWT access tokens + Redis session cache (services/auth)
Reporting Engine: Async query builder and chart renderer (services/reporting)
Core Modules & Dependencies
1. Authentication & Authorization (services/auth)
Current State: Supports basic authenticated users (member role only). No fine-grained Role-Based Access Control (RBAC) table or permission middleware exists yet.
Dependencies: db/migrations (requires roles, permissions, and user_roles tables), services/api/middleware/auth.py (route guards), apps/web/src/context/AuthContext.tsx (UI conditional rendering).
Risk Notes: Any RBAC change requires backward-compatible default role seeding so existing sessions do not break.
2. Reporting Dashboard (apps/web/src/pages/ReportingDashboard.tsx & services/reporting)
Current State: Renders interactive KPI charts and paginated HTML tables via GET /api/v1/reports/query. Currently has no CSV or PDF export endpoint.
Dependencies: services/reporting/exporters/ (new streaming CSV serializer needed for datasets >10,000 rows), services/api/routes/reports.py (new GET /api/v1/reports/export?format=csv endpoint), apps/web/src/components/ExportToolbar.tsx (download trigger + loading state), and services/auth (permission check reports:export and admin:manage).
Risk Notes: Must sanitize CSV cells starting with =, +, -, or @ to prevent CSV formula injection.
3. Client Billing & Webhooks (services/billing)
Current State: Handles subscription plan tiers and webhook retries.
Dependencies: services/api/routes/billing.py, db/migrations.
4. Notification & Audit Logging (services/audit)
Current State: Logs login events and plan changes to audit_events table.
Dependencies: Any new admin permission change or bulk data export must emit an audit_events record (actor_id, action, timestamp, resource).