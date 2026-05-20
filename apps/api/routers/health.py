"""Healthcheck endpoints."""

from apps.api.deps import SessionDep
from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy import text

router = APIRouter()


class HealthResponse(BaseModel):
    status: str
    database: str


@router.get("/health", response_model=HealthResponse)
def health(session: SessionDep) -> HealthResponse:
    """Liveness + DB connectivity check. Used by Railway / k8s probes."""
    try:
        session.exec(text("select 1"))  # type: ignore[call-overload]
        db = "ok"
    except Exception as exc:
        db = f"error: {exc.__class__.__name__}"
    return HealthResponse(status="ok", database=db)


@router.get("/")
def root() -> dict:
    """Root pointer to the docs."""
    return {
        "name": "Apartment Property Platform API",
        "docs": "/docs",
        "openapi": "/openapi.json",
    }
