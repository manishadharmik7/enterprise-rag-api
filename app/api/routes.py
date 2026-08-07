# from chromadb.app import settings
from app.config import settings
from langchain_chroma import Chroma
from fastapi.responses import StreamingResponse

from app.config.settings import VECTOR_DB_PATH
from app.models.schemas import QueryRequest, UploadResponse
from app.services.chunking import split_documents
from app.services.embeddings import get_embedding_model
from app.services.ingestion import load_pdf
from app.services.rag_pipeline import generate_answer
from app.services.vectorstore import create_vector_store
from app.utils.loggers import logger
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.document_service import list_documents

from app.services.rag_pipeline import (
    generate_answer,
    generate_stream
)

import os
import uuid

router = APIRouter()

@router.post("/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    
    logger.info(f"Uploading file: {file.filename}")
    if (
                not file.filename.lower().endswith(".pdf")
                or file.content_type != "application/pdf"
        ):
                raise HTTPException(
                    status_code=400,
                    detail="Only PDF files are supported."
                )

    upload_path = os.path.join("uploads", file.filename)
    logger.info(f"Upload path: {upload_path}")

    try:

        # Save uploaded file
        with open(upload_path, "wb") as buffer:
            buffer.write(await file.read())

        # Load PDF
        documents = load_pdf(upload_path)
        logger.info(f"Loaded {len(documents)} pages.")

        # Generate document ID
        document_id = str(uuid.uuid4())
        logger.info(f"Document ID: {document_id}")

        # Add metadata
        for doc in documents:
            doc.metadata["document_id"] = document_id

        logger.info(f"Assigned document_id to {len(documents)} pages.")

        # Chunk documents
        chunks = split_documents(documents)
        logger.info(f"Created {len(chunks)} chunks.")

        # Create embeddings
        create_vector_store(chunks)
        logger.info("Embeddings created and stored in ChromaDB.")

        logger.info(f"{file.filename} uploaded successfully.")

        return {
            "message": f"{file.filename} uploaded successfully."
        }

    except Exception:
        logger.exception("Upload failed")

        raise HTTPException(
            status_code=500,
            detail="Failed to process uploaded PDF."
        )

@router.post("/query")
def query_documents(request: QueryRequest):
    return generate_answer(
        request.session_id,
        request.query
    )

@router.get("/documents")
def documents():
    return list_documents()

@router.delete("/documents/{document_name}")
def delete_document(document_name: str):

    embedding_model = get_embedding_model()

    vector_store = Chroma(
        collection_name=settings.CHROMA_COLLECTION_NAME,
        persist_directory=VECTOR_DB_PATH,
        embedding_function=embedding_model,
    )

    existing_data = vector_store.get()

    ids_to_delete = []

    for doc_id, metadata in zip(
        existing_data["ids"],
        existing_data["metadatas"]
    ):

        if os.path.basename(metadata["source"]) == document_name:
            ids_to_delete.append(doc_id)

    if not ids_to_delete:
        raise HTTPException(
                status_code=404,
                detail=f"Document '{document_name}' not found."
            )
    
    vector_store.delete(ids=ids_to_delete)
    return {"message": f"Document '{document_name}' deleted successfully."}

@router.post("/query/stream")
def stream_query(request: QueryRequest):

    return StreamingResponse(
        generate_stream(
            request.session_id,
            request.query
        ),
        media_type="text/plain"
    )

@router.get("/health")
def health_check():
    return {"status": "healthy"}

@router.post("/chat")
def chat():
    return {
        "message": "Chat endpoint coming soon."
    }

