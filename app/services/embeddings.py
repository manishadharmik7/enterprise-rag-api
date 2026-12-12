from functools import lru_cache

from langchain_huggingface import HuggingFaceEmbeddings

from app.config.settings import EMBEDDING_MODEL


@lru_cache(maxsize=1)
def get_embedding_model() -> HuggingFaceEmbeddings:
    """
    Load the embedding model once and reuse it.

    Loading a sentence-transformers model takes seconds, so it must not
    happen on every request.
    """
    return HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
