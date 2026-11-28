from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.config import get_settings

settings = get_settings()
connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine = create_engine(settings.database_url, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def init_db() -> None:
    with engine.begin() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS research_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                depth VARCHAR(20) NOT NULL,
                answer TEXT NOT NULL,
                sources TEXT NOT NULL,
                review_passed BOOLEAN NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))


def save_run(question: str, depth: str, answer: str, sources: list[str], review_passed: bool) -> int:
    import json
    with engine.begin() as conn:
        result = conn.execute(
            text("""INSERT INTO research_runs (question, depth, answer, sources, review_passed)
                    VALUES (:question, :depth, :answer, :sources, :review_passed)"""),
            {"question": question, "depth": depth, "answer": answer,
             "sources": json.dumps(sources), "review_passed": review_passed},
        )
        return int(result.lastrowid)
