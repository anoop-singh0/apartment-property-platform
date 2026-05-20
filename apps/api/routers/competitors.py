"""Competitor listings router — read-only.

The Prefect flow in Phase 7 is the only writer for these tables; the API
exposes them for analytics use.
"""

import uuid

from apps.api.deps import SessionDep
from apps.api.repositories.base import BaseRepository
from apps.api.schemas.common import Page
from apps.api.schemas.competitors import (
    CompetitorListingRead,
    CompetitorListingWithLatestPrice,
    CompetitorSnapshotRead,
)
from core.models import CompetitorListing, CompetitorSnapshot
from fastapi import APIRouter, Query
from sqlalchemy import desc, select

router = APIRouter()


class CompetitorRepository(BaseRepository[CompetitorListing]):
    model = CompetitorListing


@router.get("/", response_model=Page[CompetitorListingRead])
def list_competitors(
    session: SessionDep,
    *,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    city: str | None = None,
    bedrooms: int | None = Query(None, ge=0, le=10),
) -> Page[CompetitorListingRead]:
    repo = CompetitorRepository(session)
    filters = []
    if city is not None:
        filters.append(CompetitorListing.city == city)
    if bedrooms is not None:
        filters.append(CompetitorListing.bedrooms == bedrooms)
    items = repo.list(
        limit=limit,
        offset=offset,
        order_by=CompetitorListing.last_seen_at.desc(),
        filters=filters,
    )
    total = repo.count(filters=filters)
    return Page[CompetitorListingRead](
        items=[CompetitorListingRead.model_validate(o) for o in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{listing_id}", response_model=CompetitorListingWithLatestPrice)
def get_competitor(listing_id: uuid.UUID, session: SessionDep) -> CompetitorListingWithLatestPrice:
    """Single competitor listing with the latest snapshot's pricing rolled up."""
    repo = CompetitorRepository(session)
    listing = repo.get_or_404(listing_id)
    latest_snap = session.exec(
        select(CompetitorSnapshot)
        .where(CompetitorSnapshot.competitor_listing_id == listing_id)
        .order_by(desc(CompetitorSnapshot.snapshot_date))
        .limit(1)
    ).first()
    payload = CompetitorListingRead.model_validate(listing).model_dump()
    if latest_snap is not None:
        payload["latest_price_min"] = latest_snap.price_min
        payload["latest_price_max"] = latest_snap.price_max
        payload["latest_snapshot_date"] = latest_snap.snapshot_date
    return CompetitorListingWithLatestPrice(**payload)


@router.get("/{listing_id}/snapshots", response_model=list[CompetitorSnapshotRead])
def list_snapshots(
    listing_id: uuid.UUID,
    session: SessionDep,
    limit: int = Query(60, ge=1, le=365),
) -> list[CompetitorSnapshotRead]:
    """Return historical price snapshots for a single competitor listing."""
    rows = session.exec(
        select(CompetitorSnapshot)
        .where(CompetitorSnapshot.competitor_listing_id == listing_id)
        .order_by(desc(CompetitorSnapshot.snapshot_date))
        .limit(limit)
    ).all()
    return [CompetitorSnapshotRead.model_validate(r) for r in rows]
