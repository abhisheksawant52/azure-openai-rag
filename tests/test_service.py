"""Deterministic, dependency-light unit tests for domain logic."""

from __future__ import annotations

from azure_openai_rag.config import Settings
from azure_openai_rag.ingestion import chunk_text
from azure_openai_rag.service import RagService


def test_chunk_text_splits_long_text() -> None:
    text = "a" * 1200
    chunks = chunk_text(text, chunk_size=500, overlap=50)

    assert len(chunks) > 1
    assert all(len(chunk) <= 500 for chunk in chunks)


def test_chunk_text_empty_string_returns_no_chunks() -> None:
    assert chunk_text("   ") == []


def test_rag_service_is_ready_reflects_config() -> None:
    settings = Settings(
        azure_openai_endpoint="https://example.openai.azure.com",
        azure_search_endpoint="https://example.search.windows.net",
        azure_search_index="rag-index",
    )
    service = RagService(settings)

    assert service.is_ready() is True


def test_rag_service_not_ready_without_search_index() -> None:
    settings = Settings(azure_search_index="")
    service = RagService(settings)

    assert service.is_ready() is False
