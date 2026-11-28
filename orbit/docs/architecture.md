# ORBIT architecture notes

## Current request lifecycle

1. Browser validates the goal and selected depth.
2. Server verifies the signed-in user session.
3. Server checks the user's recent completed run count.
4. Planner produces 4–6 investigation questions and evidence criteria.
5. Researcher calls the OpenAI Responses API with web search required.
6. Analyst assesses the evidence without introducing new sources.
7. Writer produces tagged report sections.
8. Server extracts URL citation annotations from the Researcher response.
9. Server refuses to save a report if no URL citations were returned.
10. Server persists the report under the authenticated user's ID.

## Current trust boundaries

- The OpenAI key is read only on the server from process.env.OPENAI_API_KEY.
- Session validation is server-side.
- Research history is filtered by the authenticated user ID.
- Source URLs come from web-search citation annotations, not from model-authored plain text.
- Web search is read-only; external side effects are not part of the current flow.

## Current known gaps

- Agent stages run sequentially as separate model calls; LangGraph is not integrated.
- No RAG document ingestion or vector database is integrated.
- No independent fact-checking or claim-level citation alignment.
- No durable job queue or resumable workflow.
- No token/cost accounting or provider fallback.
- Rate limit is a simple completed-run count, not a distributed atomic limiter.
- Floot-managed database, authentication, and UI components need replacement for standalone hosting.

## Expansion plan

See [genai-roadmap.md](genai-roadmap.md) for proposed FastAPI, LangGraph, RAG, Reviewer, memory, evaluation, observability, Docker, and deployment milestones. These are plans until code and tests exist.
