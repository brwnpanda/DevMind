from __future__ import annotations

from app.models import SearchHit
from app.services.llm import AnswerGenerator
from app.services.store import JsonVectorStore


class RAGService:
    def __init__(self, store: JsonVectorStore | None = None):
        self.store = store or JsonVectorStore()
        self.generator = AnswerGenerator()

    def retrieve(self, repo_id: str, query: str) -> list[SearchHit]:
        return self.store.search(repo_id, query)

    def answer(self, repo_id: str, question: str, task: str) -> tuple[str, list[SearchHit]]:
        sources = self.retrieve(repo_id, question)
        context = "\n\n".join(f"{hit.file_path}:{hit.start_line}-{hit.end_line}\n{hit.content}" for hit in sources)
        prompt = f"You are DevMind, a senior engineer. Task: {task}. Answer only from the supplied repository context. Cite files and lines.\n\nQuestion: {question}\n\nContext:\n{context}"
        return self.generator.generate(prompt, [hit.model_dump() for hit in sources]), sources
