# Rady Property Platform

> AI-augmented analytics platform for residential property management.
> Built on Claude, FastAPI, Postgres + pgvector, dbt, Prefect, MLflow,
> Evidence, and Next.js.

**Status: under active reconstruction.** A polished README, architecture
diagram, and live demo links land in Phase 14. See `docs/ROADMAP.md` for the
phase-by-phase plan.

## Quick start (local dev)

```bash
# 1. Install Python deps via uv (https://docs.astral.sh/uv/)
make setup

# 2. Copy environment template and fill in real keys
cp .env.example .env
# edit .env — see SECURITY_RUNBOOK.md for which keys you need

# 3. Run the FastAPI backend (Phase 3+)
make api

# 4. Run the Next.js frontend (Phase 11+)
make web
```

## Repository layout

| Path | What lives here |
| --- | --- |
| `apps/api/` | FastAPI backend — REST API, agent loop, tool implementations |
| `apps/web/` | Next.js 15 frontend (App Router + Tailwind + shadcn/ui) |
| `apps/evidence/` | Evidence BI dashboards on top of the warehouse |
| `apps/shiny-legacy/` | Original course-project Shiny app — deleted in Phase 11 |
| `dbt_project/` | dbt models (`staging` + `marts`), tests, docs |
| `pipelines/` | Prefect flows: competitor scraper, embedding pipeline |
| `notebooks/` | EDA + ML model development (Jupyter) |
| `scripts/` | One-off operational scripts (seeders, history scrub, etc.) |
| `infra/` | docker-compose, deploy configs |
| `tests/` | pytest suite |
| `docs/` | Architecture notes, screenshots |

## Tech stack

- **LLM:** Claude (Sonnet 4.6 default, Haiku 4.5 for cheap tasks) via the
  native Anthropic SDK with tool use.
- **Embeddings:** Voyage AI (`voyage-3`).
- **LLM observability:** Langfuse Cloud.
- **Backend:** FastAPI + SQLModel + Alembic.
- **Database:** Supabase Postgres + `pgvector` extension.
- **Warehouse:** dbt-postgres (with dbt-duckdb for local analytics).
- **ELT:** Prefect Cloud.
- **ML tracking:** MLflow (self-hosted via docker-compose).
- **Data quality:** Great Expectations + dbt tests.
- **BI:** Evidence.
- **Frontend:** Next.js 15 + Tailwind + shadcn/ui + Recharts.
- **Deployment:** Railway (API) + Vercel (web) + Netlify (Evidence).
- **CI:** GitHub Actions.

## Common commands

Run `make help` for the full list. Most-used:

```bash
make setup        # install deps + pre-commit hooks
make api          # FastAPI dev server (port 8000)
make web          # Next.js dev server (port 3000)
make test         # run pytest
make lint         # ruff lint
make format       # ruff format + autofix
make db-migrate   # alembic upgrade head
make db-seed      # generate synthetic data
make dbt-build    # run all dbt models + tests
```

## License

MIT
