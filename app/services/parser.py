from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path

SUPPORTED_SUFFIXES = {".py", ".md", ".txt", ".yaml", ".yml", ".json"}
IGNORED_DIRECTORIES = {".git", ".venv", "venv", "node_modules", "__pycache__", ".pytest_cache", "dist", "build"}


@dataclass(frozen=True)
class CodeChunk:
    file_path: str
    start_line: int
    end_line: int
    content: str
    symbol: str | None = None


class RepositoryParser:
    def iter_files(self, root: Path):
        for path in root.rglob("*"):
            if any(part in IGNORED_DIRECTORIES for part in path.parts):
                continue
            if path.is_file() and path.suffix.lower() in SUPPORTED_SUFFIXES and path.stat().st_size < 500_000:
                yield path

    def parse(self, root: Path) -> list[CodeChunk]:
        chunks: list[CodeChunk] = []
        for file_path in self.iter_files(root):
            try:
                source = file_path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            relative = str(file_path.relative_to(root))
            chunks.extend(self._python_chunks(source, relative) if file_path.suffix == ".py" else self._text_chunks(source, relative))
        return chunks

    def _python_chunks(self, source: str, file_path: str) -> list[CodeChunk]:
        lines = source.splitlines()
        try:
            tree = ast.parse(source)
        except SyntaxError:
            return self._text_chunks(source, file_path)
        chunks: list[CodeChunk] = []
        for node in tree.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                start, end = node.lineno, node.end_lineno or node.lineno
                chunks.append(CodeChunk(file_path, start, end, "\n".join(lines[start - 1:end]), node.name))
        if not chunks:
            chunks = self._text_chunks(source, file_path)
        return chunks

    def _text_chunks(self, source: str, file_path: str, size: int = 60) -> list[CodeChunk]:
        lines = source.splitlines()
        return [CodeChunk(file_path, i + 1, min(i + size, len(lines)), "\n".join(lines[i:i + size])) for i in range(0, len(lines), size) if lines[i:i + size]]
