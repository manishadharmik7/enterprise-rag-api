import os
from functools import lru_cache

from langchain_chroma import Chroma
from langchain_core.documents import Document

from app.config import settings
from app.services.embeddings import get_embedding_model

# Increases every time documents are added or deleted.
# The BM25 index in retrieval.py uses it to know when to rebuild.
_corpus_version = 0


def get_corpus_version() -> int:
    return _corpus_version


def _bump_corpus_version() -> None:
    global _corpus_version
    _corpus_version += 1


@lru_cache(maxsize=1)
def get_vector_store() -> Chroma:
    """
    Open the ChromaDB collection once and reuse it.
    """
    return Chroma(
        collection_name=settings.CHROMA_COLLECTION_NAME,
        persist_directory=settings.VECTOR_DB_PATH,
        embedding_function=get_embedding_model(),
    )


def document_name_of(metadata: dict) -> str:
    """
    File name of the document a chunk belongs to.
    Older chunks only have "source" (a path), newer ones also have "document_name".
    """
    return metadata.get("document_name") or os.path.basename(
        metadata.get("source", "")
    )


def _ids_for_document(vector_store: Chroma, document_name: str) -> list[str]:
    data = vector_store.get(include=["metadatas"])

    return [
        chunk_id
        for chunk_id, metadata in zip(data["ids"], data["metadatas"])
        if document_name_of(metadata) == document_name
    ]


def add_document(chunks: list[Document], document_name: str) -> int:
    """
    Store chunks for one document. If a document with the same name
    already exists, its old chunks are replaced.

    Returns the number of old chunks that were replaced.
    """
    if not chunks:
        raise ValueError("No text could be extracted from the document.")

    vector_store = get_vector_store()

    old_ids = _ids_for_document(vector_store, document_name)
    if old_ids:
        vector_store.delete(ids=old_ids)

    vector_store.add_documents(chunks)
    _bump_corpus_version()

    return len(old_ids)


def delete_document(document_name: str) -> int:
    """
    Delete every chunk of a document. Returns how many chunks were deleted.
    """
    vector_store = get_vector_store()

    ids = _ids_for_document(vector_store, document_name)
    if ids:
        vector_store.delete(ids=ids)
        _bump_corpus_version()

    return len(ids)
