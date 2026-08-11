from __future__ import annotations

import hashlib
import math
import os
import re


class HashEmbeddingProvider:
    """Deterministic test double; never used by the production store by default."""
    dimensions = 256

    def embed(self, text: str) -> list[float]:
        vector = [0.0] * self.dimensions
        for token in re.findall(r"[A-Za-z_][A-Za-z_0-9]*", text.lower()):
            digest = hashlib.sha256(token.encode()).digest()
            index = int.from_bytes(digest[:2], "big") % self.dimensions
            vector[index] += 1 if digest[2] % 2 else -1
        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]

    @staticmethod
    def similarity(left: list[float], right: list[float]) -> float:
        return sum(a * b for a, b in zip(left, right))


class CodeEmbeddingProvider:
    """Local Hugging Face embeddings tuned for source-code retrieval."""

    def __init__(self, model_name: str | None = None):
        self.model_name = model_name or os.getenv("DEVMIND_EMBEDDING_MODEL", "jinaai/jina-embeddings-v2-base-code")
        self._model = None

    def _get_model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name, trust_remote_code=True)
        return self._model

    def embed(self, text: str) -> list[float]:
        vector = self._get_model().encode(text, normalize_embeddings=True)
        return vector.tolist()

    @staticmethod
    def similarity(left: list[float], right: list[float]) -> float:
        return sum(a * b for a, b in zip(left, right))
