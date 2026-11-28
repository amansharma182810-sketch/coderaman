from functools import lru_cache
from transformers import pipeline
from app.config import get_settings


@lru_cache(maxsize=1)
def _sentiment_pipeline():
    settings = get_settings()
    return pipeline("sentiment-analysis", model=settings.hf_sentiment_model)


def analyze_sentiment(text: str) -> dict:
    # Hugging Face Transformers loads lazily on first request; PyTorch is the model backend.
    return _sentiment_pipeline()(text[:5000])[0]
