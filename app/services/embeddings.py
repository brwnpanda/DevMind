from __future__ import annotations

import hashlib
import math
import re


class HashEmbeddingProvider:
    """Dependency-free embedding approximation for a reproducible demo project.

    Swap this class for a hosted embedding model in production; the store interface stays unchanged.
    """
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
