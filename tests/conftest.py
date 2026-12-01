import pytest #type:ignore
from fastapi.testclient import TestClient

from app.api.routes.dependencies import get_service
from app.config import Settings
from app.main import app
from app.Services.documind import DocuMindService


class FakeSearchClient:
    """Stands in for the Search Engine service."""

    def __init__(self):
        self.indexed = {}
        
    def index_document(self, document_id, file_name, text):
        status = "unchanged" if document_id in self.indexed else "indexed"
        self.indexed[document_id] = text
        return {"document_id": document_id, "file_name": file_name, "chunks": 1, "status": status}

    def search(self, query, top_k=3, document_ids=None, min_score=0.0):
        return [{
            "document_id": document_ids[0], "file_name": "sample.txt", # type: ignore
            "chunk_index": 0, "text": "Jon Snow is the son of Lyanna Stark.", "score": 0.9,
        }]

    def health(self):
        return True

    def close(self):
        pass


class FakeAI:
    """Stands in for Ollama."""

    def generate(self, prompt):
        return "fake answer"


@pytest.fixture
def client():
    service = DocuMindService(FakeSearchClient(), FakeAI(), Settings()) # type: ignore[arg-type]
    app.dependency_overrides[get_service] = lambda: service
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()