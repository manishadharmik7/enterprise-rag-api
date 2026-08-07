from langchain_core.documents import Document
from langchain_chroma import Chroma
from app.services.embeddings import get_embedding_model
from app.config.settings import VECTOR_DB_PATH
from app.config import settings

def create_vector_store(documents: list[Document]):
    """
    Store document embeddings in ChromaDB.
    """
    embedding_model = get_embedding_model()

    vector_store = Chroma(
        collection_name=settings.CHROMA_COLLECTION_NAME,
        persist_directory=VECTOR_DB_PATH,
        embedding_function=embedding_model,
    )

    existing_data = vector_store.get()
    documents = {}
    
    current_source = documents[0].metadata["source"]
    ids_to_delete = []

    for doc_id, metadata in zip(
        existing_data["ids"],
        existing_data["metadatas"]
    ):
        if metadata['source'] == current_source:
            ids_to_delete.append(doc_id)

    if ids_to_delete:
        vector_store.delete(ids=ids_to_delete)   

    vector_store.add_documents(documents)

    return vector_store

