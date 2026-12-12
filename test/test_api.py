"""
API tests with FastAPI's TestClient.
The vector store and LLM are replaced with fakes, so these run offline.
"""

import pytest
from fastapi.testclient import TestClient
from langchain_core.documents import Document

from app.api import routes
from app.config import settings
from main import app

client = TestClient(app)

FAKE_PDF = b"%PDF-1.4 fake content"


@pytest.fixture
def fake_ingestion(tmp_path, monkeypatch):
    """Store uploads in a temp folder and skip real PDF parsing / embedding."""
    monkeypatch.setattr(settings, "UPLOAD_DIR", str(tmp_path))
    monkeypatch.setattr(
        routes,
        "load_pdf",
        lambda path: [Document(page_content="hello world", metadata={"page": 0})],
    )

    stored = {}

    def fake_add(chunks, name):
        stored[name] = chunks
        return 0

    monkeypatch.setattr(routes, "add_document", fake_add)

    return tmp_path, stored


def test_health():
    assert client.get("/health").json() == {"status": "healthy"}


def test_upload_rejects_non_pdf_name():
    response = client.post(
        "/documents/upload",
        files={"file": ("notes.txt", b"text", "text/plain")},
    )
    assert response.status_code == 400


def test_upload_rejects_fake_pdf_content():
    response = client.post(
        "/documents/upload",
        files={"file": ("evil.pdf", b"not a pdf", "application/pdf")},
    )
    assert response.status_code == 400


def test_upload_success(fake_ingestion):
    upload_dir, stored = fake_ingestion

    response = client.post(
        "/documents/upload",
        files={"file": ("policy.pdf", FAKE_PDF, "application/pdf")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["document_name"] == "policy.pdf"
    assert body["pages"] == 1
    assert (upload_dir / "policy.pdf").exists()
    assert stored["policy.pdf"][0].metadata["document_name"] == "policy.pdf"


def test_upload_blocks_path_traversal(fake_ingestion):
    upload_dir, _ = fake_ingestion

    response = client.post(
        "/documents/upload",
        files={"file": ("../../evil.pdf", FAKE_PDF, "application/pdf")},
    )

    assert response.status_code == 200
    assert response.json()["document_name"] == "evil.pdf"
    assert (upload_dir / "evil.pdf").exists()
    assert not (upload_dir.parent.parent / "evil.pdf").exists()


def test_upload_failure_leaves_no_temp_files(fake_ingestion, monkeypatch):
    upload_dir, _ = fake_ingestion

    def broken(path):
        raise RuntimeError("parser crashed")

    monkeypatch.setattr(routes, "load_pdf", broken)

    response = client.post(
        "/documents/upload",
        files={"file": ("policy.pdf", FAKE_PDF, "application/pdf")},
    )

    assert response.status_code == 500
    assert list(upload_dir.iterdir()) == []


def test_delete_unknown_document_returns_404(monkeypatch):
    monkeypatch.setattr(routes, "delete_document", lambda name: 0)

    assert client.delete("/documents/missing.pdf").status_code == 404


def test_query_returns_answer_and_sources(monkeypatch):
    monkeypatch.setattr(
        routes,
        "generate_answer",
        lambda session_id, query: {
            "answer": "42",
            "sources": [{"source": "a.pdf", "page": 1}],
        },
    )

    response = client.post("/query", json={"session_id": "s1", "query": "q?"})

    assert response.status_code == 200
    assert response.json()["sources"][0]["page"] == 1


def test_query_llm_failure_returns_502(monkeypatch):
    def broken(session_id, query):
        raise RuntimeError("Groq is down")

    monkeypatch.setattr(routes, "generate_answer", broken)

    response = client.post("/query", json={"session_id": "s1", "query": "q?"})

    assert response.status_code == 502


def test_query_rejects_empty_question():
    response = client.post("/query", json={"session_id": "s1", "query": ""})

    assert response.status_code == 422
