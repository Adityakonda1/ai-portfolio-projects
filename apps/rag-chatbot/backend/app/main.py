from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.schemas import ChatRequest, ChatResponse, Citation, DocumentMeta
from app.services.parsers import chunk_text, parse_document
from app.services.vector_store import store

app = FastAPI(title="Enterprise RAG Chatbot API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)

UPLOAD_DIR = Path(settings.upload_dir)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
documents: dict[str, DocumentMeta] = {}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}


@app.post("/api/documents/upload", response_model=DocumentMeta)
async def upload_document(file: UploadFile = File(...)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".pdf", ".docx", ".txt", ".csv"}:
        raise HTTPException(status_code=400, detail="Unsupported file type")
    doc_id = str(uuid4())
    target_path = UPLOAD_DIR / f"{doc_id}_{file.filename}"
    target_path.write_bytes(await file.read())
    try:
        parsed = parse_document(target_path)
    except Exception as exc:  # pragma: no cover
        raise HTTPException(status_code=400, detail=f"Failed to parse document: {exc}") from exc
    chunks = chunk_text(parsed)
    store.add_chunks(doc_id, file.filename or "unknown", chunks)
    meta = DocumentMeta(id=doc_id, filename=file.filename or "unknown", status="indexed")
    documents[doc_id] = meta
    return meta


@app.get("/api/documents", response_model=list[DocumentMeta])
def list_documents():
    return list(documents.values())


@app.delete("/api/documents/{doc_id}")
def delete_document(doc_id: str):
    if doc_id not in documents:
        raise HTTPException(status_code=404, detail="Document not found")
    store.delete_document(doc_id)
    del documents[doc_id]
    return {"status": "deleted"}


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    chunks = store.query(request.question, top_k=4)
    if not chunks:
        return ChatResponse(answer="No relevant context found.", citations=[])
    citations = [
        Citation(document_id=chunk["id"], filename=chunk["filename"], snippet=chunk["text"][:220])
        for chunk in chunks
    ]
    joined = "\n".join(f"- [{c.filename}] {c.snippet}" for c in citations)
    answer = (
        "Grounded answer based on indexed documents:\n"
        f"{joined}\n\n"
        "This response is citation-backed from retrieved context."
    )
    return ChatResponse(answer=answer, citations=citations)
