from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from app.models import SearchHit
from app.services.embeddings import CodeEmbeddingProvider
from app.services.parser import CodeChunk


class JsonVectorStore:
    def __init__(self, base_path: Path = Path("data/indexes"), embedder=None):
        self.base_path = base_path
        self.embedder = embedder or CodeEmbeddingProvider()

    def save(self, repo_id: str, chunks: list[CodeChunk]) -> None:
        self.base_path.mkdir(parents=True, exist_ok=True)
        records = [{"chunk": asdict(chunk), "embedding": self.embedder.embed(chunk.content)} for chunk in chunks]
        self._path(repo_id).write_text(json.dumps(records), encoding="utf-8")

    def search(self, repo_id: str, query: str, limit: int = 5) -> list[SearchHit]:
        path = self._path(repo_id)
        if not path.exists():
            raise FileNotFoundError(f"Repository '{repo_id}' has not been indexed")
        query_vector = self.embedder.embed(query)
        records = json.loads(path.read_text(encoding="utf-8"))
        ranked = sorted(records, key=lambda row: self.embedder.similarity(query_vector, row["embedding"]), reverse=True)
        return [SearchHit(**row["chunk"], score=round(self.embedder.similarity(query_vector, row["embedding"]), 3)) for row in ranked[:limit]]

    def repositories(self) -> list[str]:
        return sorted(path.stem for path in self.base_path.glob("*.json")) if self.base_path.exists() else []

    def _path(self, repo_id: str) -> Path:
        safe_id = "".join(char for char in repo_id if char.isalnum() or char in "-_")
        return self.base_path / f"{safe_id}.json"
