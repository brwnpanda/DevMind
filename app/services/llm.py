from __future__ import annotations

import os
from typing import Any


class AnswerGenerator:
    """Generate local code reports through LangChain and an Ollama server."""

    def __init__(self):
        self.model_name = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:7b")
        self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

    def generate(self, prompt: str, sources: list[dict]) -> str:
        try:
            from langchain_ollama import ChatOllama

            model = ChatOllama(model=self.model_name, base_url=self.base_url, temperature=0.2)
            response = model.invoke(prompt)
            return self._content_as_text(response.content) or "The local model returned no text."
        except Exception:
            # Retrieval remains usable when Ollama is not running or its model is not downloaded.
            pass
        if not sources:
            return "I couldn't find indexed code that supports an answer. Index the repository and try a more specific question."
        excerpts = "\n\n".join(f"- `{item['file_path']}:{item['start_line']}`: {item['content'][:240].replace(chr(10), ' ')}" for item in sources[:3])
        return "Ollama is unavailable, so here are the retrieved code references:\n\n" + excerpts

    @staticmethod
    def _content_as_text(content: Any) -> str:
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            return "".join(part if isinstance(part, str) else part.get("text", "") for part in content)
        return str(content)
