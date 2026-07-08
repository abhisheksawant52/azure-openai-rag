"""Document retrieval backed by Azure AI Search.

Wraps ``azure.search.documents.SearchClient`` to perform hybrid (vector +
keyword) search over the configured index. The client is constructed lazily.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from .config import Settings
from .embeddings import AzureOpenAIEmbeddings
from .logging_config import get_logger

if TYPE_CHECKING:
    from azure.search.documents import SearchClient

logger = get_logger(__name__)


@dataclass
class RetrievedDocument:
    """A single search result."""

    id: str
    content: str
    score: float


class AzureSearchRetriever:
    """Retrieve relevant documents from an Azure AI Search index."""

    def __init__(self, settings: Settings, embeddings: AzureOpenAIEmbeddings) -> None:
        self._settings = settings
        self._embeddings = embeddings
        self._client: SearchClient | None = None

    def is_configured(self) -> bool:
        """Return True if credentials are present for real API calls."""
        return bool(self._settings.azure_search_api_key)

    def _get_client(self) -> SearchClient:
        """Lazily construct and cache the Azure AI Search client."""
        if self._client is None:
            from azure.core.credentials import AzureKeyCredential
            from azure.search.documents import SearchClient

            self._client = SearchClient(
                endpoint=self._settings.azure_search_endpoint,
                index_name=self._settings.azure_search_index,
                credential=AzureKeyCredential(self._settings.azure_search_api_key),
            )
        return self._client

    def retrieve(self, query: str, top_k: int | None = None) -> list[RetrievedDocument]:
        """Run a hybrid vector + keyword search and return the top matches."""
        k = top_k or self._settings.top_k

        if not self.is_configured():
            logger.warning("Azure AI Search not configured; returning stub documents")
            return self._stub_documents(query, k)

        from azure.search.documents.models import VectorizedQuery

        vector = self._embeddings.embed_text(query)
        vector_query = VectorizedQuery(vector=vector, k_nearest_neighbors=k, fields="content_vector")

        client = self._get_client()
        results = client.search(
            search_text=query,
            vector_queries=[vector_query],
            top=k,
        )
        return [
            RetrievedDocument(
                id=str(result.get("id", "")),
                content=str(result.get("content", "")),
                score=float(result.get("@search.score", 0.0)),
            )
            for result in results
        ]

    def _stub_documents(self, query: str, top_k: int) -> list[RetrievedDocument]:
        """Deterministic offline fallback used when Search is not configured."""
        return [
            RetrievedDocument(
                id=f"stub-{i}",
                content=f"Placeholder document {i} relevant to: {query}",
                score=1.0 / (i + 1),
            )
            for i in range(top_k)
        ]
