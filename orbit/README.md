# ORBIT — Autonomous Research Intelligence

ORBIT is a GenAI research workspace. A user submits a research objective and chooses Quick, Standard, or Deep dive. The current backend runs four sequential specialist stages:

1. **Planner** — decomposes the objective into research questions and evidence criteria.
2. **Researcher** — uses live web search and gathers URL citation annotations.
3. **Analyst** — compares evidence quality, corroboration, contradictions, and uncertainty.
4. **Report Writer** — synthesizes a structured report from the gathered evidence.

The app includes email/password authentication, user-scoped research history, a per-account run limit, cited source links, and Markdown report export.

## Existing implementation (verified)

- Hosted OpenAI Responses API calls; OPENAI_API_KEY is accessed server-side.
- Live web search in the Researcher stage.
- URL citation extraction from Responses API annotations; reports are not saved without citations.
- Authenticated research endpoint and user-scoped PostgreSQL history.
- Quick, Standard, and Deep dive modes.
- Markdown report download.

## Current architecture and limitations

The exported source snapshot runs on Floot's React/TypeScript runtime, managed PostgreSQL, and platform-provided auth/database helpers. It is **not yet** a standalone Next.js + FastAPI application.

The four specialist stages currently run sequentially as separate model calls. LangGraph orchestration, document RAG, vector storage, FastAPI, standalone deployment, reviewer/fact-checker agent, durable queue, stage telemetry, token/cost accounting, retries, and production monitoring are not yet integrated. Do not describe these as completed features.

## GenAI engineering roadmap

See [docs/genai-roadmap.md](docs/genai-roadmap.md) for a proposed incremental path: preserve the working research pipeline, introduce a Python/FastAPI service and LangGraph orchestration, add document RAG and a Reviewer agent, then implement memory, evaluation, telemetry, Docker, and deployment.

## Security

- Keep provider API keys in server-side environment variables or a managed secret store.
- Never expose provider secrets in frontend code or commit real .env files.
- Enforce user/tenant authorization on research history and uploaded documents.
- Treat retrieved web pages and documents as untrusted input.
- Validate source URLs and file types; limit upload size and tool permissions.
- Require human approval before external side effects.

## Source layout

- `src/pages/home.tsx` — research workspace UI snapshot.
- `src/endpoints/research.ts` — existing four-stage research pipeline.
- `src/endpoints/research-schema.ts` — request validation and client API helper.
- `src/endpoints/research-history.ts` — authenticated history endpoint.
- `docs/architecture.md` — implementation notes and current limitations.
- `docs/genai-roadmap.md` — proposed staged expansion plan.

The Floot project also relies on platform-provided UI components, auth endpoints, CSS modules, database schema, and hosting runtime. Those files are not copied wholesale here.
