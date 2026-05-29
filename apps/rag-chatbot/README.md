# Enterprise RAG Chatbot Platform

Production-style internal knowledge assistant that ingests documents, indexes chunks, retrieves relevant context, and answers with citations.

## Features

- Multi-format ingestion: PDF, DOCX, TXT, CSV
- Chunking and index-ready retrieval pipeline
- Retrieval + citation assembly
- Document management (upload, list, delete)
- Chat over indexed corpus with grounded references
- FastAPI backend + React/Tailwind frontend
- Dockerized deployment
- Core parser/chunking tests

## Architecture (Text Diagram)

```text
[React Frontend]
    |- Upload docs
    |- Chat + citations
    v
[FastAPI API]
    |- /documents/upload
    |- /documents
    |- /chat
    v
[Ingestion Pipeline]
    |- Parser (pdf/docx/txt/csv)
    |- Chunker
    |- Embedding/Index layer
    v
[Vector Store]
    v
[Retriever + Answer Composer]
    v
[Citation-backed Response]
```

## Run Locally

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8002
```

### Frontend

```bash
cd frontend
npm install
npm run dev -- --port 5174
```

## Docker

```bash
docker compose up --build
```

## Environment

Copy `.env.example` to `.env` and set provider keys as needed.

## Screenshot Placeholders

- `docs/screenshots/upload-dashboard.png`
- `docs/screenshots/chat-citations.png`
