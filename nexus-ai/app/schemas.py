from typing import Literal
from pydantic import BaseModel, Field


class ResearchRequest(BaseModel):
    question: str = Field(min_length=8, max_length=4000)
    depth: Literal["quick", "standard", "deep"] = "standard"


class ResearchResponse(BaseModel):
    run_id: int
    answer: str
    sources: list[str]
    review_passed: bool
    agents: list[str]


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=12)


class IngestResponse(BaseModel):
    document_id: str
    chunks_added: int
    filename: str


class SentimentRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)
