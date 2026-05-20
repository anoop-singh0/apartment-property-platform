"""Shared pytest fixtures.

Tests use an in-memory SQLite database with all tables except the pgvector-
backed `listing_embeddings`. That table requires a real Postgres instance
with the vector extension; we'll add a Postgres test container in Phase 5.

The FastAPI app's DB dependency is overridden to yield a session against the
test engine instead of the production engine.
"""

from collections.abc import Generator

import pytest

# Import all models so SQLModel.metadata knows about every table BEFORE we call create_all.
from core.models import *  # noqa: F403
from fastapi.testclient import TestClient
from sqlalchemy import StaticPool, create_engine
from sqlmodel import Session, SQLModel


@pytest.fixture(name="engine")
def engine_fixture():
    """Per-test in-memory SQLite engine.

    StaticPool keeps the same in-memory DB across the test's connections so
    schema we create in `create_all` is visible to the FastAPI session.
    """
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    # Create every table EXCEPT listing_embeddings — SQLite can't do pgvector.
    tables = [t for name, t in SQLModel.metadata.tables.items() if name != "listing_embeddings"]
    SQLModel.metadata.create_all(engine, tables=tables)
    yield engine
    SQLModel.metadata.drop_all(engine, tables=tables)


@pytest.fixture(name="session")
def session_fixture(engine) -> Generator[Session, None, None]:
    """A SQLModel session bound to the test engine."""
    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(session: Session) -> Generator[TestClient, None, None]:
    """FastAPI TestClient with the DB dependency overridden to use the test session."""
    from apps.api.deps import get_session_dep
    from apps.api.main import app

    def _override_get_session():
        yield session

    app.dependency_overrides[get_session_dep] = _override_get_session
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
