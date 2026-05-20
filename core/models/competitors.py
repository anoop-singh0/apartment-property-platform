"""Competitor listings — scraped public rental listings from other properties.

Two-table SCD pattern:

* `CompetitorListing` — one row per unique listing (the entity).
* `CompetitorSnapshot` — one row per (listing, scrape date) with the price
  and availability at that moment. The Prefect flow in Phase 7 inserts a new
  snapshot row each run, never updating prior rows.

This lets the dbt mart compute price drift over time.
"""

import uuid
from datetime import UTC, date, datetime
from decimal import Decimal
from enum import StrEnum

from sqlalchemy import Column, Index, UniqueConstraint
from sqlalchemy.types import JSON
from sqlmodel import Field, Relationship

from core.models.base import TimestampedModel


class SourceProvider(StrEnum):
    """Where we scraped the listing from."""

    APARTMENTS_COM = "apartments_com"
    ZILLOW = "zillow"
    RENT_COM = "rent_com"
    CRAIGSLIST = "craigslist"
    SYNTHETIC = "synthetic"


class CompetitorListing(TimestampedModel, table=True):
    """A specific competitor unit we're tracking over time."""

    __tablename__ = "competitor_listings"
    __table_args__ = (
        UniqueConstraint("source_provider", "external_id", name="uq_competitor_source_external"),
        Index("ix_competitor_city_bedrooms", "city", "bedrooms"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    source_provider: SourceProvider = Field(index=True)
    external_id: str = Field(max_length=200, description="Source-specific listing ID")
    source_url: str | None = Field(default=None, max_length=1000)

    property_name: str = Field(max_length=200, index=True)
    address: str = Field(max_length=300)
    city: str = Field(max_length=80, index=True)
    state: str = Field(max_length=2)
    zip_code: str = Field(max_length=10, index=True)

    bedrooms: int | None = Field(default=None, ge=0, le=10)
    bathrooms: float | None = Field(default=None, ge=0, le=10)
    sqft: int | None = Field(default=None, ge=100, le=10000)

    amenities: list[str] = Field(
        default_factory=list,
        sa_column=Column(JSON, nullable=False, default=list),
    )
    description: str | None = Field(default=None)
    photo_urls: list[str] = Field(
        default_factory=list,
        sa_column=Column(JSON, nullable=False, default=list),
    )

    first_seen_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    last_seen_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    # Relationships
    snapshots: list["CompetitorSnapshot"] = Relationship(back_populates="listing")


class CompetitorSnapshot(TimestampedModel, table=True):
    """Price / availability of a competitor listing at a point in time."""

    __tablename__ = "competitor_snapshots"
    __table_args__ = (
        UniqueConstraint(
            "competitor_listing_id",
            "snapshot_date",
            name="uq_snapshot_listing_date",
        ),
        Index("ix_snapshot_date", "snapshot_date"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    competitor_listing_id: uuid.UUID = Field(
        foreign_key="competitor_listings.id",
        index=True,
    )
    snapshot_date: date

    price_min: Decimal = Field(default=Decimal("0"), max_digits=10, decimal_places=2)
    price_max: Decimal = Field(default=Decimal("0"), max_digits=10, decimal_places=2)
    is_available: bool = Field(default=True)
    raw_payload: dict | None = Field(
        default=None,
        sa_column=Column(JSON, nullable=True),
        description="Original raw HTML-parsed dict for debugging / reprocessing",
    )

    # Relationships
    listing: CompetitorListing = Relationship(back_populates="snapshots")
