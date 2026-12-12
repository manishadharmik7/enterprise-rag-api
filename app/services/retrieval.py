import re

from langchain_core.documents import Document
from rank_bm25 import BM25Okapi

from app.config import settings
from app.services.vectorstore import get_corpus_version, get_vector_store

RRF_K = 60  # standard constant from the Reciprocal Rank Fusion paper

# Cached BM25 index: rebuilt only when documents are added or deleted.
_bm25_cache: dict = {"version": None, "index": None, "documents": []}


def tokenize(text: str) -> list[str]:
    """Lowercase words without punctuation, so "RAG?" matches "rag"."""
    return re.findall(r"\w+", text.lower())


def _get_bm25_index() -> tuple[BM25Okapi | None, list[Document]]:
    version = get_corpus_version()

    if _bm25_cache["version"] != version:
        data = get_vector_store().get(include=["documents", "metadatas"])

        documents = [
            Document(page_content=text, metadata=metadata)
            for text, metadata in zip(data["documents"], data["metadatas"])
        ]

        _bm25_cache["documents"] = documents
        _bm25_cache["index"] = (
            BM25Okapi([tokenize(d.page_content) for d in documents])
            if documents
            else None
        )
        _bm25_cache["version"] = version

    return _bm25_cache["index"], _bm25_cache["documents"]


def _document_key(document: Document) -> tuple:
    return (document.page_content, str(sorted(document.metadata.items())))


def reciprocal_rank_fusion(
    ranked_lists: list[list[Document]], k: int
) -> list[Document]:
    """
    Merge several ranked lists into one.
    Each document gets 1 / (RRF_K + rank) from every list it appears in,
    so documents ranked high by BOTH searches win.
    """
    scores: dict[tuple, float] = {}
    documents: dict[tuple, Document] = {}

    for ranked in ranked_lists:
        for rank, document in enumerate(ranked, start=1):
            key = _document_key(document)
            documents[key] = document
            scores[key] = scores.get(key, 0) + 1 / (RRF_K + rank)

    best = sorted(scores, key=scores.get, reverse=True)

    return [documents[key] for key in best[:k]]


def retrieve_documents(query: str, k: int | None = None) -> list[Document]:
    """
    Hybrid retrieval:
    1. Semantic vector search (meaning)
    2. BM25 keyword search (exact words)
    3. Reciprocal Rank Fusion to merge both rankings
    """
    if k is None:
        k = settings.TOP_K_RESULTS

    candidate_k = max(k * 3, 10)

    semantic_results = get_vector_store().similarity_search(
        query=query,
        k=candidate_k,
    )

    bm25, all_documents = _get_bm25_index()

    if bm25 is None:
        return semantic_results[:k]

    scores = bm25.get_scores(tokenize(query))

    top_indexes = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True,
    )[:candidate_k]

    # Ignore documents that share no word with the query.
    bm25_results = [all_documents[i] for i in top_indexes if scores[i] > 0]

    return reciprocal_rank_fusion([semantic_results, bm25_results], k)
