# ORBIT GenAI Engineering Roadmap

This document separates **implemented capabilities** from **proposed work**. It is a technical plan, not a claim that every item is already present in ORBIT.

## Current baseline (verified)
- React/TypeScript application hosted on Floot.
- Server-side OpenAI Responses API integration.
- Four sequential LLM stages: Planner, Researcher, Analyst, Report Writer.
- Live web search in the Researcher stage.
- URL citation annotations extracted from research response; reports rejected when none are returned.
- User-scoped research history in managed PostgreSQL.
- Quick, Standard, and Deep dive modes; Markdown export.

Not currently integrated: LangGraph, RAG/vector DB, FastAPI service, PyTorch/Scikit-learn training, Hugging Face model serving, reviewer agent, long-term agent memory, distributed queue, full observability, Docker/AWS deployment.

## Target architecture
Keep the current Floot frontend and working research endpoint stable while introducing a separately testable Python service.

```text
React / TypeScript UI
        |
Authenticated API boundary
        |
FastAPI GenAI service (new)
        |
LangGraph workflow (new)
  |        |          |          |
Planner  Researcher  Analyst   Reviewer
  |        |          |          |
  +--------+----------+----------+
                   |
             Report Writer
                   |
          Evidence / citation check
                   |
         PostgreSQL + vector store
                   |
             Final report
```

The diagram describes the target design. Components marked new must be implemented and tested before being listed as completed resume skills.

## Stage A — Python service foundation
- Create a Python package with FastAPI, Pydantic settings, typed request/response schemas, and structured logging.
- Add an isolated service health endpoint and unit tests.
- Store provider credentials only in environment variables/managed secrets.
- Add request IDs, timeouts, bounded retries with exponential backoff, and safe error responses.
- Preserve the existing Floot endpoint until the new service passes parity tests.

Suggested dependencies (pin and validate versions during implementation): fastapi, uvicorn, pydantic, pydantic-settings, httpx, pytest.

## Stage B — LangGraph orchestration
- Define typed workflow state: objective, depth, plan, search results, evidence, analysis, review findings, report, citations, and errors.
- Implement Planner, Researcher, Analyst, Reviewer, and Writer as distinct nodes.
- Add conditional edges for missing evidence, review rejection, retry budgets, and human approval.
- Keep tool permissions narrow; web search should be read-only.
- Add deterministic routing/state tests and mocked LLM tests.

Potential libraries: LangGraph and the OpenAI SDK. Do not add CrewAI/AutoGen unless actually used.

## Stage C — Document RAG
1. Validate file type and size.
2. Extract text and metadata from supported PDF/TXT/Markdown files.
3. Split content into configurable chunks with overlap.
4. Generate embeddings with a documented embedding model.
5. Persist vectors and metadata in a vector store.
6. Retrieve top-k passages using metadata filters.
7. Optionally add hybrid retrieval and reranking after baseline evaluation.

Require answer citations to stable document/page/chunk identifiers. Return an explicit "insufficient evidence" result when retrieval is weak. Keep web sources and uploaded-document sources distinguishable.

Candidate storage: PostgreSQL with pgvector or Chroma/FAISS for local experiments. Choose one initially.

## Stage D — Reviewer and human oversight
Reviewer checks:
- Do key report claims have evidence?
- Does each citation resolve to a collected source?
- Are sources duplicated, stale, or contradictory?
- Does the report distinguish evidence from inference?
- Are important uncertainties and limitations visible?

Use a bounded review loop (for example, at most one rewrite). Require human confirmation before external writes/actions; keep research read-only by default.

## Stage E — Memory and persistence
- Keep short-term state scoped to one research run.
- Store durable user preferences separately from raw prompts.
- Persist run status, agent outputs, source metadata, citations, and evaluation scores.
- Enforce per-user authorization on every retrieval.
- Add retention and deletion policies for uploads and history.

## Stage F — Evaluation and observability
Create a versioned evaluation set of research questions and expected source/claim properties. Track:
- Retrieval precision/recall and citation coverage.
- Claim-to-source support rate and reviewer rejection rate.
- Task completion and workflow failure rates.
- Token usage, model cost, latency, and retries per stage.

Use mocked tests in CI; keep live-provider evaluation opt-in and budget-limited. Never put secrets or sensitive prompts in logs.

## Stage G — Deployment and security
- Package the Python service with Docker.
- Add CI for formatting, type checks, unit tests, dependency/security scans, and container build.
- Deploy to a managed container host/AWS only after secrets, auth, network policy, monitoring, and backups are configured.
- Add rate limiting, upload limits, malware scanning where applicable, and SSRF-safe URL handling.
- Restrict CORS to explicit frontend origins.

## Suggested implementation order
1. Typed Python/FastAPI service skeleton and tests.
2. LangGraph workflow with mocked nodes.
3. OpenAI model adapter and live-search adapter.
4. Evidence model and citation validation.
5. RAG ingestion/retrieval for user-owned documents.
6. Reviewer and bounded correction loop.
7. Persistence, memory, metrics, and cost tracking.
8. Docker, CI, deployment, and security hardening.
9. Frontend integration behind a feature flag; parity tests against current endpoint.

## Resume accuracy checklist
Only add a technology to the resume after it appears in implementation and is exercised by tests or a reproducible demo.
- LangGraph: graph nodes/edges and state transitions exist and run.
- FastAPI: service routes are implemented and tested.
- RAG: documents are chunked, embedded, retrieved, and cited.
- Vector DB: a selected store is configured and used.
- Reviewer agent: review logic runs and is observable.
- Docker: image builds and service runs from it.
- AWS: deployment exists and is reachable; otherwise list as learning/knowledge.
- PyTorch/Scikit-learn/Hugging Face: claim only when used for a specific model or experiment.

## Non-goals for first release
Do not add every GenAI framework just to inflate the stack. Avoid simultaneous LangGraph + CrewAI + AutoGen, multiple vector stores, training foundation models, or autonomous write-capable tools in the first milestone. Prioritize a reliable, cited research workflow.
