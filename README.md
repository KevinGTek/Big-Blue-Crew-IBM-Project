Big Blue Crew — Autonomous Multi-Agent Project Scoping & Workflow Orchestration
IBM SkillsBuild AI Experiential Learning Lab (US Fall 2026) — Bring Your Own Challenge
Team: Big Blue Crew | Team Lead: Kevin Garcia (garck43@mail.broward.edu)
Overview & Problem Statement
Small-to-midsize digital agencies, freelance full-stack developers, and technical project managers spend hours manually translating unstructured client emails, scope changes, and bug reports into technical specifications, effort estimates, and sprint tasks. Rigid rules-based scripts break when handling ambiguous natural language or multi-document project context.


This proof-of-concept addresses that bottleneck using an autonomous multi-agent project scoping and workflow orchestration assistant built with IBM Bob IDE, IBM watsonx Orchestrate, and IBM watsonx.ai (ibm/granite-3-8b-instruct).
Multi-Agent Architecture
1. Supervisor Agent (IBM watsonx Orchestrate): Classifies incoming natural-language requests, maintains multi-turn conversational memory, and delegates to collaborator agents.
2. Scope & Architecture Agent (RAG): Queries compliant synthetic project documentation in knowledge_base/ to identify impacted system components, dependencies, and engineering effort.
3. Workflow Execution Agent (OpenAPI & MCP): Calls custom endpoints defined in openapi/project_scoping_api.yaml to generate sprint tickets, client cost/timeline summaries, and review meeting invites.
4. Inference Layer (IBM watsonx.ai): Uses in-scope IBM Granite foundation models (ibm/granite-3-8b-instruct).
Repository Layout
* AGENTS.md — Persistent architectural rules and context for IBM Bob IDE
* .bobignore — Blocks local environment files and credentials from IBM Bob context
* .gitignore — Blocks local environment files and Python caches from Git
* .env.example — Template for optional live IBM watsonx.ai configuration
* bob_sessions/ — Exported IBM Bob IDE task histories (.md) and consumption summary screenshots
* knowledge_base/ — Compliant synthetic reference docs for RAG (zero PII)
* openapi/project_scoping_api.yaml — OpenAPI 3.0.3 spec for watsonx Orchestrate Toolset import
* src/ — Zero-dependency Python 3 local MVP server, RAG engine, tool handlers, and interactive UI with Show Reasoning
Running the Local MVP
Requires Python 3.9+ with zero external package installs:


python3 src/server.py

Open localhost port 8080 in your browser (default port 8080, configurable via the PORT environment variable).
Recommended 2-Turn Demo Prompts
1. Prompt 1 (Unstructured Request + RAG): "A client emailed asking to add role-based admin permissions and CSV export to the reporting dashboard before next Friday. What's impacted, and how long will it take?"
2. Prompt 2 (Multi-Turn Memory + OpenAPI Tool Calling): "Great — break that into sprint tickets, draft a cost and timeline summary for the client, and schedule a 30-minute scope review."


Expand Show Reasoning in the chat interface on both turns to view Supervisor delegation, RAG document citations, multi-turn memory carry-over, and OpenAPI tool execution payloads.
Importing into IBM watsonx Orchestrate
1. Knowledge Tab (RAG): Upload the three files in knowledge_base/ to your Scope & Architecture Agent.
2. Toolset Tab (OpenAPI): Import openapi/project_scoping_api.yaml into your Workflow Execution Agent.
3. Model Selection: Verify your agent uses an in-scope IBM Granite model (ibm/granite-3-8b-instruct).
Compliance & Responsible AI
* Uses 100% synthetic project data (fictional SaaS application "NovaMetrics Portal") with zero PII or real client records.
* Uses only in-scope IBM Granite models.
* Enforces .bobignore and .gitignore to prevent credential exposure.