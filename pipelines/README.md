# pipelines — Prefect flows and offline jobs

> **Status:** stub — built out in Phases 5 and 7.

Long-running, scheduled, or batch work that doesn't belong in the synchronous
FastAPI backend.

## Planned flows

- `pipelines/scrape_competitors.py` (Phase 7) — weekly Prefect flow that
  fetches competitor listings from Apartments.com (and similar), validates
  with Pydantic, and upserts a dated snapshot into Postgres.
- `pipelines/embed_listings.py` (Phase 5) — one-shot + on-change script that
  Voyage-embeds unit descriptions and competitor listings into the
  `listing_embeddings` table (pgvector).
- `pipelines/data_quality.py` (Phase 9) — Great Expectations suites that run
  after each scrape and gate downstream dbt builds.
