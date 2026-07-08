"""Chat completion backed by an Azure OpenAI GPT-4o deployment.

Wraps the ``openai`` SDK's ``AzureOpenAI`` client for chat completions. The
client is constructed lazily so importing this module never triggers a
network call.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from .config import Settings
from .logging_config import get_logger

if TYPE_CHECKING:
    from openai import AzureOpenAI

logger = get_logger(__name__)

SYSTEM_PROMPT = (
    "You are a helpful assistant. Answer the user's question using only the "
    "provided context. If the context does not contain the answer, say so."
)


class AzureOpenAIChat:
    """Generate chat completions using an Azure OpenAI chat deployment."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client: AzureOpenAI | None = None

    def is_configured(self) -> bool:
        """Return True if credentials are present for real API calls."""
        return bool(self._settings.azure_openai_api_key)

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

    def generate(self, question: str, context: list[str]) -> str:
        """Generate an answer to ``question`` grounded in ``context`` passages."""
        if not self.is_configured():
            logger.warning("Azure OpenAI API key not set; returning stub answer")
            return self._stub_answer(question, context)

        joined_context = "\n\n".join(context) if context else "No context retrieved."
        client = self._get_client()
        response = client.chat.completions.create(
            model=self._settings.azure_openai_chat_deployment,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"Context:\n{joined_context}\n\nQuestion: {question}",
                },
            ],
        )
        return response.choices[0].message.content or ""

    @staticmethod
    def _stub_answer(question: str, context: list[str]) -> str:
        """Deterministic offline fallback used when Azure OpenAI is not configured."""
        if context:
            return f"[stub answer] Based on {len(context)} retrieved passage(s) for: {question}"
        return f"[stub answer] No context available for: {question}"
