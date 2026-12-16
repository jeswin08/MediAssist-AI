# Files created by stage

Existing routes, frontend pages, tests, configuration and models were updated in place. This list covers new files only.

## 1. Model foundation

- `backend/app/ai/llm.py`

## 2. Knowledge and retrieval

- `backend/app/ai/rag.py`
- `backend/app/ai/retriever.py`
- `backend/app/ai/verifier.py`
- `backend/app/scripts/ingest_corpus.py`
- `backend/app/services/documents.py`
- `backend/app/services/ingestion.py`
- `backend/app/services/public_url.py`
- `backend/migrations/versions/rag.py`
- `backend/tests/test_rag.py`
- `data/knowledge/albumin.md`
- `data/knowledge/alt.md`
- `data/knowledge/calcium.md`
- `data/knowledge/cardiology.md`
- `data/knowledge/cbc.md`
- `data/knowledge/cholesterol.md`
- `data/knowledge/clinics.md`
- `data/knowledge/creatinine.md`
- `data/knowledge/directory.md`
- `data/knowledge/ferritin.md`
- `data/knowledge/glucose.md`
- `data/knowledge/hba1c.md`
- `data/knowledge/hematocrit.md`
- `data/knowledge/hemoglobin.md`
- `data/knowledge/platelets.md`
- `data/knowledge/potassium.md`
- `data/knowledge/pressure.md`
- `data/knowledge/range.md`
- `data/knowledge/sodium.md`
- `data/knowledge/specialties.md`
- `data/knowledge/triglycerides.md`
- `data/knowledge/tsh.md`
- `data/knowledge/units.md`
- `data/knowledge/vitamin-d.md`
- `data/knowledge/wbc.md`
- `data/sources_public.json`

## 3. Report processing

- `backend/app/scripts/make_samples.py`
- `backend/app/services/report_parser.py`
- `backend/app/services/reports.py`
- `backend/migrations/versions/reports.py`
- `backend/tests/test_parser.py`
- `data/samples/sample1.pdf`
- `data/samples/sample2.pdf`
- `data/samples/sample3.png`
- `data/samples/sample4.pdf`

## 4. Routing and proposals

- `backend/app/ai/graph.py`
- `backend/app/ai/navigation.py`
- `backend/migrations/versions/graph.py`
- `backend/tests/test_graph.py`

## 5. Voice

- `frontend/src/features/chat/Voice.tsx`

## 6. Evaluation and monitoring

- `backend/app/core/monitoring.py`
- `backend/app/services/metrics.py`
- `backend/evals/dataset.jsonl`
- `backend/evals/results/20261216T132059Z.json`
- `backend/evals/results/20261216T132059Z.md`
- `backend/evals/results/20261216T132628Z.json`
- `backend/evals/results/20261216T132628Z.md`
- `backend/evals/results/20261216T132927Z.json`
- `backend/evals/results/20261216T132927Z.md`
- `backend/evals/results/20261216T133145Z.json`
- `backend/evals/results/20261216T133145Z.md`
- `backend/evals/results/20261216T133629Z.json`
- `backend/evals/results/20261216T133629Z.md`
- `backend/evals/run.py`
- `backend/tests/test_monitoring.py`

## 7. Security and privacy

- `backend/app/api/privacy.py`
- `backend/app/core/protection.py`
- `backend/app/services/validation.py`
- `backend/migrations/versions/privacy.py`
- `frontend/src/pages/Settings.tsx`

## 8. Containers and CI

- `.github/workflows/ci.yml`
- `.pre-commit-config.yaml`
- `backend/.dockerignore`
- `backend/Dockerfile`
- `backend/app/scripts/smoke_demo.py`
- `backend/entrypoint.sh`
- `backend/ruff.toml`
- `backend/vendor/.gitkeep`
- `docker-compose.prod.yml`
- `frontend/.dockerignore`
- `frontend/Dockerfile`
- `frontend/nginx.conf`
- `scripts/demo-env.zsh`

## 9. Documentation and license

- `LICENSE`
- `docs/ARCHITECTURE.md`
- `docs/DEMO_SCRIPT.md`
- `docs/DEPLOYMENT.md`
- `docs/EVALUATION.md`
- `docs/INTERVIEW_PREP.md`
- `docs/SAFETY.md`
- `docs/FILES.md`
