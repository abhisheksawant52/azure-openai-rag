"""Document ingestion pipeline: chunk -> embed -> upload to Azure AI Search.

This module contains the pure, testable chunking logic plus an
:class:`IngestionPipeline` that wires chunking, embedding, and uploading
together. Network clients are constructed lazily.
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
class Chunk:
    """A single chunk of source text prior to embedding."""

    id: str
    content: str


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """Split ``text`` into overlapping chunks of at most ``chunk_size`` characters.

    A pure function with no I/O, so it is safe to unit test without any
    network access or configuration.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be non-negative and smaller than chunk_size")

    text = text.strip()
    if not text:
        return []

    chunks: list[str] = []
    start = 0
    step = chunk_size - overlap
    while start < len(text):
        chunk = text[start : start + chunk_size].strip()
        if chunk:
            chunks.append(chunk)
        start += step
    return chunks


class IngestionPipeline:
    """Chunk documents, embed them, and upload them to Azure AI Search."""

    def __init__(self, settings: Settings, embeddings: AzureOpenAIEmbeddings) -> None:
        self._settings = settings
        self._embeddings = embeddings
        self._client: SearchClient | None = None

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

    def ingest(self, document_id: str, text: str) -> int:
        """Chunk ``text``, embed each chunk, and upload it to the search index.

        Returns the number of chunks ingested.
        """
        pieces = chunk_text(text)
        chunks = [Chunk(id=f"{document_id}-{i}", content=piece) for i, piece in enumerate(pieces)]
        if not chunks:
            return 0

        vectors = self._embeddings.embed_texts([c.content for c in chunks])
        documents = [
            {"id": chunk.id, "content": chunk.content, "content_vector": vector}
            for chunk, vector in zip(chunks, vectors, strict=True)
        ]

        if not self._settings.azure_search_api_key:
            logger.warning("Azure AI Search not configured; skipping upload of %d chunk(s)", len(documents))
            return len(documents)

        client = self._get_client()
        client.upload_documents(documents=documents)
        return len(documents)
