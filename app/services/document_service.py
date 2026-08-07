import os
from langchain_chroma import Chroma

from app.config import settings
from app.config.settings import VECTOR_DB_PATH
from app.services.embeddings import get_embedding_model


def list_documents():

    embedding_model = get_embedding_model()

    vector_store = Chroma(
        collection_name=settings.CHROMA_COLLECTION_NAME,
        persist_directory=VECTOR_DB_PATH,
        embedding_function=embedding_model,
    )

    existing_data = vector_store.get()

    documents_dict = {}

    for metadata in existing_data["metadatas"]:

        document_name = os.path.basename(metadata["source"])

        if document_name not in documents_dict:
            documents_dict[document_name] = 1
        else:
            documents_dict[document_name] += 1

    result = []

    for document_name, pages in documents_dict.items():

        result.append(
            {
                "document_name": document_name,
                "pages": pages
            }
        )

    return result