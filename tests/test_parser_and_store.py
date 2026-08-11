from app.services.parser import RepositoryParser
from app.services.embeddings import HashEmbeddingProvider
from app.services.store import JsonVectorStore


def test_parser_extracts_function(tmp_path):
    (tmp_path / "service.py").write_text("def authenticate(token):\n    return token == 'ok'\n")
    chunks = RepositoryParser().parse(tmp_path)
    assert len(chunks) == 1
    assert chunks[0].symbol == "authenticate"


def test_semantic_store_returns_hit(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "auth.py").write_text("def authenticate_user(password):\n    return password == 'secret'\n")
    chunks = RepositoryParser().parse(repo)
    store = JsonVectorStore(tmp_path / "indexes", embedder=HashEmbeddingProvider())
    store.save("demo", chunks)
    assert store.search("demo", "how does user authentication work")[0].file_path == "auth.py"
