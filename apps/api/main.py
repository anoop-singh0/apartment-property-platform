"""FastAPI application factory.

Run with:
    uv run uvicorn apps.api.main:app --reload --host 0.0.0.0 --port 8000

Or via Make:
    make api
"""

from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

from apps.api.exceptions import register_exception_handlers
from apps.api.middleware import LoggingMiddleware
from apps.api.routers import (
    applicants,
    applications,
    competitors,
    health,
    kpis,
    maintenance,
    properties,
    tours,
    units,
)
from core.config import settings
from core.logging import configure_logging, get_logger
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

if TYPE_CHECKING:
    from collections.abc import AsyncIterator


@asynccontextmanager
async def lifespan(_app: FastAPI) -> "AsyncIterator[None]":
    """Startup/shutdown hooks."""
    configure_logging()
    log = get_logger("api.lifespan")
    log.info("api_starting", env=settings.app_env)
    yield
    log.info("api_stopping")


def create_app() -> FastAPI:
    """FastAPI app factory."""
    app = FastAPI(
        title="Apartment Property Platform API",
        description=(
            "Backend for the AI-augmented property management platform. "
            "Powers the Next.js dashboard, the tenant chat agent, and the "
            "Evidence BI exports."
        ),
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    # ── Middleware ───────────────────────────────────────────────────────
    app.add_middleware(LoggingMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            origin.strip() for origin in settings.cors_allowed_origins.split(",") if origin.strip()
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Exception handlers ───────────────────────────────────────────────
    register_exception_handlers(app)

    # ── Routers ──────────────────────────────────────────────────────────
    app.include_router(health.router, tags=["health"])
    app.include_router(properties.router, prefix="/properties", tags=["properties"])
    app.include_router(units.router, prefix="/units", tags=["units"])
    app.include_router(applicants.router, prefix="/applicants", tags=["applicants"])
    app.include_router(applications.router, prefix="/applications", tags=["applications"])
    app.include_router(maintenance.router, prefix="/maintenance", tags=["maintenance"])
    app.include_router(tours.router, prefix="/tours", tags=["tours"])
    app.include_router(kpis.router, prefix="/kpis", tags=["kpis"])
    app.include_router(competitors.router, prefix="/competitors", tags=["competitors"])

    return app


app = create_app()
