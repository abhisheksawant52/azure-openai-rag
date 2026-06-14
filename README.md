# 🚀 Azure OpenAI RAG Platform

![Azure](https://img.shields.io/badge/Azure-OpenAI-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Ready-green)
![Kubernetes](https://img.shields.io/badge/Kubernetes-Ready-blue)

## Overview
Enterprise Retrieval Augmented Generation (RAG) platform using Azure OpenAI and Azure AI Search.

## Architecture

User -> FastAPI -> LangChain -> Azure OpenAI
                         -> Azure AI Search

## Quick Start

```bash
docker build -t azure-openai-rag .
docker run -p 8000:8000 azure-openai-rag
```

## Deployment
- Terraform for Azure resources
- Kubernetes manifests
- GitHub Actions CI/CD
