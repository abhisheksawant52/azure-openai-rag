"""FastAPI application entrypoint for Azure OpenAI RAG Service."""

from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel

from .config import get_settings
from .logging_config import configure_logging, get_logger
from .service import RagService

configure_logging()
logger = get_logger(__name__)

settings = get_settings()
service = RagService(settings)

app = FastAPI(title="Azure OpenAI RAG Service", version="0.1.0")


class QueryRequest(BaseModel):
    """Request body for POST /query."""

    question: str
    top_k: int | None = None


class QueryResponse(BaseModel):
    """Response body for POST /query."""

    answer: str
    sources: list[str]


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness probe endpoint."""
    return {"status": "ok"}


@app.get("/ready")
def ready() -> dict[str, str]:
    """Readiness probe endpoint."""
    return {"status": "ready" if service.is_ready() else "not-ready"}


@app.post("/query", response_model=QueryResponse)
def query(request: QueryRequest) -> QueryResponse:
    """Answer a question using retrieval-augmented generation."""
    result = service.answer(request.question, top_k=request.top_k)
    return QueryResponse(answer=result.answer, sources=result.sources)
