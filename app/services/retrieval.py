from langchain_core.documents import Document
from langchain_chroma import Chroma

from app.services.embeddings import get_embedding_model
from app.config.settings import VECTOR_DB_PATH
from app.config import settings

def retrieve_documents(query: str,k: int = 3) -> list[Document]:
    """
    Retrieve the most relevant documents from ChromaDB.
    """

    embedding_model = get_embedding_model()

    vector_store = Chroma(
        collection_name=settings.CHROMA_COLLECTION_NAME,
        persist_directory=VECTOR_DB_PATH,
        embedding_function=embedding_model,
    )

    results = vector_store.similarity_search(
        query=query,
        k=settings.TOP_K_RESULTS
    )

    return results