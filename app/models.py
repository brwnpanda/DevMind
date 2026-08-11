from __future__ import annotations

from pathlib import Path
from pydantic import BaseModel, Field


class IndexRequest(BaseModel):
    path: str = Field(..., description="Absolute path of the repository to index")
    repo_id: str | None = Field(None, description="Optional stable repository identifier")


class SearchHit(BaseModel):
    file_path: str
    start_line: int
    end_line: int
    content: str
    score: float
    symbol: str | None = None


class ChatRequest(BaseModel):
    repo_id: str
    message: str = Field(..., min_length=3)
    task: str = Field("auto", pattern="^(auto|explain|document|debug|duplicates)$")
    history: list[dict[str, str]] = Field(default_factory=list, max_length=8)


class ChatResponse(BaseModel):
    answer: str
    task: str
    sources: list[SearchHit]


def normalise_repo_id(path: str) -> str:
    return Path(path).resolve().name.lower().replace(" ", "-")
