"""Shared backend code — config, DB engine, SQLModel ORM models, logging.

Imported by `apps/api/`, `pipelines/`, `scripts/`. The web (Next.js) and
dashboard (Evidence) apps don't import this — they talk to Postgres directly
through Supabase client libraries.
"""
