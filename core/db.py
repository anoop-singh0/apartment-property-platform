"""SQLAlchemy engine and session factories.

Two engines are exposed:

* `engine` — uses `DATABASE_URL` (pooled). Used by the FastAPI app for
  request-scoped queries.
* `direct_engine` — uses `DATABASE_URL_DIRECT` (non-pooled). Used by Alembic
  migrations, dbt-style bulk operations, and the synthetic-data seeder.

Pooled connections through Supabase's pgBouncer disable certain Postgres
features (e.g. `SET LOCAL`, prepared-statement reuse), so DDL and large
batch inserts go through the direct connection.
"""

from __future__ import annotations

from contextlib import contextmanager
from typing import TYPE_CHECKING, Any

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import Session

from core.config import settings

if TYPE_CHECKING:
    from collections.abc import Generator


def _make_engine(url: str, **kwargs: Any) -> Engine:
    return create_engine(
        url,
        echo=False,
        pool_pre_ping=True,
        future=True,
        **kwargs,
    )


def get_engine() -> Engine:
    """Lazy-construct the pooled engine on first use."""
    global _engine
    if _engine is None:
        _engine = _make_engine(settings.require_database_url())
    return _engine


def get_direct_engine() -> Engine:
    """Lazy-construct the direct (non-pooled) engine on first use."""
    global _direct_engine
    if _direct_engine is None:
        _direct_engine = _make_engine(
            settings.require_database_url_direct(),
            # psycopg3 needs to know we're using the direct URL for DDL.
            connect_args={"prepare_threshold": None},
        )
    return _direct_engine


_engine: Engine | None = None
_direct_engine: Engine | None = None


def get_session() -> Generator[Session, None, None]:
    """FastAPI dependency that yields a request-scoped Session."""
    with Session(get_engine()) as session:
        yield session


@contextmanager
def session_scope(direct: bool = False) -> Generator[Session, None, None]:
    """Context manager for one-off scripts / pipelines.

    Use `direct=True` for Alembic migrations, schema introspection, and
    bulk-insert seed scripts.
    """
    engine = get_direct_engine() if direct else get_engine()
    with Session(engine) as session:
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise


SessionFactory = sessionmaker(bind=None, class_=Session, expire_on_commit=False)
