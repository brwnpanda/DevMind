# DevMind

DevMind is an intermediate, portfolio-ready AI software-engineering assistant. It ingests a local Python repository, builds a persistent semantic index with Hugging Face code embeddings, and answers codebase questions with citations. A LangGraph workflow routes engineering tasks such as code explanation, documentation, duplicate-logic detection, and debugging through a local Ollama model.

The project runs without cloud API keys. It uses Jina's Hugging Face code embedding model for semantic search and Qwen Coder through Ollama to generate reports locally. The first use downloads the models to your machine.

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
# Install Ollama from https://ollama.com, then download the local coding model.
ollama pull qwen2.5-coder:7b
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the API or `http://127.0.0.1:8000/` for the UI.

If your machine has limited memory, use `qwen2.5-coder:3b` instead and set `OLLAMA_MODEL=qwen2.5-coder:3b` in `.env`.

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
FastAPI -> RepositoryParser -> Chunker -> Jina Code Embeddings -> JSONVectorStore
    ^                                                               |
    |                               retrieval                       v
    +------------------ LangGraph <- Qwen Coder / Ollama <- RAG service
```

`app/llm.py` invokes Qwen Coder locally through LangChain's Ollama integration. `app/services/embeddings.py` downloads Jina's code-aware embedding model on the first repository index. Both providers are isolated behind small interfaces, making later model swaps straightforward.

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
