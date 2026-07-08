"""RAG orchestration service: retrieve -> prompt -> generate."""

from __future__ import annotations

from dataclasses import dataclass, field

from .config import Settings
from .embeddings import AzureOpenAIEmbeddings
from .llm import AzureOpenAIChat
from .logging_config import get_logger
from .retriever import AzureSearchRetriever

logger = get_logger(__name__)


@dataclass
class RagAnswer:
    """The result of answering a question via retrieval-augmented generation."""

    answer: str
    sources: list[str] = field(default_factory=list)


class RagService:
    """Orchestrates retrieval and generation to answer questions."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._embeddings = AzureOpenAIEmbeddings(settings)
        self._retriever = AzureSearchRetriever(settings, self._embeddings)
        self._chat = AzureOpenAIChat(settings)

    def is_ready(self) -> bool:
        """Return True when the service has enough configuration to serve requests.

        The service can still serve stub responses without live credentials,
        so readiness only requires that endpoints and an index name are set.
        """
        return bool(
            self._settings.azure_openai_endpoint
            and self._settings.azure_search_endpoint
            and self._settings.azure_search_index
        )

    def answer(self, question: str, top_k: int | None = None) -> RagAnswer:
        """Answer ``question`` by retrieving context and generating a response."""
        k = top_k or self._settings.top_k
        logger.info("Answering question with top_k=%d", k)

        documents = self._retriever.retrieve(question, top_k=k)
        context = [doc.content for doc in documents]
        answer_text = self._chat.generate(question, context)
        sources = [doc.id for doc in documents]

        return RagAnswer(answer=answer_text, sources=sources)
