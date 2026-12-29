# Architecture

```mermaid
flowchart LR
  U[Analyst browser] --> N[Next.js dashboard]
  N --> F[FastAPI API]
  F --> P[(PostgreSQL or SQLite)]
  F --> D[PDF and text extractor]
  D --> C[Overlapping text chunks]
  C --> P
  F --> A[Coordinator]
  A --> R[Research: TF-IDF retrieval]
  A --> B[Finance: ledger summaries]
  A --> Q[Audit: rules]
  R --> V[Evidence validation]
  B --> V
  Q --> V
  V --> O[Reporter: excerpts or Ollama]
  O --> F
  F --> M[Prometheus metrics]
  M --> G[Grafana]
  AF[Airflow scheduled DAG] --> F
```

## Design and data flow

- A Next.js server rewrite forwards browser requests to FastAPI, avoiding exposing database credentials or model endpoints.
- A document is read from PDF text or UTF-8, metadata is extracted by explicit regular expressions, then chunked within page boundaries (900 characters with 150 overlap); a hash makes identical uploads idempotent. Binary files are not persisted. The relational store retains text and chunk provenance.
- The research agent computes a TF-IDF vector space over stored chunks plus the query, ranks by cosine similarity, and returns page/document identifiers. This is lexical vector retrieval, not embeddings, an ANN index, or semantic ranking.
- The coordinator conditionally invokes structured finance and audit steps. Validation restricts the reporter inputs to actual retrieval/ledger outputs; it does not guarantee factual accuracy of LLM output. The reporter can call Ollama or fall back to exact excerpts. User uploads must be treated as untrusted.
- Transaction audit findings use fixed illustrative thresholds and duplicate-reference checks. They are review signals, not fraud determinations.
- An audit log records ingest, questions (counts and mode only), seed operations and quality checks.
- Airflow calls the quality endpoint daily, logs data freshness and retries failures. Prometheus observes in-process HTTP request counts and timing summaries. Grafana uses the provisioned datasource.
- PostgreSQL is the Compose store. SQLite supports local testing. Schema creation is idempotent; migrations and backups must be introduced before real data.

## Data model
| Table | Purpose |
|---|---|
| documents | Source metadata and extracted text |
| chunks | Text and page provenance, FK to documents |
| transactions | Synthetic USD ledger |
| audits | Operational activity |

## Scaling plan (not implemented)
The seed generator batches inserts and supports up to one million requested ledger records, overview aggregates in SQL and alerts paginate indexed reference queries, but TF-IDF fitting is per request. This is intentionally transparent and suitable for a smaller portfolio demo. Before scale testing: add persistent semantic vector indexes, asynchronous ingestion queues, batch processing, distributed workers, per-tenant access controls and caches. Separate model serving and configure timeouts, tracing, SLOs and circuit breakers. Split the modular backend into services only when justified by operational needs. No throughput, concurrency or production volume is claimed.

## Security boundary
Local demo only; no SSO, RBAC, authentication, tenant isolation, rate limiting, secrets manager, or malware scanning. Uploads are capped at 10 MB / 100 PDF pages / 500k extracted characters, but this is not a hardened parser. Bind ports to loopback and use synthetic data. LLM output is unverified; no payment execution endpoints exist. Kubernetes manifests are private-cluster examples, not an internet-facing production rollout. Require TLS, authentication, authorization, audit retention, DB migrations and security review before real use.
