# Deployment

## Local demo on macOS

Install Docker Desktop, Ollama and zsh. Ensure port 80 is free. Run from the repository root. Ollama runs on the host and the backend connects through host.docker.internal. Keep the model port private.

```zsh
ollama pull llama3.2:3b
ollama pull nomic-embed-text
zsh scripts/demo-env.zsh
docker compose -f docker-compose.prod.yml up -d --build --wait
docker compose -f docker-compose.prod.yml exec -T backend python -m app.scripts.seed
docker compose -f docker-compose.prod.yml exec -T backend python -m app.scripts.ingest_corpus
curl -fsS http://localhost/health/ai
```

Open http://localhost and sign in with patient@example.com or admin@example.com. Read SEED_PASSWORD privately from backend/.env. The helper creates missing secrets, preserving existing nonempty values. Use hexadecimal DEMO_DB_PASSWORD for URL compatibility. Never commit environment files. Seed does not change existing passwords. The demo project has separate database and upload volumes. Keep the generated credentials for restarts.

The backend applies migrations before serving traffic. The frontend image serves static assets and proxies API and health routes. Production mode disables Swagger. A healthy API process can have unavailable models. Check all three fields of the AI health response. If they are false, check Ollama is running, model tags match and Docker Desktop can reach the host.

```zsh
docker compose -f docker-compose.prod.yml ps
docker compose -f docker-compose.prod.yml logs --tail 50 backend
docker compose -f docker-compose.prod.yml stop
```

The Dockerfile uses public package registries by default. This workspace used a local, ignored ARM64 build cache after Docker network timeouts. An empty backend/vendor directory with its tracked .gitkeep selects online installation. Keep wheel caches architecture-specific. Never commit the local package cache.

## Cloud demonstration

Build frontend with VITE_USE_MOCK=false and VITE_API_URL set to the HTTPS API origin without /api/v1. Publish dist on a static host with SPA fallback. Deploy backend/Dockerfile on a private container network behind a TLS proxy that overwrites forwarded headers. Do not expose the container port directly. Only trust the proxy. Set the browser origin and API host explicitly. Provide a persistent, private filesystem at UPLOAD_DIR or adapt storage for an object store.

Provision PostgreSQL with vector extension support. Use a migration principal with extension privileges and a restricted runtime principal. Supply a TLS-enabled SQLAlchemy psycopg URL. Run one migration job before scaling workers. The default entrypoint also migrates, so override it when using a separate migration job. Use release-specific backups and check migration rollback on a disposable copy.

The laptop host alias is local to Docker Desktop. For a hosted model, choose a service implementing Ollama chat, structured JSON schemas, embeddings, tags and model information. Set LLM_PROVIDER=hosted_ollama, OLLAMA_BASE_URL to its HTTPS endpoint and LLM_API_KEY to a secret bearer credential. Configure CHAT_MODEL, EMBED_MODEL and EMBED_DIM before the initial migration. An incompatible API requires a provider adapter in app/ai/llm.py. No hosted credentials or services are included. Check current pricing, data retention, model licenses and reuse terms with each provider.

Required environment values are APP_ENV=production, JWT_SECRET, DATABASE_URL, CORS_ORIGINS, TRUSTED_HOSTS, UPLOAD_DIR and the model settings above. Set LOG_QUERY_TEXT=false. Configure ACCESS_TOKEN_MINUTES, MAX_UPLOAD_MB and retrieval settings to match the README. Adjust the reverse proxy upload cap if the backend limit changes. Set SEED_PASSWORD only for an isolated synthetic demo.

```zsh
alembic upgrade head
python -m app.scripts.seed
python -m app.scripts.ingest_corpus
```

Run these inside the configured backend environment. Mount the corpus at /srv/data/knowledge for the image. Never provision shared demo logins in a public deployment.

## Release checklist

- [ ] Restrict hosts, origins, proxy access, database privileges and outbound connections.
- [ ] Rotate generated secrets, enable TLS, encrypted storage and managed backups, and test restoration.
- [ ] Confirm extension availability, embedding dimension, model availability and reindex status.
- [ ] Run lint, tests, dependency audits, safety evaluation and a browser smoke test.
- [ ] Replace in-process tasks and counters before scaling. Monitor latency, disk use, failed indexing and throttling.
- [ ] Establish access review, deletion, incident response and source review procedures.
- [ ] Keep this project synthetic. A clinical product would require separate expert, privacy and regulatory assessment.
