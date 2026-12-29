# FinIntel — Enterprise Agentic AI & Financial Intelligence

A local-first, independent portfolio project aligned with Senior Data Scientist JD 19873. It is an original financial intelligence demo, not affiliated with the hiring company. It uses synthetic data and does not process actual payments.

## Quick start (recommended: Docker Desktop)

Requirements: Docker Desktop or Docker Engine with Compose v2. From this repository directory:

```bash
cp .env.example .env
docker compose up --build
```

Open http://localhost:3000 (dashboard), http://localhost:8000/docs (API docs). The database initializes and seeds five text documents and 240 synthetic transactions at first startup. No paid API or AI key is needed. Demo ports are loopback-only. Stop with Ctrl+C or `docker compose down` from another terminal.

## Without Docker (SQLite baseline)
Python 3.12 and Node.js 22 recommended. Use two terminals, from repository root:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

On Windows PowerShell activate with `.venv\Scripts\Activate.ps1`.

```bash
cd frontend
npm install
npm run dev
```

Open localhost:3000. Next.js proxies /api to localhost:8000. Run `npm run build` then `npm start` for a local release build.

## Demo walkthrough
1. Overview: inspect actual database counts, monthly synthetic ledger spend, and flagged transactions.
2. Documents: upload a sample TXT invoice or selectable-text PDF. Identical content produces the same document ID. PDF page references are retained. CSV is treated as text, not bulk ledger import.
3. AI workspace: ask "What is the policy for payments above USD 10,000?" or "Summarize audit anomalies and duplicate payments." Inspect source excerpts and the six-step agent trace.
4. Transactions: paginate the ledger. Audit alerts: review threshold/duplicate violations. These are not evidence of fraud.
5. Activity log: trigger a data-quality check and inspect operational history.
6. Optional Ollama: install and start Ollama separately, pull a model e.g. `ollama pull llama3.2`, then set `OLLAMA_URL=http://localhost:11434` and `OLLAMA_MODEL=llama3.2` before starting standalone API. For Compose use `http://host.docker.internal:11434`; configure Ollama binding securely so the container can reach it, not the public internet. Without Ollama, the app returns extractive evidence rather than LLM-generated prose. An unavailable Ollama falls back to extracts.

## Operations
Start optional Airflow, Prometheus and Grafana:
```bash
docker compose --profile ops up --build
```
- Airflow: localhost:8080, use generated standalone credentials printed in container logs. Enable and manually trigger `finintel_daily_quality` or wait for daily schedule.
- Prometheus: localhost:9090. Grafana: localhost:3001; local-only default credentials admin/admin, change at first login. Prometheus datasource is provisioned.
- See [operational runbook](docs/RUNBOOK.md).

## Kubernetes (template for local cluster)
The included YAML does not provision PostgreSQL. Supply a reachable PostgreSQL service, create a dedicated DB/user and use your own secret. For kind/minikube, build and load images into the cluster (or use a private image registry).
```bash
docker build -t finintel-backend:local backend
docker build --build-arg API_INTERNAL_URL=http://backend:8000 -t finintel-frontend:local frontend
# Example for kind:
kind load docker-image finintel-backend:local finintel-frontend:local
kubectl create secret generic finintel-db --from-literal=DATABASE_URL='postgresql://USER:PASSWORD@HOST:5432/DB'
kubectl apply -f infra/k8s/app.yaml
kubectl rollout status deployment/backend
kubectl rollout status deployment/frontend
kubectl exec deployment/backend -- python -c "from app.seed import seed; print(seed())"
kubectl port-forward svc/frontend 3000:3000
```
Replace placeholders; do not commit real credentials. Use a secret manager for shared infrastructure. The template is untested against a running cluster and is not HA or production-ready.

## Testing, reproducible synthetic data and evaluation
From repository root (use activated backend environment):
```bash
(cd backend && python -m unittest discover -s tests -v)
SQLITE_PATH=backend/data/finintel.db python scripts/seed.py --count 10000
SQLITE_PATH=backend/data/finintel.db python scripts/evaluate.py
python scripts/model_benchmark.py
python scripts/load_test.py --requests 100 --concurrency 5
```
For Docker seed larger ledger: `docker compose exec backend python -c "from app.seed import seed; print(seed(10000))"`. Seed is repeatable and only adds missing IDs; it does not delete existing rows. Load testing targets a running localhost API. Scripts print actual results from your environment rather than prefilled performance claims. Run model experiments on synthetic data only.

## API
| Endpoint | Purpose |
|---|---|
| GET /health | DB connectivity |
| GET /metrics | Prometheus counters and timing summaries |
| GET /api/overview | Counts, monthly spend, recent records |
| GET /api/documents | Document metadata |
| POST /api/documents | Multipart file field named file |
| POST /api/ask | JSON question |
| GET /api/transactions?limit=100&offset=0 | Paginated ledger |
| GET /api/alerts | Explainable review flags |
| GET /api/audit | Latest activity |
| POST /api/quality | Integrity and freshness checks |

Example: `curl -X POST http://localhost:8000/api/ask -H 'Content-Type: application/json' -d '{"question":"What are the audit requirements?"}'`

## Architecture and scope
- [Architecture and data model](docs/ARCHITECTURE.md)
- [JD 19873 coverage and honest resume bullets](docs/JD-19873.md)
- [Operations](docs/RUNBOOK.md)
- [Validation status](docs/VALIDATION.md)

**Implemented:** dashboard, Python REST service, invoice parsing, PDF/text chunking, lexical RAG, deterministic multi-agent coordination, synthetic ledger generation, audit rules, PostgreSQL-compatible schema, SQLite baseline, standalone tests, ML comparison script, retrieval and HTTP benchmark scripts.

**Provided but environment-dependent:** optional Ollama, PostgreSQL Compose service, Airflow DAG/profile, Prometheus and Grafana provisioning, Kubernetes resource templates, GitHub Actions workflow.

**Not implemented:** LangChain/LangFlow/LangGraph, dense semantic search, AWS Bedrock, Slack, SSO/RBAC, event streaming, OCR, tenant isolation, model deployment, actual financial workflows, or production scale/HA. Security controls are deliberately incomplete: do not expose publicly or upload sensitive data.
