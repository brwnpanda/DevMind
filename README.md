# DevMind

DevMind is an intermediate, portfolio-ready AI software-engineering assistant. It ingests a local Python repository, builds a persistent semantic index, and answers codebase questions with citations. A LangGraph workflow routes engineering tasks such as code explanation, documentation, duplicate-logic detection, and debugging.

The project is deliberately designed to be understandable: embeddings are provided by a small deterministic local provider by default, so the whole pipeline runs without API keys. Set `GEMINI_API_KEY` to optionally use Gemini through LangChain's `ChatGoogleGenerativeAI` for richer generated responses.

## Features

- Repository-aware ingestion with sensible file and directory filtering
- Code chunking that preserves file, line, and symbol metadata
- Persistent JSON vector store and cosine-similarity semantic search
- RAG answers grounded in retrieved snippets and explicit source citations
- LangGraph workflow with task-specific tools: explain, document, diagnose, and duplicate check
- FastAPI API plus a minimal interactive web UI at `/`

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the API or `http://127.0.0.1:8000/` for the UI.

## Typical flow

```bash
# Index a project directory
curl -X POST http://127.0.0.1:8000/repos/index \
  -H 'content-type: application/json' \
  -d '{"path":"/absolute/path/to/python-project"}'

# Ask a repository-aware question
curl -X POST http://127.0.0.1:8000/chat \
  -H 'content-type: application/json' \
  -d '{"repo_id":"my-project","message":"How is authentication handled?"}'
```

## Architecture

```
FastAPI -> RepositoryParser -> Chunker -> EmbeddingProvider -> JSONVectorStore
    ^                                                       |
    |                         retrieval                     v
    +----------------------- LangGraph <--- RAG service <---+
```

`app/llm.py` invokes Gemini through LangChain and uses a deterministic fallback so retrieval and workflow behavior remain testable. Gemini is intentionally an optional boundary; replace the provider with another hosted model without changing indexing or workflow code.

## API endpoints

- `POST /repos/index` — index a repository
- `GET /repos/{repo_id}/search?q=...` — semantic search
- `POST /chat` — run a RAG-backed workflow
- `GET /repos` — view indexed repositories

## Project structure

```
app/
  services/      # parser, chunking, embeddings, vector store, RAG
  workflows/     # LangGraph orchestration
  main.py        # FastAPI routes
tests/           # fast, no-network unit tests
```
