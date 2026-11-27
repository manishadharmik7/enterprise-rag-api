from langchain_huggingface import HuggingFaceEmbeddings
from app.config.settings import EMBEDDING_MODEL

def get_embedding_model():
    """
    Load and return the embedding model.

    Returns:
        HuggingFaceEmbeddings: Embedding model used for generating vector embeddings.
    """

    embedding_model = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL
    )

    return embedding_model
