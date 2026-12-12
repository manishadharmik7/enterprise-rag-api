import os
import re
import uuid

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

from app.config import settings
from app.models.schemas import (
    DocumentInfo,
    MessageResponse,
    QueryRequest,
    QueryResponse,
    UploadResponse,
)
from app.services.chunking import split_documents
from app.services.document_service import list_documents
from app.services.ingestion import load_pdf
from app.services.rag_pipeline import generate_answer, generate_stream
from app.services.vectorstore import add_document, delete_document
from app.utils.loggers import logger

router = APIRouter()

MAX_UPLOAD_BYTES = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024


def safe_filename(filename: str | None) -> str:
    """
    Keep only the final file name, so a name like "../../main.py"
    cannot write outside the uploads folder.
    """
    name = re.split(r"[\\/]", filename or "")[-1].strip()

    if not name or name.startswith(".") or not name.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    return name


# Plain `def` (not `async def`): FastAPI runs it in a worker thread,
# so slow work like embedding doesn't block other requests.
@router.post("/documents/upload", response_model=UploadResponse)
def upload_document(file: UploadFile = File(...)):
    document_name = safe_filename(file.filename)
    logger.info(f"Uploading file: {document_name}")

    content = file.file.read(MAX_UPLOAD_BYTES + 1)

    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File is larger than {settings.MAX_UPLOAD_SIZE_MB} MB.",
        )

    # Check the file really is a PDF, not just named like one.
    if not content.startswith(b"%PDF"):
        raise HTTPException(status_code=400, detail="File is not a valid PDF.")

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    final_path = os.path.join(settings.UPLOAD_DIR, document_name)
    temp_path = os.path.join(settings.UPLOAD_DIR, f".tmp-{uuid.uuid4()}.pdf")

    try:
        # Write to a temporary file first, so a failed upload never
        # overwrites a good file that is already indexed.
        with open(temp_path, "wb") as buffer:
            buffer.write(content)

        pages = load_pdf(temp_path)
        document_id = str(uuid.uuid4())

        for page in pages:
            page.metadata["source"] = final_path
            page.metadata["document_name"] = document_name
            page.metadata["document_id"] = document_id

        chunks = split_documents(pages)
        replaced = add_document(chunks, document_name)

        os.replace(temp_path, final_path)

    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))

    except Exception:
        logger.exception("Upload failed")
        raise HTTPException(
            status_code=500, detail="Failed to process uploaded PDF."
        )

    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    logger.info(
        f"{document_name}: {len(pages)} pages, {len(chunks)} chunks indexed."
    )

    return UploadResponse(
        message=f"{document_name} uploaded successfully.",
        document_name=document_name,
        pages=len(pages),
        chunks=len(chunks),
        replaced_existing=replaced > 0,
    )


@router.get("/documents", response_model=list[DocumentInfo])
def documents():
    return list_documents()


@router.delete("/documents/{document_name}", response_model=MessageResponse)
def remove_document(document_name: str):
    deleted = delete_document(document_name)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail=f"Document '{document_name}' not found.",
        )

    file_path = os.path.join(settings.UPLOAD_DIR, os.path.basename(document_name))
    if os.path.exists(file_path):
        os.remove(file_path)

    logger.info(f"Deleted {document_name} ({deleted} chunks).")

    return {"message": f"Document '{document_name}' deleted successfully."}


@router.post("/query", response_model=QueryResponse)
def query_documents(request: QueryRequest):
    try:
        return generate_answer(request.session_id, request.query)

    except Exception:
        logger.exception("Query failed")
        raise HTTPException(
            status_code=502,
            detail="The answer could not be generated. Please try again.",
        )


@router.post("/query/stream")
def stream_query(request: QueryRequest):
    return StreamingResponse(
        generate_stream(request.session_id, request.query),
        media_type="text/plain",
    )


@router.get("/health")
def health_check():
    return {"status": "healthy"}
