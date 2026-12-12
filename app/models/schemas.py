from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=100)
    query: str = Field(..., min_length=1, max_length=2000)


class Source(BaseModel):
    source: str
    page: int


class QueryResponse(BaseModel):
    answer: str
    sources: list[Source]


class UploadResponse(BaseModel):
    message: str
    document_name: str
    pages: int
    chunks: int
    replaced_existing: bool


class DocumentInfo(BaseModel):
    document_name: str
    pages: int
    chunks: int


class MessageResponse(BaseModel):
    message: str
