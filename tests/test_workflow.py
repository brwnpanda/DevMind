from app.services.parser import RepositoryParser
from app.services.embeddings import HashEmbeddingProvider
from app.services.rag import RAGService
from app.services.store import JsonVectorStore
from app.workflows.engineering import build_workflow


def test_workflow_routes_and_cites_sources(tmp_path):
    (tmp_path / "billing.py").write_text("def calculate_total(items):\n    return sum(items)\n")
    store = JsonVectorStore(tmp_path / "indexes", embedder=HashEmbeddingProvider())
    store.save("demo", RepositoryParser().parse(tmp_path))

    result = build_workflow(RAGService(store)).invoke({"repo_id": "demo", "message": "Explain total calculation", "task": "auto"})

    assert result["task"] == "explain"
    assert result["sources"][0]["file_path"] == "billing.py"
