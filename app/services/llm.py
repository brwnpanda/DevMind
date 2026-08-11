from __future__ import annotations

import os
from typing import Any


class AnswerGenerator:
    def generate(self, prompt: str, sources: list[dict]) -> str:
        """Use LangChain's Gemini chat model when configured; otherwise stay local."""
        if os.getenv("GEMINI_API_KEY"):
            try:
                from langchain_google_genai import ChatGoogleGenerativeAI

                model = ChatGoogleGenerativeAI(
                    model="gemini-2.0-flash",
                    temperature=0.2,
                    google_api_key=os.environ["GEMINI_API_KEY"],
                )
                response = model.invoke(prompt)
                return self._content_as_text(response.content) or "The model returned no text."
            except Exception:
                # Retrieval must remain available when a key is invalid or a provider is down.
                pass
        if not sources:
            return "I couldn't find indexed code that supports an answer. Index the repository and try a more specific question."
        excerpts = "\n\n".join(f"- `{item['file_path']}:{item['start_line']}`: {item['content'][:240].replace(chr(10), ' ')}" for item in sources[:3])
        return "Based on the retrieved code, these are the most relevant implementation details:\n\n" + excerpts

    @staticmethod
    def _content_as_text(content: Any) -> str:
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            return "".join(part if isinstance(part, str) else part.get("text", "") for part in content)
        return str(content)
