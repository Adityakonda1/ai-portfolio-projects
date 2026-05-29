# AI Portfolio Projects Monorepo

This repository contains two production-style, resume-ready AI applications:

1. `apps/multi-agent-system` - Multi-Agent AI Workflow System
2. `apps/rag-chatbot` - Enterprise RAG Chatbot Platform

## Monorepo Structure

```text
ai-portfolio-projects/
  apps/
    multi-agent-system/
      backend/
      frontend/
      shared/
      README.md
      docker-compose.yml
    rag-chatbot/
      backend/
      frontend/
      shared/
      README.md
      docker-compose.yml
```

## Quick Start

Run each app independently using its local README:

- `apps/multi-agent-system/README.md`
- `apps/rag-chatbot/README.md`

## Git Setup

```bash
cd ai-portfolio-projects
git init
git add .
git status   # confirm no node_modules, .db, uploads, or .env files
git commit -m "Add multi-agent workflow and enterprise RAG portfolio apps"
git remote add origin https://github.com/<your-username>/<repo-name>.git
git push -u origin main
```

**Note:** Runtime files (`workflow.db`, uploaded documents) are gitignored. Copy `.env.example` to `.env` locally after cloning.
