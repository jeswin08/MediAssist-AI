# MediAssist AI

[![CI](https://github.com/jeswin08/MediAssist-AI/actions/workflows/ci.yml/badge.svg)](https://github.com/jeswin08/MediAssist-AI/actions/workflows/ci.yml)
[![License MIT](https://img.shields.io/badge/license-MIT-teal)](LICENSE)

> **Not a medical device. Not medical advice.** This is a synthetic educational and administrative demo. Never submit real patient information. Consult a qualified clinician for personal questions.

## Features

- Ask general questions with source snippets, a verification pass and an explicit insufficient-information response.
- Compare synthetic lab values with printed reference intervals. Try two native PDFs, a scanned PNG and an image-only PDF from [data/samples](data/samples).
- Search 12 departments and review proposed appointments. Approval only updates a local record.
- Dictate text for review and play answers aloud when the browser supports speech.
- Index reviewed references, inspect flags and latency, export personal records or delete an account.

The 25 original articles in [data/knowledge](data/knowledge) are **demo content**. The ten [public URLs](data/sources_public.json) are suggestions only. Check reuse terms before importing. The five legacy sample directory sources are placeholders and intentionally unindexed.

## Quick start

Use Docker Desktop, Ollama on the Mac host and zsh. From the root run

```zsh
ollama pull llama3.2:3b
ollama pull nomic-embed-text
zsh scripts/demo-env.zsh
docker compose -f docker-compose.prod.yml up -d --build --wait
docker compose -f docker-compose.prod.yml exec -T backend python -m app.scripts.seed
docker compose -f docker-compose.prod.yml exec -T backend python -m app.scripts.ingest_corpus
curl -fsS http://localhost/health/ai
```

Open [MediAssist](http://localhost). Use patient@example.com or admin@example.com with SEED_PASSWORD from the ignored backend/.env. Check that all AI health flags are true. The entrypoint migrates automatically. This demo uses a separate project and volumes from development.

## Native development and tests

Install Python 3.13, Node 24, Tesseract and Poppler. Pull the models above. Root POSTGRES_PORT and backend DATABASE_URL must agree. Defaults use 5432. The existing Mac workspace uses 55432 to avoid a conflict. Keep development credentials local and replace the example values before sharing a host.

```zsh
brew install tesseract poppler
zsh scripts/demo-env.zsh
docker compose up -d --wait db
cd backend
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
alembic upgrade head
alembic check
python -m app.scripts.seed
python -m app.scripts.ingest_corpus
pytest -q -m 'not integration'
pytest -q -m integration
ruff check .
python -m evals.run
uvicorn app.main:app --reload
```

Run the frontend from a second root terminal. Use VITE_USE_MOCK=false for the real API. VITE_USE_MOCK=true provides in-memory demos with the same emails and an arbitrary synthetic password of eight or more characters. Restart Vite after changes.

```zsh
cd frontend
cp -n .env.example .env
npm ci
npm run lint
npm test
npm run build
npm run dev
```

Visit [Vite](http://localhost:5173) or [development Swagger](http://localhost:8000/docs). Run these optional checks from the repository root after preparing the relevant servers.

```zsh
(cd backend && source .venv/bin/activate && python -m app.scripts.smoke_demo) # Compose on port 80
(cd backend && source .venv/bin/activate && zsh tests/smoke.zsh) # native API on port 8000
(cd backend && source .venv/bin/activate && pip install pip-audit && pip-audit --local)
(cd frontend && npm audit --audit-level=high)
```

Regenerate the fixtures with python -m app.scripts.make_samples from backend. CI runs on pushes and pull requests. Live inference stays local.

## Configuration

| Setting | Purpose |
|---|---|
| POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB, POSTGRES_PORT | Development database connection |
| DEMO_DB_PASSWORD | Root secret for the separate Compose demo |
| APP_ENV, DATABASE_URL | Environment and PostgreSQL psycopg URL |
| JWT_SECRET, JWT_ALGORITHM, ACCESS_TOKEN_MINUTES | Random signing key, HS256, 30 minutes |
| SEED_PASSWORD | Local demo account provisioning |
| CORS_ORIGINS, TRUSTED_HOSTS | JSON arrays of allowed origins and hosts |
| LLM_PROVIDER, OLLAMA_BASE_URL, LLM_API_KEY | Local Ollama by default, optional hosted compatible HTTPS server |
| CHAT_MODEL, EMBED_MODEL, EMBED_DIM | Configured models and 768-dimensional vector columns |
| RETRIEVAL_TOP_K, MIN_SIMILARITY | Five candidates and 0.45 minimum cosine similarity |
| CHUNK_SIZE, CHUNK_OVERLAP | 800 characters with 120 overlap |
| UPLOAD_DIR, MAX_UPLOAD_MB | Private storage and 5 MiB upload cap |
| LOG_QUERY_TEXT | Disabled by default |
| VITE_API_URL, VITE_USE_MOCK | API origin and local mock switch |

## Architecture and screenshots

React → nginx → FastAPI → LangGraph, PostgreSQL with pgvector and host Ollama. [Architecture diagrams](docs/ARCHITECTURE.md) cover the graph, sequence, ingestion and data model.

| Planned image | Placeholder |
|---|---|
| Architecture overview | Export the system Mermaid diagram here |
| Assistant | Capture an expanded citation using demo content |
| Reports | Capture the sample1.pdf results |
| Dashboard | Capture route distribution and flagged review |

## Results and limits

The [60-case evaluation](docs/EVALUATION.md) produced citations for 24/25 answerable prompts, abstained on 10/10 missing topics and matched zero forbidden patterns. This synthetic suite cannot establish clinical reliability. The judge shares the generator's weaknesses. OCR can misread rows. Browser speech may use external processing. Background tasks and rate limits are process-local.

Roadmap priorities include reviewed content, independent evaluation, a durable job queue, isolated file processing and shared rate counters.

[Safety](docs/SAFETY.md) · [Deployment](docs/DEPLOYMENT.md) · [Five-minute demo](docs/DEMO_SCRIPT.md) · [Interview preparation](docs/INTERVIEW_PREP.md) · [MIT license](LICENSE)
