"""Tours — scheduled in-person apartment showings."""

import uuid
from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import Index
from sqlmodel import Field, Relationship

from core.models.base import TimestampedModel

if TYPE_CHECKING:
    from core.models.units import Unit


class TourStatus(StrEnum):
    """Tour lifecycle states."""

    SCHEDULED = "scheduled"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"


class Tour(TimestampedModel, table=True):
    """An appointment for a prospect to visit a unit."""

    __tablename__ = "tours"
    __table_args__ = (Index("ix_tours_unit_scheduled", "unit_id", "scheduled_at"),)

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    unit_id: uuid.UUID = Field(foreign_key="units.id", index=True)

    prospect_name: str = Field(max_length=120)
    prospect_email: str = Field(max_length=160, index=True)
    prospect_phone: str | None = Field(default=None, max_length=30)

    scheduled_at: datetime = Field(index=True)
    duration_minutes: int = Field(default=30, ge=15, le=180)
    status: TourStatus = Field(default=TourStatus.SCHEDULED, index=True)

    notes: str | None = Field(default=None)
    google_calendar_event_id: str | None = Field(
        default=None,
        max_length=200,
        description="External Google Calendar event ID (Phase 4)",
    )

    # Relationships
    unit: "Unit" = Relationship(back_populates="tours")
