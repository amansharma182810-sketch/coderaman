import json
from sqlalchemy import create_engine, text
from app.config import get_settings

settings = get_settings()
_is_sqlite = settings.database_url.startswith("sqlite")
connect_args = {"check_same_thread": False} if _is_sqlite else {}
engine = create_engine(settings.database_url, connect_args=connect_args, pool_pre_ping=True)


def init_db() -> None:
    # Keep DDL portable: AUTOINCREMENT is SQLite-specific; PostgreSQL uses BIGSERIAL.
    id_column = "INTEGER PRIMARY KEY AUTOINCREMENT" if _is_sqlite else "BIGSERIAL PRIMARY KEY"
    with engine.begin() as conn:
        conn.execute(text(f"""
            CREATE TABLE IF NOT EXISTS research_runs (
                id {id_column},
                question TEXT NOT NULL,
                depth VARCHAR(20) NOT NULL,
                answer TEXT NOT NULL,
                sources TEXT NOT NULL,
                review_passed BOOLEAN NOT NULL DEFAULT FALSE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))


def save_run(question: str, depth: str, answer: str, sources: list[str], review_passed: bool) -> int:
    params = {
        "question": question, "depth": depth, "answer": answer,
        "sources": json.dumps(sources), "review_passed": review_passed,
    }
    with engine.begin() as conn:
        statement = """
            INSERT INTO research_runs (question, depth, answer, sources, review_passed)
            VALUES (:question, :depth, :answer, :sources, :review_passed)
        """
        if _is_sqlite:
            result = conn.execute(text(statement), params)
            return int(result.lastrowid)
        result = conn.execute(text(statement + " RETURNING id"), params)
        return int(result.scalar_one())
