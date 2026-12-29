# Validation performed

- 11 backend integration tests passed with the environment's Python 3.12, FastAPI 0.141.1, scikit-learn 1.8.0, pypdf 6.21.4 and HTTPX 0.28.1. Requirements pin a separate compatible dependency set; CI is configured to test that exact set on GitHub, but CI has not run here.
- npm dependency install completed and the Next.js 15.5.12 production build succeeded; package lock included.
- Started the built Next.js server and FastAPI together against SQLite; verified the homepage responds, the proxy returns the seeded 240 ledger rows/count, a PDF multipart upload extracts the expected invoice amount, and a subsequent question returns the uploaded PDF among cited sources.
- Executed the retrieval fixture evaluation, offline synthetic ML comparison and 100-request/5-concurrency local HTTP benchmark; raw output is in validation/. These are toy/demo measurements, not production throughput or model quality claims. Do not use them as evidence of large-scale performance.
- YAML parsed for Compose, Kubernetes, Prometheus, Grafana datasource and CI. No Docker daemon, PostgreSQL server, Kubernetes cluster, Airflow runtime, Grafana or Ollama runtime was available for live integration testing. Their configuration remains unverified operationally.
- Browser automation was attempted but Chromium's binary was missing; the visual layout and browser click workflows were not verified. The server and HTTP API proxy were verified independently.
- No real financial data or API secrets included. Not security-audited or cleared for production use.

Run the tests again locally and execute CI after pushing. Verify each optional integration before mentioning it as deployed experience.
