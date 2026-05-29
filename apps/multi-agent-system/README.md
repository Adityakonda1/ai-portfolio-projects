# Multi-Agent AI Workflow System

Production-style AI operator platform that decomposes high-level goals into coordinated multi-agent execution.

## Features

- LangGraph orchestration (`planner -> researcher -> summarizer -> writer -> validator`)
- Tool usage (search, calculator, file read)
- Workflow state persistence (SQLite)
- Streaming workflow events to UI (SSE)
- Inspectable agent outputs and final report
- Test coverage for orchestration path
- Dockerized backend/frontend setup

## Architecture (Text Diagram)

```text
[React Frontend]
    |  POST /api/workflows + SSE /stream
    v
[FastAPI API Layer]
    v
[Workflow Service]
    v
[LangGraph Orchestrator]
    |- Planner Agent
    |- Research Agent (tool use)
    |- Summarizer Agent
    |- Writer Agent
    |- Validator Agent
    v
[SQLite State Store] + [Event Bus -> SSE]
```

## Run Locally

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Docker

```bash
docker compose up --build
```

## Environment

Copy `.env.example` to `.env` and set provider keys as needed.

## Screenshot Placeholders

- `docs/screenshots/workflow-overview.png`
- `docs/screenshots/agent-timeline.png`
