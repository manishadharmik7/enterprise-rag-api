from langchain_huggingface import HuggingFaceEmbeddings

def get_embedding_model():
    """
    Load and return the embedding model.

    Returns:
        HuggingFaceEmbeddings: Embedding model used for generating vector embeddings.
    """

    embedding_model = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    return embedding_model
