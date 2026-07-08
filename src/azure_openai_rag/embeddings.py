"""Text embeddings backed by Azure OpenAI.

Wraps the ``openai`` SDK's ``AzureOpenAI`` client to embed text using the
``text-embedding-3-large`` deployment. The client is constructed lazily so
importing this module (or instantiating the class) never triggers a network
call.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from .config import Settings
from .logging_config import get_logger

if TYPE_CHECKING:
    from openai import AzureOpenAI

logger = get_logger(__name__)

# Dimensionality of the text-embedding-3-large model.
EMBEDDING_DIMENSIONS = 3072


class AzureOpenAIEmbeddings:
    """Generate embeddings using an Azure OpenAI embedding deployment."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client: AzureOpenAI | None = None

    def _get_client(self) -> AzureOpenAI:
        """Lazily construct and cache the Azure OpenAI client."""
        if self._client is None:
            from openai import AzureOpenAI

            self._client = AzureOpenAI(
                azure_endpoint=self._settings.azure_openai_endpoint,
                api_key=self._settings.azure_openai_api_key or "unset",
                api_version=self._settings.azure_openai_api_version,
            )
        return self._client

    def is_configured(self) -> bool:
        """Return True if credentials are present for real API calls."""
        return bool(self._settings.azure_openai_api_key)

    def embed_text(self, text: str) -> list[float]:
        """Embed a single string, returning a dense vector."""
        return self.embed_texts([text])[0]

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Embed a batch of strings.

        Falls back to deterministic stub vectors when no API key is
        configured, so the rest of the pipeline can be exercised offline.
        """
        if not self.is_configured():
            logger.warning("Azure OpenAI API key not set; returning stub embeddings")
            return [self._stub_vector(text) for text in texts]

        client = self._get_client()
        response = client.embeddings.create(
            model=self._settings.azure_openai_embed_deployment,
            input=texts,
        )
        return [item.embedding for item in response.data]

    @staticmethod
    def _stub_vector(text: str) -> list[float]:
        """Produce a small, deterministic placeholder vector for offline use."""
        seed = float(sum(ord(c) for c in text) % 997) or 1.0
        return [seed / (i + 1) for i in range(8)]
