"""Competitor listings + snapshots — read-only schemas."""

import uuid
from datetime import date, datetime
from decimal import Decimal

from core.models.competitors import SourceProvider
from pydantic import BaseModel


class CompetitorSnapshotRead(BaseModel):
    id: uuid.UUID
    competitor_listing_id: uuid.UUID
    snapshot_date: date
    price_min: Decimal
    price_max: Decimal
    is_available: bool

    model_config = {"from_attributes": True}


class CompetitorListingRead(BaseModel):
    id: uuid.UUID
    source_provider: SourceProvider
    external_id: str
    source_url: str | None = None
    property_name: str
    address: str
    city: str
    state: str
    zip_code: str
    bedrooms: int | None = None
    bathrooms: float | None = None
    sqft: int | None = None
    amenities: list[str]
    description: str | None = None
    first_seen_at: datetime
    last_seen_at: datetime

    model_config = {"from_attributes": True}


class CompetitorListingWithLatestPrice(CompetitorListingRead):
    latest_price_min: Decimal | None = None
    latest_price_max: Decimal | None = None
    latest_snapshot_date: date | None = None
