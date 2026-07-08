# Configuration

All configuration is provided via environment variables (or a local `.env`
file, see `.env.example`) and loaded through `azure_openai_rag.config.Settings`.

| Environment variable            | Default                                  | Description                                              |
|----------------------------------|-------------------------------------------|------------------------------------------------------------|
| `AZURE_OPENAI_ENDPOINT`          | `https://example.openai.azure.com`        | Azure OpenAI resource endpoint.                            |
| `AZURE_OPENAI_API_KEY`           | *(empty)*                                 | Azure OpenAI API key. Empty means stub responses are used. |
| `AZURE_OPENAI_API_VERSION`       | `2024-06-01`                              | Azure OpenAI REST API version.                              |
| `AZURE_OPENAI_CHAT_DEPLOYMENT`   | `gpt-4o`                                  | Chat completion deployment name.                            |
| `AZURE_OPENAI_EMBED_DEPLOYMENT`  | `text-embedding-3-large`                  | Embedding deployment name.                                  |
| `AZURE_SEARCH_ENDPOINT`          | `https://example.search.windows.net`      | Azure AI Search service endpoint.                            |
| `AZURE_SEARCH_INDEX`             | `rag-index`                               | Azure AI Search index name.                                  |
| `AZURE_SEARCH_API_KEY`           | *(empty)*                                 | Azure AI Search admin/query API key.                          |
| `TOP_K`                          | `5`                                       | Number of documents retrieved per query.                     |
| `LOG_LEVEL`                      | `INFO`                                    | Root logging level.                                          |

## Notes

- When `AZURE_OPENAI_API_KEY` or `AZURE_SEARCH_API_KEY` is empty, the
  corresponding component (`AzureOpenAIEmbeddings`, `AzureOpenAIChat`,
  `AzureSearchRetriever`) returns deterministic stub data instead of calling
  Azure, which keeps local development and CI test runs fully offline.
- `GET /ready` reports `ready` once `AZURE_OPENAI_ENDPOINT`,
  `AZURE_SEARCH_ENDPOINT`, and `AZURE_SEARCH_INDEX` are all set (they have
  usable defaults out of the box).
- Copy `.env.example` to `.env` and fill in real values before pointing the
  service at a live Azure OpenAI and Azure AI Search deployment.
