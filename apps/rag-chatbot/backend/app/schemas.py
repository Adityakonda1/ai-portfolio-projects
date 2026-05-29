from pydantic import BaseModel


class DocumentMeta(BaseModel):
    id: str
    filename: str
    status: str


class ChatRequest(BaseModel):
    question: str
    session_id: str = "default"


class Citation(BaseModel):
    document_id: str
    filename: str
    snippet: str


class ChatResponse(BaseModel):
    answer: str
    citations: list[Citation]
