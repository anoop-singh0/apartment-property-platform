"""Alembic env — connects to the direct (non-pooled) Supabase URL.

Reads `DATABASE_URL_DIRECT` from the env / .env file via `core.config`.
Imports all SQLModel models so `--autogenerate` can diff them against the live
database.
"""

from __future__ import annotations

import sys
from logging.config import fileConfig
from pathlib import Path

import sqlmodel
from pgvector.sqlalchemy import Vector
from sqlalchemy import engine_from_config, pool
from sqlmodel import SQLModel

from alembic import context

# Make the repo root importable so we can `import core.models`.
REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from core.config import settings  # noqa: E402
from core.models import *  # noqa: E402, F403  — register all tables

# Alembic Config object — gives access to alembic.ini values.
config = context.config

# Inject the live DB URL programmatically (not in alembic.ini, so it stays
# out of git).
config.set_main_option("sqlalchemy.url", settings.require_database_url_direct())

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Tell Alembic about our model metadata.
target_metadata = SQLModel.metadata


def render_item(type_, obj, autogen_context):
    """Customize how Alembic renders certain column types in migration files.

    Without this, autogenerate emits bare references like
    `sqlmodel.sql.sqltypes.AutoString` or `pgvector.sqlalchemy.vector.VECTOR`
    without adding the required imports. Two clean fixes:

    1. AutoString → render as plain `sa.String(length=N)`. AutoString is just
       a SQLModel wrapper around String, so this is lossless.
    2. Vector → emit a clean `Vector(N)` and add the import.
    """
    if type_ == "type":
        # SQLModel's AutoString → plain SQLAlchemy String
        if isinstance(obj, sqlmodel.sql.sqltypes.AutoString):
            if obj.length is not None:
                return f"sa.String(length={obj.length})"
            return "sa.String()"
        # pgvector Vector → keep the type, ensure the import is added
        if isinstance(obj, Vector):
            autogen_context.imports.add("from pgvector.sqlalchemy import Vector")
            return f"Vector({obj.dim})"
    return False  # fall through to alembic default rendering


def run_migrations_offline() -> None:
    """Emit migration SQL to stdout without connecting to the DB."""
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        compare_server_default=True,
        render_item=render_item,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations against the live database."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True,
            include_schemas=False,
            render_item=render_item,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
