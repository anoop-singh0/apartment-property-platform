"""Applications — an applicant's request to rent a specific unit.

This is the funnel table: one row per (applicant, unit) attempt. The AI
ranker writes its score and reasoning here in Phase 4.
"""

import uuid
from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import Index, UniqueConstraint
from sqlmodel import Field, Relationship

from core.models.base import TimestampedModel

if TYPE_CHECKING:
    from core.models.applicants import Applicant
    from core.models.units import Unit


class ApplicationStatus(StrEnum):
    """Lifecycle states for a rental application."""

    DRAFT = "draft"
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"


class Application(TimestampedModel, table=True):
    """A specific applicant's bid on a specific unit."""

    __tablename__ = "applications"
    __table_args__ = (
        UniqueConstraint("applicant_id", "unit_id", name="uq_application_applicant_unit"),
        Index("ix_applications_status_submitted", "status", "submitted_at"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    applicant_id: uuid.UUID = Field(foreign_key="applicants.id", index=True)
    unit_id: uuid.UUID = Field(foreign_key="units.id", index=True)

    requested_rent: Decimal = Field(default=Decimal("0"), max_digits=10, decimal_places=2)
    move_in_date: datetime | None = Field(default=None)

    status: ApplicationStatus = Field(default=ApplicationStatus.SUBMITTED, index=True)
    submitted_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        index=True,
    )
    decided_at: datetime | None = Field(default=None)
    decision_reason: str | None = Field(default=None)

    # AI-generated fields (populated by the applicant-ranker tool in Phase 4)
    ai_score: int | None = Field(default=None, ge=0, le=100)
    ai_summary: str | None = Field(default=None)

    # Relationships
    applicant: "Applicant" = Relationship(back_populates="applications")
    unit: "Unit" = Relationship(back_populates="applications")
