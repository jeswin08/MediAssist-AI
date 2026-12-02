# MediAssist AI

## Prerequisites

- macOS with zsh
- Python 3.13
- Node.js 24 and npm
- Docker with Docker Compose

## Database

```zsh
cp .env.example .env
docker compose up -d --wait
docker compose ps
```

## Backend

```zsh
cd backend
cp .env.example .env
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

In another terminal:

```zsh
cd backend
source .venv/bin/activate
pytest
curl http://localhost:8000/health
```

## Frontend

```zsh
cd frontend
cp .env.example .env
npm install
npm run dev
```

Open the Vite URL (normally http://localhost:5173). The page reports the backend
health-check status.
