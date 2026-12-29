# Operational runbook (demo)
- API health: GET /health; if database connection fails, inspect backend and PostgreSQL logs.
- Upload failure: confirm selectable PDF text or UTF-8; inspect status and error. OCR is out of scope.
- Missing evidence: ask a specific question using words in the source. Inspect retrieved scores and excerpts; low similarity is not a probability of truth.
- Unexpected duplicate flags: inspect reference field; synthetic duplicates are deliberate. No auto-payment actions.
- Airflow: open the scheduler UI, enable finintel_daily_quality, trigger it, inspect task logs. It reports date freshness for the deliberately historical synthetic ledger.
- Grafana: open Explore, use Prometheus datasource, query sum(rate(finintel_requests_total[5m])) or sum(rate(finintel_request_seconds_sum[5m])) / sum(rate(finintel_request_seconds_count[5m])).
- Rebuild only: docker compose build; restart: docker compose restart backend. Data is retained in named volume.
- Reset synthetic data (destructive): docker compose down -v, then docker compose up --build. This deletes the demo database and ops volumes.
- No automated backups or HA; no personal data should be uploaded.
