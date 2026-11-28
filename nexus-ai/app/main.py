from contextlib import asynccontextmanager
from fastapi import FastAPI, File, Header, HTTPException, UploadFile
from app.config import get_settings
from app.db import init_db, save_run
from app.schemas import ResearchRequest, ResearchResponse, AskRequest, IngestResponse, SentimentRequest
from app.agents import build_research_graph
from app.rag import ingest_bytes, retrieve
from app.nlp import analyze_sentiment

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="NEXUS AI — Autonomous Intelligence Platform",
    description="Multi-agent research, document RAG, transformer NLP, and evaluation utilities.",
    version="0.1.0",
    lifespan=lifespan,
)


def verify_api_key(x_api_key: str | None) -> None:
    if settings.nexus_api_key and x_api_key != settings.nexus_api_key:
        raise HTTPException(status_code=401, detail="Invalid or missing API key.")


@app.get("/health")
def health():
    return {"status": "ok", "service": "nexus-ai", "version": app.version}


@app.post("/research", response_model=ResearchResponse)
def research(payload: ResearchRequest, x_api_key: str | None = Header(default=None)):
    verify_api_key(x_api_key)
    try:
        graph = build_research_graph()
        result = graph.invoke({
            "question": payload.question,
            "depth": payload.depth,
            "revision_count": 0,
            "agent_trace": [],
            "sources": [],
        })
        run_id = save_run(
            payload.question, payload.depth, result.get("answer", ""),
            result.get("sources", []), result.get("review_passed", False),
        )
        return ResearchResponse(
            run_id=run_id,
            answer=result.get("answer", ""),
            sources=result.get("sources", []),
            review_passed=result.get("review_passed", False),
            agents=result.get("agent_trace", []),
        )
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Research workflow failed: {exc}") from exc


@app.post("/documents", response_model=IngestResponse)
async def upload_document(file: UploadFile = File(...), x_api_key: str | None = Header(default=None)):
    verify_api_key(x_api_key)
    raw = await file.read()
    if len(raw) > 15 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File exceeds 15 MB limit.")
    try:
        doc_id, count = ingest_bytes(file.filename or "upload.txt", raw)
        return IngestResponse(document_id=doc_id, chunks_added=count, filename=file.filename or "upload.txt")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/ask")
def ask(payload: AskRequest, x_api_key: str | None = Header(default=None)):
    verify_api_key(x_api_key)
    matches = retrieve(payload.question, payload.top_k)
    if not matches:
        return {"answer": "No indexed documents found. Upload a PDF, TXT, or Markdown document first.", "sources": []}
    context = "\n\n".join(f"[{x['id']}] {x['text']}" for x in matches)
    from app.agents import _llm
    answer = _llm(
        "Answer only from the supplied document passages. Cite each factual statement with its passage ID. If the passages do not answer the question, say so.",
        f"Question: {payload.question}\nPassages:\n{context}",
    )
    return {"answer": answer, "sources": [x["id"] for x in matches]}


@app.post("/nlp/sentiment")
def sentiment(payload: SentimentRequest, x_api_key: str | None = Header(default=None)):
    verify_api_key(x_api_key)
    try:
        return analyze_sentiment(payload.text)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Transformer model unavailable: {exc}") from exc
