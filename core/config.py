"""Centralized application settings — loaded from environment + .env file.

Use the `settings` singleton everywhere instead of calling `os.environ` directly.
That keeps tests deterministic (they monkeypatch the singleton) and surfaces
config errors at boot time, not at first use.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

# Repo root = parent of `core/`.
REPO_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Application settings loaded from environment variables and `.env`.

    All defaults are safe placeholders so that `Settings()` can be instantiated
    even before secrets are wired up. The synthetic-data script and Alembic
    migrations both require `database_url_direct` to be set to a real value;
    they fail fast with a clear message if not.
    """

    model_config = SettingsConfigDict(
        env_file=REPO_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ──────────────────────────────────────────────────────
    app_env: str = Field(default="development")
    log_level: str = Field(default="INFO")
    api_host: str = Field(default="0.0.0.0")  # noqa: S104 — intentional for dev/container access
    api_port: int = Field(default=8001)  # 8000 is commonly claimed by Docker on macOS
    cors_allowed_origins: str = Field(default="http://localhost:3000")

    # ── Database ─────────────────────────────────────────────────────────
    # `DATABASE_URL` is the pooled connection used by the FastAPI app.
    # `DATABASE_URL_DIRECT` is the direct (non-pooled) connection used by
    # Alembic migrations, dbt, and one-shot scripts. Supabase requires the
    # direct URL for DDL operations.
    database_url: str = Field(default="")
    database_url_direct: str = Field(default="")
    database_url_readonly: str = Field(default="")

    # ── Supabase ─────────────────────────────────────────────────────────
    supabase_url: str = Field(default="")
    supabase_anon_key: SecretStr = Field(default=SecretStr(""))
    supabase_service_role_key: SecretStr = Field(default=SecretStr(""))

    # ── Anthropic (Claude) ───────────────────────────────────────────────
    anthropic_api_key: SecretStr = Field(default=SecretStr(""))
    anthropic_model_primary: str = Field(default="claude-sonnet-4-6")
    anthropic_model_fast: str = Field(default="claude-haiku-4-5")
    anthropic_model_heavy: str = Field(default="claude-opus-4-6")

    # ── Voyage AI (embeddings) ───────────────────────────────────────────
    voyage_api_key: SecretStr = Field(default=SecretStr(""))
    voyage_embedding_model: str = Field(default="voyage-3")
    voyage_embedding_dimensions: int = Field(default=1024)

    # ── Langfuse (LLM observability) ─────────────────────────────────────
    langfuse_public_key: SecretStr = Field(default=SecretStr(""))
    langfuse_secret_key: SecretStr = Field(default=SecretStr(""))
    langfuse_host: str = Field(default="https://cloud.langfuse.com")

    # ── Prefect (orchestration) ──────────────────────────────────────────
    prefect_api_key: SecretStr = Field(default=SecretStr(""))
    prefect_api_url: str = Field(default="")

    # ── MLflow ───────────────────────────────────────────────────────────
    mlflow_tracking_uri: str = Field(default="http://localhost:5000")

    # ── Google Calendar (Phase 4) ────────────────────────────────────────
    google_application_credentials: str = Field(default="")
    google_calendar_id: str = Field(default="")

    @property
    def is_development(self) -> bool:
        return self.app_env == "development"

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    def require_database_url(self) -> str:
        """Return DATABASE_URL or raise with a clear message."""
        if not self.database_url:
            raise RuntimeError(
                "DATABASE_URL is not set. Copy .env.example to .env and fill in "
                "your Supabase connection string."
            )
        return self.database_url

    def require_database_url_direct(self) -> str:
        if not self.database_url_direct:
            raise RuntimeError(
                "DATABASE_URL_DIRECT is not set. Required for Alembic migrations "
                "and the synthetic-data script. See SECURITY_RUNBOOK.md."
            )
        return self.database_url_direct


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the cached singleton Settings instance."""
    return Settings()


# Convenient module-level handle. Importing `settings` directly is fine
# everywhere except in code that needs to override config for tests.
settings = get_settings()
