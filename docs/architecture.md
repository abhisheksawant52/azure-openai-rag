# Architecture

## Component overview

- **FastAPI API** (`azure_openai_rag.main`) — exposes `/health`, `/ready`, and
  `/query`. Instantiates a single `RagService` at startup from settings
  loaded via `get_settings()`.
- **RagService** (`azure_openai_rag.service`) — orchestrates a request by
  calling the retriever, then the chat model, and assembling the response.
- **AzureSearchRetriever** (`azure_openai_rag.retriever`) — performs a hybrid
  vector + keyword query against an Azure AI Search index using
  `azure-search-documents`.
- **AzureOpenAIEmbeddings** (`azure_openai_rag.embeddings`) — wraps the
  `openai` SDK's `AzureOpenAI` client to embed text with the
  `text-embedding-3-large` deployment.
- **AzureOpenAIChat** (`azure_openai_rag.llm`) — wraps the same SDK to
  generate grounded answers with the `gpt-4o` chat deployment.
- **IngestionPipeline** (`azure_openai_rag.ingestion`) — chunks source
  documents, embeds each chunk, and uploads them to the search index.

All external clients (`AzureOpenAI`, `SearchClient`) are constructed lazily
on first use, never at import time or in `__init__`, so the application and
its tests can start without live Azure credentials. When credentials are
missing, the embeddings, retriever, and chat components fall back to
deterministic stub data so the request pipeline remains exercisable offline.

## Request flow (`/query`)

```mermaid
sequenceDiagram
    participant User
    participant API as FastAPI API
    participant Service as RagService
    participant Retriever as AzureSearchRetriever
    participant Search as Azure AI Search
    participant Chat as AzureOpenAIChat
    participant AOAI as Azure OpenAI (GPT-4o)

    User->>API: POST /query {question, top_k?}
    API->>Service: answer(question, top_k)
    Service->>Retriever: retrieve(question, top_k)
    Retriever->>Search: hybrid vector + keyword search
    Search-->>Retriever: top_k documents
    Retriever-->>Service: RetrievedDocument[]
    Service->>Chat: generate(question, context)
    Chat->>AOAI: chat.completions.create(...)
    AOAI-->>Chat: completion
    Chat-->>Service: answer text
    Service-->>API: RagAnswer {answer, sources}
    API-->>User: {answer, sources}
```

## Ingestion flow

```mermaid
flowchart LR
    Doc[Source document] --> Chunk[chunk_text]
    Chunk --> Embed[AzureOpenAIEmbeddings]
    Embed -->|Azure OpenAI text-embedding-3-large| Vectors[Chunk vectors]
    Vectors --> Upload[IngestionPipeline.ingest]
    Upload --> Index[(Azure AI Search index)]
```

Ingestion is driven by `IngestionPipeline.ingest(document_id, text)`, which:

1. Splits the document into overlapping chunks via `chunk_text`.
2. Embeds every chunk in a single batch call to Azure OpenAI.
3. Uploads `{id, content, content_vector}` documents to the configured
   Azure AI Search index via `SearchClient.upload_documents`.
