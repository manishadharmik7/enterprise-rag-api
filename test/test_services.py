"""
Unit tests for the pure logic: chunking, memory, fusion, prompt, citations.
No network, no LLM, no embedding model needed.
"""

from langchain_core.documents import Document

from app.config import settings
from app.services import memory
from app.services.chunking import split_documents
from app.services.rag_pipeline import NO_ANSWER, build_prompt, extract_sources
from app.services.retrieval import reciprocal_rank_fusion, tokenize


def doc(text: str, name: str = "a.pdf", page: int = 0) -> Document:
    return Document(
        page_content=text,
        metadata={"source": f"uploads/{name}", "document_name": name, "page": page},
    )


# ---------- chunking ----------

def test_chunks_respect_size_and_keep_metadata():
    page = doc("word " * 1000, page=4)

    chunks = split_documents([page])

    assert len(chunks) > 1
    assert all(len(c.page_content) <= settings.CHUNK_SIZE for c in chunks)
    assert all(c.metadata["page"] == 4 for c in chunks)


# ---------- memory ----------

def test_memory_keeps_sessions_separate():
    memory.conversation_store.clear()

    memory.save_message("s1", "user", "hello")
    memory.save_message("s2", "user", "other")

    assert memory.format_history("s1") == "User: hello\n"
    assert memory.format_history("unknown") == ""


def test_memory_sends_only_recent_messages():
    memory.conversation_store.clear()

    for i in range(settings.MAX_HISTORY_MESSAGES + 5):
        memory.save_message("s", "user", f"msg{i}")

    history = memory.format_history("s")

    assert "msg0\n" not in history
    assert f"msg{settings.MAX_HISTORY_MESSAGES + 4}" in history
    assert history.count("\n") == settings.MAX_HISTORY_MESSAGES


# ---------- retrieval ----------

def test_tokenize_removes_punctuation():
    assert tokenize("What is RAG?") == ["what", "is", "rag"]


def test_rrf_prefers_documents_found_by_both_searches():
    a, b, c = doc("A"), doc("B"), doc("C")

    semantic = [a, b]
    keyword = [c, b]

    fused = reciprocal_rank_fusion([semantic, keyword], k=3)

    assert fused[0] is b          # in both lists -> highest score
    assert len(fused) == 3        # no duplicates


def test_rrf_respects_k():
    docs = [doc(str(i)) for i in range(10)]

    assert len(reciprocal_rank_fusion([docs], k=3)) == 3


# ---------- citations & prompt ----------

def test_sources_are_unique_and_one_based():
    docs = [doc("x", page=0), doc("y", page=0), doc("z", "b.pdf", page=2)]

    assert extract_sources(docs) == [
        {"source": "a.pdf", "page": 1},
        {"source": "b.pdf", "page": 3},
    ]


def test_sources_work_for_old_chunks_without_document_name():
    old = Document(page_content="x", metadata={"source": "uploads\\old.pdf", "page": 0})

    assert extract_sources([old])[0]["source"] == "old.pdf"


def test_prompt_contains_all_parts():
    prompt = build_prompt("User: hi\n", "some context", "my question")

    assert "User: hi" in prompt
    assert "<context>\nsome context\n</context>" in prompt
    assert "my question" in prompt
    assert NO_ANSWER in prompt
