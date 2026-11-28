# NEXUS AI — Autonomous Intelligence Platform

NEXUS AI is a modular GenAI application that turns a research question into an evidence-grounded report. It combines a multi-agent workflow, live web search, document RAG, transformer-based embeddings, an optional Hugging Face NLP task, evaluation utilities, and a containerized FastAPI service.

> This is a new project scaffold/MVP. Features marked experimental or optional require API credentials, model downloads, and local verification before production use.

## Architecture

```text
React / API Client
       |
    FastAPI
       |
  LangGraph StateGraph
       |
 Planner -> Researcher -> Analyst -> Reviewer -> Writer
                |             |
           Web Search     Document RAG
                |             |
             DDGS       Chroma + SentenceTransformers
                |             |
                +------ Evidence ------+
                              |
                        Cited Report
                              |
                    SQLAlchemy Run History
```

## Stack

- **Python / API:** Python 3.11+, FastAPI, Pydantic, Uvicorn
- **LLM:** OpenAI API (server-side key)
- **Agent orchestration:** LangGraph and LangChain Core
- **Research tools:** DuckDuckGo search via ddgs
- **RAG:** ChromaDB, Sentence Transformers embeddings, PyTorch backend, PyPDF
- **NLP:** Hugging Face Transformers pipeline (lazy-loaded sentiment analysis demo)
- **Data / ML utilities:** NumPy, Pandas, scikit-learn evaluation helpers
- **Persistence:** SQLAlchemy; SQLite locally or PostgreSQL via DATABASE_URL
- **Deployment:** Docker and Docker Compose

## Quick start

1. Install Python 3.11 or newer.
2. Create an environment and install dependencies:

   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. Copy `.env.example` to `.env` and set `OPENAI_API_KEY`.
4. Start the API:

   ```bash
   uvicorn app.main:app --reload
   ```

5. Open http://127.0.0.1:8000/docs.

For a container run: `docker compose up --build`.

## API

- `GET /health` — service status.
- `POST /research` — run the Planner → Researcher → Analyst → Reviewer → Writer workflow.
- `POST /documents` — ingest a PDF or text/Markdown file into the local Chroma collection.
- `POST /ask` — answer a question using retrieved document passages (RAG).
- `POST /nlp/sentiment` — optional Hugging Face transformer sentiment demo.

Example research request:

```json
{ "question": "How are small language models being used in robotics?", "depth": "standard" }
```

## Environment

See `.env.example`. Never commit real API keys. For shared deployments, configure authentication, tenant-scoped retrieval, request limits, and secret management before exposing the service publicly.

## Important implementation notes

- The graph has separate specialist nodes and a bounded review/revision path; it is a controlled workflow, not unrestricted autonomous execution.
- Web results are treated as untrusted evidence. The final answer should preserve source URLs and distinguish evidence from inference.
- RAG currently uses a local persistent Chroma collection and Sentence Transformers embeddings. For production multi-user use, add tenant metadata filters and access-control tests.
- The Hugging Face sentiment endpoint downloads its model on first use. It is an NLP demonstration, not a claim that NEXUS trains a foundation model.
- PyTorch is used by the Sentence Transformers/Hugging Face model stack. NumPy, Pandas, and scikit-learn are used for evaluation/analytics utilities, not gratuitously inserted into the LLM path.
- PostgreSQL is supported through SQLAlchemy's DATABASE_URL; SQLite is the zero-configuration local default.
- Docker Compose starts the API only. Configure PostgreSQL as a separate service or provide an external DATABASE_URL when deploying.

## Roadmap

1. Add automated unit/integration tests with mocked provider calls.
2. Add auth and tenant-scoped document access.
3. Add hybrid retrieval, reranking, and citation-to-claim evaluation.
4. Add tracing, token/cost metrics, retries, and rate limiting.
5. Add CI, security scanning, and a verified cloud deployment.

## License

Choose and add a license before publishing or accepting contributions.
