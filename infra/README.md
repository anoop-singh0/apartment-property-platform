# infra — Docker, deploy configs, secrets

> **Status:** stub — built out in Phase 12.

## Planned contents

- `docker-compose.yml` — full local dev stack (Postgres + MLflow + Prefect
  worker + FastAPI + Next.js + Evidence).
- `docker-compose.mlflow.yml` — standalone MLflow server (Postgres backend +
  MinIO S3-compatible artifact store).
- `Dockerfile.api` — multi-stage production image for the FastAPI service.
- `railway.json` — Railway deploy config for the API.
- `secrets/` — git-ignored directory for service-account JSON and similar
  files. The directory itself is tracked via `.gitkeep`.
