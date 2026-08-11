from __future__ import annotations

from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.models import ChatRequest, ChatResponse, IndexRequest, SearchHit, normalise_repo_id
from app.services.parser import RepositoryParser
from app.services.store import JsonVectorStore
from app.workflows.engineering import build_workflow

app = FastAPI(title="DevMind", version="0.1.0", description="Repository-aware AI engineering assistant")
store = JsonVectorStore()
STATIC_DIR = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/repos/index")
def index_repository(request: IndexRequest):
    root = Path(request.path).expanduser().resolve()
    if not root.is_dir():
        raise HTTPException(400, "path must be an existing directory")
    repo_id = request.repo_id or normalise_repo_id(str(root))
    chunks = RepositoryParser().parse(root)
    if not chunks:
        raise HTTPException(400, "No supported source files found")
    store.save(repo_id, chunks)
    return {"repo_id": repo_id, "files_and_chunks": len(chunks), "message": "Repository indexed successfully"}


@app.get("/repos")
def list_repositories():
    return {"repositories": store.repositories()}


@app.get("/repos/{repo_id}/search", response_model=list[SearchHit])
def search(repo_id: str, q: str = Query(..., min_length=2)):
    try:
        return store.search(repo_id, q)
    except FileNotFoundError as exc:
        raise HTTPException(404, str(exc)) from exc


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        result = build_workflow().invoke({"repo_id": request.repo_id, "message": request.message, "task": request.task})
        return ChatResponse(answer=result["answer"], task=result["task"], sources=result["sources"])
    except FileNotFoundError as exc:
        raise HTTPException(404, str(exc)) from exc
