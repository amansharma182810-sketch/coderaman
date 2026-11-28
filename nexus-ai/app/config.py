from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    database_url: str = "sqlite:///./nexus.db"
    chroma_path: str = "./.chroma"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    hf_sentiment_model: str = "distilbert-base-uncased-finetuned-sst-2-english"
    nexus_api_key: str = ""
    max_search_results: int = 6
    max_review_revisions: int = 1


@lru_cache
def get_settings() -> Settings:
    return Settings()
