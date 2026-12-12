from fastapi import FastAPI

from app.api.routes import router

app = FastAPI(
    title="Enterprise Agentic RAG API",
    version="1.1.0",
    description="Hybrid-search RAG API over PDF documents with citations, memory and streaming",
)

app.include_router(router)
