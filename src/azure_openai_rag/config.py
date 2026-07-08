"""Application configuration for Azure OpenAI RAG Service.

Settings are sourced from environment variables (optionally via a local
``.env`` file) using pydantic-settings. Use :func:`get_settings` to obtain a
cached, process-wide instance.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings.

    All fields can be overridden via environment variables of the same name.
    """

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    azure_openai_endpoint: str = "https://example.openai.azure.com"
    azure_openai_api_key: str = ""
    azure_openai_api_version: str = "2024-06-01"
    azure_openai_chat_deployment: str = "gpt-4o"
    azure_openai_embed_deployment: str = "text-embedding-3-large"

    azure_search_endpoint: str = "https://example.search.windows.net"
    azure_search_index: str = "rag-index"
    azure_search_api_key: str = ""

    top_k: int = 5
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    """Return a cached :class:`Settings` instance."""
    return Settings()
