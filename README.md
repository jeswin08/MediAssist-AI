# MediAssist AI

Synthetic data only. The patient workspace includes an informational assistant, report uploads, a directory and appointment requests. Admins manage sources and inspect usage. Approval records a request locally. It does not book a clinic slot. No model, retrieval service or OCR runs. Real uploads remain uploaded with no explanation. Mock results are fabricated. The keyword filter is a placeholder.

## Local setup

Use macOS, zsh, Docker Desktop, Python 3.13 and Node 24. Run from the repository root. Preserve existing local configuration.

```zsh
cp -n .env.example .env
docker compose up -d --wait db
cd backend
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
if [[ ! -f .env ]]; then
  python - <<'PY'
from pathlib import Path
from secrets import token_hex
template = Path(".env.example").read_text()
Path(".env").write_text(template.replace("JWT_SECRET=", "JWT_SECRET="+token_hex(32)).replace("SEED_PASSWORD=", "SEED_PASSWORD="+token_hex(16)))
PY
fi
alembic upgrade head
python -m app.scripts.seed
uvicorn app.main:app --reload
```

Root POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB and POSTGRES_PORT must match backend DATABASE_URL. Defaults use port 5432. This workspace uses 55432 in both ignored files because 5432 was occupied. The example database credentials are local placeholders. Change them before first startup outside an isolated demo.

Backend settings include APP_ENV, CORS_ORIGINS (JSON array), JWT_SECRET (required, 32+ characters), JWT_ALGORITHM (HS256), ACCESS_TOKEN_MINUTES (30), UPLOAD_DIR (storage/uploads), MAX_UPLOAD_MB (5) and SEED_PASSWORD (8+ characters for seeding). The seed preserves existing accounts. Use independent secrets per deployment. Report files and usage queries persist locally.

In another terminal from the root run

```zsh
cd frontend
cp -n .env.example .env
npm ci
npm run dev
```

Open http://localhost:5173. Mock mode defaults to true. Use patient@example.com or admin@example.com with any synthetic password of at least eight characters. Mock state resets on reload. To use PostgreSQL set VITE_USE_MOCK=false in frontend/.env and restart Vite. Set VITE_API_URL to the server origin (default http://localhost:8000). The same seeded emails use SEED_PASSWORD from backend/.env. Tokens live in memory and sessionStorage.

## Verification

Run from the root with PostgreSQL and Uvicorn running. Tests use rollback transactions and temporary upload storage. The curl smoke test creates a synthetic account on each run and checks Swagger, OpenAPI, registration, login, current user and admin stats.

```zsh
(cd frontend && npm run build && npm run lint && npm test)
cd backend
source .venv/bin/activate
alembic upgrade head
alembic check
python -m app.scripts.seed
python -m app.scripts.seed
pytest -q
zsh tests/smoke.zsh
```

Browse http://localhost:8000/docs for request schemas. Run docker compose stop db to stop PostgreSQL while preserving its volume.
