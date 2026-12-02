# MediAssist AI
Informational/administrative healthcare assistant. NEVER diagnose, prescribe, or advise treatment.

## Stack
FE: React, TypeScript, Vite, Tailwind, React Router, TanStack Query
BE: Python Python 3.13, FastAPI, SQLAlchemy 2, Alembic, Pydantic v2, JWT
DB: PostgreSQL + pgvector
AI: LangChain, LangGraph, Ollama (local LLM), HF embeddings
Ops: Docker, GitHub Actions, pytest
Env: macOS, zsh, VS Code

## Structure
frontend/ backend/app/{api,core,models,schemas,services,ai} backend/tests data/ docs/

## Rules
- Output code and commands only. No explanations unless asked. Brief comments only.
- Use current stable library versions and official APIs. If unsure, say so.
- Smallest change that fully completes the task. Don't touch unrelated files.
- Production quality: type hints, typed TS (no `any`), input validation, error handling, env-based config.
- No secrets in code. .env gitignored; provide .env.example.
- Synthetic data only.
- AI answers must be grounded in retrieved sources, cite them, and say "insufficient information" when unsupported.
- Run/verify commands where possible and fix errors before finishing.
- macOS/zsh commands only. Ask before destructive commands.