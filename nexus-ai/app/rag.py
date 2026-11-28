import uuid
from pathlib import Path
from typing import Any
import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
from pypdf import PdfReader
from app.config import get_settings

settings = get_settings()
_client = None
_collection = None


def collection():
    global _client, _collection
    if _collection is None:
        Path(settings.chroma_path).mkdir(parents=True, exist_ok=True)
        _client = chromadb.PersistentClient(path=settings.chroma_path)
        embedding_fn = SentenceTransformerEmbeddingFunction(model_name=settings.embedding_model)
        _collection = _client.get_or_create_collection(
            name="nexus_knowledge", embedding_function=embedding_fn,
            metadata={"hnsw:space": "cosine"},
        )
    return _collection


def _split(text: str, chunk_size: int = 900, overlap: int = 150) -> list[str]:
    text = " ".join(text.split())
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = end - overlap
    return chunks


def ingest_bytes(filename: str, raw: bytes) -> tuple[str, int]:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        import tempfile
        with tempfile.NamedTemporaryFile(suffix=".pdf") as tmp:
            tmp.write(raw)
            tmp.flush()
            reader = PdfReader(tmp.name)
            pages = [page.extract_text() or "" for page in reader.pages]
        text = "\n".join(pages)
    elif suffix in {".txt", ".md"}:
        text = raw.decode("utf-8", errors="replace")
    else:
        raise ValueError("Only PDF, TXT, and Markdown files are supported.")

    chunks = _split(text)
    if not chunks:
        raise ValueError("No extractable text found in the uploaded document.")

    doc_id = str(uuid.uuid4())
    col = collection()
    col.add(
        ids=[f"{doc_id}-{i}" for i in range(len(chunks))],
        documents=chunks,
        metadatas=[{"document_id": doc_id, "filename": filename, "chunk": i} for i in range(len(chunks))],
    )
    return doc_id, len(chunks)


def retrieve(question: str, top_k: int = 5) -> list[dict[str, Any]]:
    col = collection()
    if col.count() == 0:
        return []
    result = col.query(query_texts=[question], n_results=min(top_k, col.count()))
    docs = result.get("documents", [[]])[0]
    metas = result.get("metadatas", [[]])[0]
    ids = result.get("ids", [[]])[0]
    return [{"id": ids[i], "text": docs[i], "metadata": metas[i]} for i in range(len(docs))]
