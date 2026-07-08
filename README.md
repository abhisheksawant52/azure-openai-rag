# Azure OpenAI RAG Service

Retrieval-augmented generation service on Azure OpenAI (GPT-4o generation, text-embedding-3-large) with an Azure AI Search retriever.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![CI](https://github.com/abhisheksawant52/azure-openai-rag/actions/workflows/ci.yml/badge.svg)](https://github.com/abhisheksawant52/azure-openai-rag/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12-blue)
![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)

## Overview

Azure OpenAI RAG Service is a small, production-shaped FastAPI application
that answers questions by retrieving relevant passages from an Azure AI
Search index and grounding a GPT-4o completion in that context. It is meant
as a clean starting point for teams building internal knowledge-base
assistants on Azure: it separates embeddings, retrieval, generation, and
ingestion into independently testable modules, and every external client is
constructed lazily so the service and its tests never require live Azure
credentials to start.

When Azure OpenAI and Azure AI Search credentials are not configured, the
service transparently falls back to deterministic stub responses. This keeps
local development, CI, and container builds fully offline while preserving
the exact same request/response contract as a fully wired deployment.

## Architecture

```mermaid
flowchart LR
    U[User] --> API[FastAPI API]
    API --> SVC[RagService]
    SVC --> RET[AzureSearchRetriever]
    RET --> SEARCH[(Azure AI Search index)]
    SVC --> LLM[AzureOpenAIChat]
    LLM --> AOAI[Azure OpenAI GPT-4o]

    ING[IngestionPipeline] --> EMB[AzureOpenAIEmbeddings]
    EMB --> AOAIEMB[Azure OpenAI text-embedding-3-large]
    ING --> SEARCH
```

- **FastAPI API** — `/health`, `/ready`, `/query`
- **RagService** — orchestrates retrieve -> prompt -> generate
- **AzureSearchRetriever** — hybrid vector + keyword search
- **AzureOpenAIEmbeddings** — text-embedding-3-large embeddings
- **AzureOpenAIChat** — GPT-4o chat completions
- **IngestionPipeline** — chunk -> embed -> upload to the search index

See [`docs/architecture.md`](docs/architecture.md) for the detailed request
and ingestion sequence diagrams.

## Features

- Hybrid (vector + keyword) retrieval over Azure AI Search
- GPT-4o answer generation grounded in retrieved context
- Deterministic offline stubs when Azure credentials are absent
- Lazy client construction — no network calls at import time
- Typed, environment-driven configuration via pydantic-settings
- Multi-stage, non-root Docker image with a container healthcheck
- Kubernetes manifests with liveness/readiness probes and resource limits
- CI pipeline (lint, test matrix, Docker build) and pre-commit hooks

## Tech Stack

- Python 3.11+ / FastAPI / Uvicorn
- Pydantic v2 / pydantic-settings
- Azure OpenAI SDK (`openai`) — GPT-4o, text-embedding-3-large
- Azure AI Search SDK (`azure-search-documents`, `azure-core`)
- NumPy
- pytest, ruff, black, pre-commit
- Docker, Kubernetes

## Getting Started

### Prerequisites

- Python 3.11 or 3.12
- Docker (optional, for containerized runs)
- An Azure OpenAI resource and an Azure AI Search service (optional for local
  development — the service runs fine with stub responses without them)

### Install

```bash
make install
```

### Configure

```bash
cp .env.example .env
# then edit .env with your Azure OpenAI / Azure AI Search settings
```

### Run

```bash
make run
```

The API is now available at `http://localhost:8000`. Try it with:

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is retrieval-augmented generation?"}'
```

## Project Structure

```
.
├── src/azure_openai_rag/
│   ├── __init__.py
│   ├── main.py            # FastAPI app and HTTP routes
│   ├── service.py         # RagService orchestration
│   ├── retriever.py       # AzureSearchRetriever (hybrid search)
│   ├── embeddings.py      # AzureOpenAIEmbeddings
│   ├── llm.py              # AzureOpenAIChat
│   ├── ingestion.py       # chunk -> embed -> upload pipeline
│   ├── config.py          # pydantic-settings Settings
│   └── logging_config.py  # logging setup
├── tests/
│   ├── test_health.py
│   └── test_service.py
├── docs/
│   ├── architecture.md
│   └── configuration.md
├── k8s/
│   ├── deployment.yaml
│   └── service.yaml
├── Dockerfile
├── Makefile
├── pyproject.toml
└── requirements.txt
```

## Configuration

Configuration is loaded from environment variables (or a local `.env` file
copied from `.env.example`). See [`docs/configuration.md`](docs/configuration.md)
for the full reference; the key variables are:

| Variable                        | Default                              |
|-----------------------------------|-----------------------------------------|
| `AZURE_OPENAI_ENDPOINT`         | `https://example.openai.azure.com`   |
| `AZURE_OPENAI_API_KEY`          | *(empty)*                            |
| `AZURE_OPENAI_CHAT_DEPLOYMENT`  | `gpt-4o`                             |
| `AZURE_OPENAI_EMBED_DEPLOYMENT` | `text-embedding-3-large`             |
| `AZURE_SEARCH_ENDPOINT`         | `https://example.search.windows.net` |
| `AZURE_SEARCH_INDEX`            | `rag-index`                          |
| `AZURE_SEARCH_API_KEY`          | *(empty)*                            |
| `TOP_K`                         | `5`                                   |
| `LOG_LEVEL`                     | `INFO`                                |

## Deployment

### Docker

```bash
make docker
docker run -p 8000:8000 --env-file .env azure-openai-rag:latest
```

The image is a multi-stage build that runs as a non-root user and exposes a
container `HEALTHCHECK` against `/health`.

### Kubernetes

```bash
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```

The Deployment defines liveness (`/health`) and readiness (`/ready`) probes,
runs as non-root, and sets CPU/memory requests and limits. The Service
exposes port `80`, forwarding to container port `8000`, as `azure-openai-rag`.

## Contributing

Contributions are welcome. Please read [CONTRIBUTING.md](CONTRIBUTING.md)
before opening a pull request, and run `make lint` and `make test` locally
first.

## Security

See [SECURITY.md](SECURITY.md) for our supported versions and how to report
a vulnerability responsibly.

## License

Licensed under the [MIT License](LICENSE).
