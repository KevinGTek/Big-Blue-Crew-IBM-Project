AGENTS.md — Big Blue Crew Project Context & Rules
Project Overview
This repository implements Big Blue Crew's autonomous multi-agent project scoping and workflow orchestration proof-of-concept for the IBM SkillsBuild AI Experiential Learning Lab (Fall 2026 — Bring Your Own Challenge).


The system translates unstructured client feature requests, scope changes, and bug reports into structured technical impact analyses, effort/cost estimates, sprint tickets, and review meeting invites.
Architecture
* Supervisor Agent (IBM watsonx Orchestrate): Classifies incoming natural-language requests, maintains multi-turn conversational memory, and delegates to collaborator agents.
* Scope & Architecture Agent (RAG): Queries compliant synthetic project documentation in knowledge_base/ to identify impacted system components, dependencies, and engineering effort.
* Workflow Execution Agent (OpenAPI / MCP): Calls custom endpoints defined in openapi/project_scoping_api.yaml to create structured sprint tickets, generate client cost/timeline breakdowns, and schedule scope review sessions.
* Foundation Model (IBM watsonx.ai): Strictly uses in-scope IBM Granite models (ibm/granite-3-8b-instruct).
Mandatory Program & Engineering Rules
1. Zero Credential Exposure: Never read, log, or commit .env, API keys, IAM tokens, or config/credentials.json. Always respect .bobignore and .gitignore.
2. In-Scope Models Only: Only use ibm/granite-3-8b-instruct (or ibm/granite-13b-instruct-v2). Never reference out-of-scope models (llama-3-405b-instruct, mistral-*, mixtral-*, pixtral-12b).
3. Compliant Synthetic Data Only: All files in knowledge_base/ must remain 100% synthetic with zero PII, real client data, or confidential company information.
4. Zero-Dependency Local Runnability: Keep src/server.py runnable with Python 3.9+ standard library so the prototype runs reliably on any local machine without cloud deployment.
5. Session Export Discipline: Export all relevant IBM Bob IDE task histories (.md) and consumption summary screenshots to bob_sessions/ after stripping any sensitive strings.
Directory Map
* knowledge_base/ — Compliant synthetic architecture, rate card, and sprint standards docs for RAG
* openapi/ — OpenAPI 3.0.3 YAML specification (project_scoping_api.yaml) for watsonx Orchestrate Toolset import
* src/ — Local MVP server, RAG engine, OpenAPI tool handlers, and interactive chat UI with Show Reasoning
* bob_sessions/ — Exported IBM Bob IDE task session histories and consumption screenshots