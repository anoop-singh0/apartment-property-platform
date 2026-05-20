# ─────────────────────────────────────────────────────────────────────────────
# Rady Property Platform — common commands
# Run `make help` to list everything.
# ─────────────────────────────────────────────────────────────────────────────
.DEFAULT_GOAL := help
.PHONY: help install setup lint format test api web evidence dbt-build dbt-docs \
        prefect-flow embeddings db-migrate db-seed db-reset clean

help:  ## List all targets
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

# ── Setup ────────────────────────────────────────────────────────────────
install:  ## Install all Python deps via uv
	uv sync --all-groups

setup: install  ## First-time setup: install + pre-commit hooks
	uv run pre-commit install
	@echo "✓ Setup complete. Next: copy .env.example to .env and fill in keys."

# ── Quality ──────────────────────────────────────────────────────────────
lint:  ## Run ruff lint
	uv run ruff check .

format:  ## Format with ruff
	uv run ruff format .
	uv run ruff check --fix .

test:  ## Run pytest
	uv run pytest

# ── App processes ────────────────────────────────────────────────────────
api:  ## Run the FastAPI backend with hot-reload (port 8001 — Docker uses 8000)
	uv run uvicorn apps.api.main:app --reload --host 0.0.0.0 --port 8001

web:  ## Run the Next.js dev server
	cd apps/web && npm run dev

evidence:  ## Run the Evidence BI dev server
	cd apps/evidence && npm run dev

# ── Data + ML ────────────────────────────────────────────────────────────
db-migrate:  ## Apply Alembic migrations
	cd apps/api && uv run alembic upgrade head

db-revision:  ## Create a new auto-generated migration. Usage: make db-revision MSG="add foo"
	cd apps/api && uv run alembic revision --autogenerate -m "$(MSG)"

db-seed:  ## Generate + load synthetic data (requires migrations applied)
	uv run python scripts/generate_synthetic_data.py

db-reseed:  ## Wipe + reload synthetic data (KEEPS schema, drops data only)
	uv run python scripts/generate_synthetic_data.py --reset

db-reset:  ## Drop + recreate schema, then seed (DESTRUCTIVE — drops tables)
	cd apps/api && uv run alembic downgrade base
	cd apps/api && uv run alembic upgrade head
	$(MAKE) db-seed

embeddings:  ## (Re)build the listing embeddings index
	uv run python -m pipelines.embed_listings

prefect-flow:  ## Trigger the competitor-scrape Prefect flow locally
	uv run python -m pipelines.scrape_competitors

dbt-build:  ## Run all dbt models and tests
	cd dbt_project && uv run dbt build

dbt-docs:  ## Generate + serve dbt docs locally
	cd dbt_project && uv run dbt docs generate && uv run dbt docs serve

# ── Cleanup ──────────────────────────────────────────────────────────────
clean:  ## Remove Python cache + build artifacts
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf dist build *.egg-info
