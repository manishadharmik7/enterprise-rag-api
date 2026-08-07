from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(
    title="Enterprise Agentic RAG API",
    version="1.0.0",
    description="Production-style Enterprise Agentic RAG System"
)

app.include_router(router)