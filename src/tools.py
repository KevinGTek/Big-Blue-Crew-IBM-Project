"""OpenAPI tool implementations for Big Blue Crew Workflow Execution Agent."""

from datetime import datetime, timedelta
from typing import Any, Dict, List


RATES_USD = {
    "Senior Full-Stack Engineer": 125,
    "Frontend Engineer": 105,
    "QA & Security Engineer": 95,
    "Technical Project Manager": 110,
}


def detect_features(request_text: str) -> Dict[str, bool]:
    lower = request_text.lower()
    return {
        "rbac": any(k in lower for k in ["role", "rbac", "admin", "permission", "access"]),
        "csv_export": any(k in lower for k in ["csv", "export", "download", "report"]),
        "billing": any(k in lower for k in ["billing", "webhook", "invoice", "subscription"]),
        "tight_deadline": any(k in lower for k in ["friday", "urgent", "asap", "next week", "5 day"]),
    }


def analyze_technical_scope(request_text: str, rag_chunks: List[Dict[str, str]], deadline_days: int = 5) -> Dict[str, Any]:
    flags = detect_features(request_text)
    modules: List[str] = []
    risks: List[str] = []
    hours = 0

    if flags["rbac"]:
        modules.extend([
            "services/auth (RBAC middleware & route guards)",
            "db/migrations (roles, permissions & user_roles tables)",
            "apps/web/src/context/AuthContext.tsx (role-gated UI)",
            "services/audit (admin permission audit_events)",
        ])
        hours += 22
        risks.append("Requires backward-compatible default role seeding so existing user sessions do not break.")

    if flags["csv_export"]:
        modules.extend([
            "services/reporting/exporters/ (streaming CSV serializer)",
            "services/api/routes/reports.py (GET /api/v1/reports/export?format=csv)",
            "apps/web/src/components/ExportToolbar.tsx (UI trigger & loading state)",
        ])
        hours += 14
        risks.append("Must sanitize CSV cells starting with =, +, -, or @ to prevent CSV formula injection.")

    if flags["billing"]:
        modules.append("services/billing & services/api/routes/billing.py")
        hours += 10

    if hours == 0:
        modules.append("services/api & apps/web (general feature scoping)")
        hours = 12

    pm_hours = 4
    total_hours = hours + pm_hours
    if flags["tight_deadline"] or deadline_days <= 5:
        risks.append(
            f"Tight deadline ({deadline_days} business days): {total_hours} total hours exceeds single-developer "
            "weekly capacity (30 hrs/wk). Parallelizing 2 engineers + QA is required."
        )
    if hours > 16 or flags["rbac"]:
        risks.append("Per sprint_and_qa_standards.md, scope >16 hrs or auth changes require a 30-min Scope Review.")

    return {
        "impacted_modules": modules,
        "engineering_hours": hours,
        "pm_hours": pm_hours,
        "total_hours": total_hours,
        "risk_flags": risks,
        "rag_sources": sorted({f"{c['source']} ({c['section']})" for c in rag_chunks}),
    }


def create_sprint_tickets(feature_summary: str, priority: str = "P1") -> Dict[str, Any]:
    flags = detect_features(feature_summary)
    tickets: List[Dict[str, Any]] = []
    seq = 101

    if flags["rbac"]:
        tickets.extend([
            {
                "id": f"NMP-{seq}",
                "title": "Add RBAC schema migrations (roles, permissions, user_roles)",
                "module": "db/migrations",
                "role": "Senior Full-Stack Engineer",
                "hours": 4,
                "priority": "P0",
                "acceptance_criteria": [
                    "Alembic migration creates roles, permissions, and user_roles tables cleanly.",
                    "Default member role seeds automatically for existing accounts without session breakage.",
                ],
            },
            {
                "id": f"NMP-{seq + 1}",
                "title": "Implement RBAC route-guard middleware and audit logging",
                "module": "services/auth & services/audit",
                "role": "Senior Full-Stack Engineer",
                "hours": 8,
                "priority": "P0",
                "acceptance_criteria": [
                    "Admin endpoints enforce admin:manage permission and return HTTP 403 for non-admins.",
                    "Every role update emits an audit_events record with actor_id and timestamp.",
                ],
            },
            {
                "id": f"NMP-{seq + 2}",
                "title": "Build admin role-management UI and AuthContext guards",
                "module": "apps/web/src/context/AuthContext.tsx",
                "role": "Frontend Engineer",
                "hours": 6,
                "priority": priority,
                "acceptance_criteria": [
                    "Admin controls render only for users with admin role.",
                    "Unauthorized direct route navigation redirects cleanly with permission notice.",
                ],
            },
        ])
        seq += 3

    if flags["csv_export"]:
        tickets.extend([
            {
                "id": f"NMP-{seq}",
                "title": "Build streaming CSV exporter with formula-injection sanitization",
                "module": "services/reporting/exporters/",
                "role": "Senior Full-Stack Engineer",
                "hours": 5,
                "priority": priority,
                "acceptance_criteria": [
                    "Streams 10,000+ rows without exhausting memory.",
                    "Cells starting with =, +, -, or @ are sanitized against CSV injection.",
                ],
            },
            {
                "id": f"NMP-{seq + 1}",
                "title": "Expose GET /api/v1/reports/export?format=csv with RBAC check",
                "module": "services/api/routes/reports.py",
                "role": "Senior Full-Stack Engineer",
                "hours": 3,
                "priority": priority,
                "acceptance_criteria": [
                    "Endpoint verifies reports:export permission before streaming response.",
                    "Export invocation writes an audit_events entry.",
                ],
            },
            {
                "id": f"NMP-{seq + 2}",
                "title": "Add Reporting Dashboard Export CSV toolbar & loading state",
                "module": "apps/web/src/components/ExportToolbar.tsx",
                "role": "Frontend Engineer",
                "hours": 3,
                "priority": priority,
                "acceptance_criteria": [
                    "Export CSV button displays progress indicator and handles API errors gracefully.",
                ],
            },
        ])
        seq += 3

    tickets.append(
        {
            "id": f"NMP-{seq}",
            "title": "Execute RBAC access-control matrix & CSV security QA suite",
            "module": "services/auth & services/reporting",
            "role": "QA & Security Engineer",
            "hours": 7 if (flags["rbac"] and flags["csv_export"]) else 4,
            "priority": "P0",
            "acceptance_criteria": [
                "Automated negative tests pass for unauthorized role escalation attempts.",
                "CSV sanitization and large-dataset download regression tests pass in CI.",
            ],
        }
    )

    return {
        "sprint_label": "Sprint 14 — NovaMetrics Client Deliverables",
        "ticket_count": len(tickets),
        "tickets": tickets,
    }


def generate_cost_timeline_estimate(
    feature_summary: str, include_contingency: bool = True, target_business_days: int = 5
) -> Dict[str, Any]:
    ticket_bundle = create_sprint_tickets(feature_summary)
    role_hours: Dict[str, float] = {
        "Senior Full-Stack Engineer": 0,
        "Frontend Engineer": 0,
        "QA & Security Engineer": 0,
        "Technical Project Manager": 4,
    }
    for t in ticket_bundle["tickets"]:
        role_hours[t["role"]] = role_hours.get(t["role"], 0) + t["hours"]

    line_items = []
    subtotal = 0.0
    eng_subtotal = 0.0
    for role, hrs in role_hours.items():
        if hrs <= 0:
            continue
        rate = RATES_USD[role]
        cost = round(hrs * rate, 2)
        subtotal += cost
        if role != "Technical Project Manager":
            eng_subtotal += cost
        line_items.append({"role": role, "hours": hrs, "rate_usd": rate, "subtotal_usd": cost})

    contingency = round(eng_subtotal * 0.15, 2) if include_contingency else 0.0
    total = round(subtotal + contingency, 2)
    total_hrs = sum(item["hours"] for item in line_items)

    return {
        "line_items": line_items,
        "total_hours": total_hrs,
        "subtotal_usd": round(subtotal, 2),
        "contingency_usd": contingency,
        "total_usd": total,
        "recommended_staffing": "2-Developer Squad (1 Senior Full-Stack + 1 Frontend + part-time QA & PM)",
        "delivery_window": f"{target_business_days} business days (parallelized backend/frontend tracks)",
    }


def schedule_scope_review(
    topic: str,
    duration_minutes: int = 30,
    attendees: List[str] = None,
    preferred_window: str = "",
) -> Dict[str, Any]:
    next_day = (datetime.now() + timedelta(days=1)).strftime("%A, %B %d, %Y")
    slot = preferred_window or f"{next_day}, 10:00 AM - 10:30 AM EST"
    return {
        "meeting_id": "REV-2026-1130",
        "title": f"Scope & Timeline Review: {topic}",
        "scheduled_slot": slot,
        "duration_minutes": duration_minutes,
        "attendees": attendees or ["Technical Project Manager", "Senior Full-Stack Engineer", "Client Stakeholder"],
        "agenda": [
            "Confirm RBAC permission matrix and default role migration strategy",
            "Sign off on CSV export security sanitization & streaming limits",
            "Approve itemized cost/timeline estimate and 2-developer staffing plan",
        ],
    }
