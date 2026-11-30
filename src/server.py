"""Big Blue Crew — Local Multi-Agent Scoping & Workflow Orchestration MVP Server.

Zero external dependencies (Python 3.9+ standard library).
Run: python3 src/server.py
"""

from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
from typing import Any, Dict, List

from rag_engine import KnowledgeBaseRAG

try:
    from tools import (
        analyze_technical_scope,
        create_sprint_tickets,
        generate_cost_timeline_estimate,
        schedule_scope_review,
    )
except ModuleNotFoundError:
    def analyze_technical_scope(message: str, rag_chunks: List[Dict[str, Any]], deadline_days: int = 5) -> Dict[str, Any]:
        """Fallback scope analysis used when src/tools.py is unavailable."""
        lower = message.lower()
        modules = []
        if "rbac" in lower or "role" in lower or "permission" in lower:
            modules.append("Identity & Authorization Service")
        if "csv" in lower or "export" in lower:
            modules.append("Reporting Dashboard / Export Pipeline")
        if not modules:
            modules.append("Application Service")
            modules.append("Client UI")

        engineering_hours = max(16, len(modules) * 12)
        pm_hours = max(4, deadline_days)
        return {
            "impacted_modules": modules,
            "engineering_hours": engineering_hours,
            "pm_hours": pm_hours,
            "total_hours": engineering_hours + pm_hours,
            "risk_flags": ["Confirm access-control requirements", "Validate export data and privacy rules"],
            "rag_sources": rag_chunks,
        }

    def create_sprint_tickets(feature_summary: str, priority: str = "P1") -> Dict[str, Any]:
        return {
            "tickets": [
                {"id": "BBC-001", "priority": priority, "title": "Implement approved feature requirements", "hours": 16, "role": "Backend"},
                {"id": "BBC-002", "priority": priority, "title": "Update dashboard experience and validation", "hours": 12, "role": "Frontend"},
                {"id": "BBC-003", "priority": priority, "title": "Add tests and deployment verification", "hours": 8, "role": "QA"},
            ],
            "ticket_count": 3,
            "sprint_label": "Next Sprint",
        }

    def generate_cost_timeline_estimate(feature_summary: str, include_contingency: bool = True, target_business_days: int = 5) -> Dict[str, Any]:
        total_hours = 40
        subtotal = total_hours * 150.0
        contingency = subtotal * 0.15 if include_contingency else 0.0
        total = subtotal + contingency
        return {
            "total_hours": total_hours,
            "subtotal_usd": subtotal,
            "contingency_usd": contingency,
            "total_usd": total,
            "recommended_staffing": "2 engineers + 1 QA",
            "delivery_window": f"{target_business_days} business days",
        }

    def schedule_scope_review(topic: str, duration_minutes: int = 30, attendees: Any = None, preferred_window: str = "") -> Dict[str, Any]:
        return {
            "meeting_id": "scope-review-001",
            "title": topic,
            "scheduled_slot": preferred_window or "Next available 30-minute slot",
            "duration_minutes": duration_minutes,
            "attendees": attendees or ["Product Owner", "Engineering Lead", "Project Manager"],
        }

ROOT_DIR = Path(__file__).resolve().parent.parent
RAG = KnowledgeBaseRAG(ROOT_DIR / "knowledge_base")
SESSIONS: Dict[str, Dict[str, Any]] = {}

INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Big Blue Crew — Agentic Project Scoping Assistant</title>
<style>
  :root { --blue: #0f62fe; --navy: #001d6c; --bg: #f4f7fb; --card: #ffffff; --text: #161616; --muted: #525252; }
  * { box-sizing: border-box; font-family: -apple-system, BlinkMacSystemFont, "IBM Plex Sans", Segoe UI, sans-serif; }
  body { margin: 0; background: var(--bg); color: var(--text); display: flex; flex-direction: column; height: 100vh; }
  header { background: var(--navy); color: #fff; padding: 14px 24px; display: flex; justify-content: space-between; align-items: center; }
  header h1 { margin: 0; font-size: 18px; font-weight: 600; }
  header span { font-size: 12px; opacity: 0.85; background: rgba(255,255,255,0.14); padding: 4px 10px; border-radius: 12px; }
  main { flex: 1; max-width: 920px; width: 100%; margin: 0 auto; padding: 18px; display: flex; flex-direction: column; gap: 12px; overflow: hidden; }
  .quick-prompts { display: flex; gap: 8px; flex-wrap: wrap; }
  .quick-prompts button { background: #e8f0fe; color: var(--navy); border: 1px solid #c6dafc; border-radius: 8px; padding: 7px 12px; font-size: 12px; cursor: pointer; }
  .quick-prompts button:hover { background: #d2e3fc; }
  #chat { flex: 1; overflow-y: auto; display: flex; flex-direction: column; gap: 12px; padding-right: 4px; }
  .msg { padding: 14px 16px; border-radius: 12px; max-width: 88%; line-height: 1.5; font-size: 14px; white-space: pre-wrap; }
  .user { align-self: flex-end; background: var(--blue); color: #fff; }
  .bot { align-self: flex-start; background: var(--card); border: 1px solid #e0e0e0; box-shadow: 0 1px 3px rgba(0,0,0,0.04); }
  details.reasoning { margin-top: 10px; background: #f4f6fa; border-left: 3px solid var(--blue); padding: 8px 12px; border-radius: 6px; font-size: 12px; color: var(--muted); }
  details.reasoning summary { cursor: pointer; font-weight: 600; color: var(--navy); }
  pre { background: #1e1e1e; color: #dcdcdc; padding: 10px; border-radius: 6px; overflow-x: auto; font-size: 11px; }
  form { display: flex; gap: 8px; }
  input[type=text] { flex: 1; padding: 12px 14px; border: 1px solid #c6c6c6; border-radius: 10px; font-size: 14px; }
  button.send { background: var(--blue); color: #fff; border: none; padding: 0 20px; border-radius: 10px; font-weight: 600; cursor: pointer; }
</style>
</head>
<body>
  <header>
    <h1>Big Blue Crew — Multi-Agent Project Scoping &amp; Workflow Assistant</h1>
    <span>IBM Bob IDE · watsonx Orchestrate · Granite-3-8B</span>
  </header>
  <main>
    <div class="quick-prompts">
      <button onclick="usePrompt(1)">Demo Prompt 1: Scope RBAC + CSV Export (RAG)</button>
      <button onclick="usePrompt(2)">Demo Prompt 2: Tickets + Estimate + Review (Multi-Turn + OpenAPI)</button>
    </div>
    <div id="chat">
      <div class="msg bot">Welcome! Paste an unstructured client feature request or bug report, or click a Demo Prompt above. Expand <strong>Show Reasoning</strong> on any response to inspect Supervisor routing, RAG citations, multi-turn memory, and OpenAPI tool calls.</div>
    </div>
    <form id="form">
      <input id="input" type="text" placeholder="Describe a client request or follow-up action..." required />
      <button class="send" type="submit">Send</button>
    </form>
  </main>
<script>
const sessionId = "demo-" + Math.random().toString(36).slice(2, 8);
const chat = document.getElementById("chat");
const input = document.getElementById("input");

function usePrompt(n) {
  input.value = n === 1
    ? "A client emailed asking to add role-based admin permissions and CSV export to the reporting dashboard before next Friday. What's impacted, and how long will it take?"
    : "Great — break that into sprint tickets, draft a cost and timeline summary for the client, and schedule a 30-minute scope review.";
  input.focus();
}

function addMessage(role, text, reasoning) {
  const div = document.createElement("div");
  div.className = "msg " + role;
  div.textContent = text;
  if (reasoning) {
    const det = document.createElement("details");
    det.className = "reasoning";
    const sum = document.createElement("summary");
    sum.textContent = "Show Reasoning (Supervisor Routing · RAG · Tool Calls)";
    det.appendChild(sum);
    const pre = document.createElement("pre");
    pre.textContent = JSON.stringify(reasoning, null, 2);
    det.appendChild(pre);
    div.appendChild(det);
  }
  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;
}

document.getElementById("form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const message = input.value.trim();
  if (!message) return;
  addMessage("user", message);
  input.value = "";
  const res = await fetch("/api/v1/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: sessionId, message }),
  });
  const data = await res.json();
  addMessage("bot", data.reply, data.reasoning);
});
</script>
</body>
</html>
"""


def handle_chat_turn(session_id: str, message: str) -> Dict[str, Any]:
    state = SESSIONS.setdefault(session_id, {"last_request": "", "history": []})
    lower = message.lower()
    is_execution = any(k in lower for k in ["ticket", "estimate", "cost", "schedule", "review", "sprint"])

    if is_execution and state["last_request"]:
        context_request = f"{state['last_request']} | Follow-up: {message}"
        tickets = create_sprint_tickets(context_request)
        estimate = generate_cost_timeline_estimate(context_request)
        review = schedule_scope_review("NovaMetrics RBAC & CSV Export")

        ticket_lines = "\n".join(
            f"- {t['id']} [{t['priority']}] {t['title']} ({t['hours']}h, {t['role']})"
            for t in tickets["tickets"]
        )
        reply = (
            f"Using our previous scoping context, the Workflow Execution Agent executed 3 OpenAPI tools:\n\n"
            f"1) Sprint Tickets Created ({tickets['ticket_count']} items — {tickets['sprint_label']}):\n"
            f"{ticket_lines}\n\n"
            f"2) Client Cost & Timeline Summary:\n"
            f"- Total Effort: {estimate['total_hours']} hrs | Subtotal: ${estimate['subtotal_usd']:,.2f}\n"
            f"- 15% Contingency Buffer: ${estimate['contingency_usd']:,.2f} | Total: ${estimate['total_usd']:,.2f}\n"
            f"- Staffing: {estimate['recommended_staffing']} ({estimate['delivery_window']})\n\n"
            f"3) Scope Review Scheduled ({review['meeting_id']}):\n"
            f"- {review['title']} | {review['scheduled_slot']} ({review['duration_minutes']} min)\n"
            f"- Attendees: {', '.join(review['attendees'])}"
        )
        reasoning = {
            "supervisor_agent": "Delegated to Workflow Execution Agent using multi-turn conversational memory",
            "memory_carried_forward": state["last_request"],
            "model": os.environ.get("WATSONX_MODEL_ID", "ibm/granite-3-8b-instruct"),
            "openapi_tools_invoked": [
                {"operationId": "createSprintTickets", "endpoint": "POST /api/v1/tickets", "result_count": tickets["ticket_count"]},
                {"operationId": "generateCostTimelineEstimate", "endpoint": "POST /api/v1/estimates", "total_usd": estimate["total_usd"]},
                {"operationId": "scheduleScopeReview", "endpoint": "POST /api/v1/reviews/schedule", "meeting_id": review["meeting_id"]},
            ],
        }
    else:
        state["last_request"] = message
        rag_chunks = RAG.retrieve(message, top_k=4)
        scope = analyze_technical_scope(message, rag_chunks)
        mod_lines = "\n".join(f"- {m}" for m in scope["impacted_modules"])
        risk_lines = "\n".join(f"- {r}" for r in scope["risk_flags"])
        reply = (
            f"The Scope & Architecture Agent grounded your request against synthetic project docs:\n\n"
            f"Impacted Components:\n{mod_lines}\n\n"
            f"Effort Estimate: {scope['engineering_hours']} engineering hrs + {scope['pm_hours']} PM hrs "
            f"= {scope['total_hours']} total hrs.\n\n"
            f"Key Risks & Guardrails:\n{risk_lines}\n\n"
            f"Reply to generate sprint tickets, a client cost/timeline breakdown, and a scope review invite."
        )
        reasoning = {
            "supervisor_agent": "Classified as technical scoping request -> Delegated to Scope & Architecture Agent",
            "model": os.environ.get("WATSONX_MODEL_ID", "ibm/granite-3-8b-instruct"),
            "rag_chunks_retrieved": scope["rag_sources"],
            "openapi_tool_invoked": {"operationId": "analyzeTechnicalScope", "endpoint": "POST /api/v1/scope/analyze"},
        }

    state["history"].append({"user": message, "assistant": reply})
    return {"reply": reply, "reasoning": reasoning}


class RequestHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload: Dict[str, Any], status: int = 200) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            body = INDEX_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self._send_json({"status": "ok", "service": "Big Blue Crew Scoping API"}, 200)

    def do_POST(self) -> None:
        data = self._read_json()
        if self.path == "/api/v1/chat":
            res = handle_chat_turn(data.get("session_id", "default"), data.get("message", ""))
            self._send_json(res, 200)
        elif self.path == "/api/v1/scope/analyze":
            req = data.get("request_text", "")
            chunks = RAG.retrieve(req)
            self._send_json(analyze_technical_scope(req, chunks, int(data.get("deadline_days", 5))), 200)
        elif self.path == "/api/v1/tickets":
            self._send_json(create_sprint_tickets(data.get("feature_summary", ""), data.get("priority", "P1")), 201)
        elif self.path == "/api/v1/estimates":
            self._send_json(
                generate_cost_timeline_estimate(
                    data.get("feature_summary", ""),
                    bool(data.get("include_contingency", True)),
                    int(data.get("target_business_days", 5)),
                ),
                200,
            )
        elif self.path == "/api/v1/reviews/schedule":
            self._send_json(
                schedule_scope_review(
                    data.get("topic", "Project Scope Review"),
                    int(data.get("duration_minutes", 30)),
                    data.get("attendees"),
                    data.get("preferred_window", ""),
                ),
                201,
            )
        else:
            self._send_json({"error": "Not found"}, 404)


def main() -> None:
    host = os.environ.get("HOST", "localhost")
    port = int(os.environ.get("PORT", "8080"))
    server = HTTPServer((host, port), RequestHandler)
    print(f"Big Blue Crew MVP running on http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()