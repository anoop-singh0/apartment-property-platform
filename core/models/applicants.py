"""Applicants — prospective tenants who've submitted contact info."""

import uuid
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship

from core.models.base import TimestampedModel
from core.models.enums import EmploymentStatus

if TYPE_CHECKING:
    from core.models.applications import Application


class Applicant(TimestampedModel, table=True):
    """A person who has applied (or is in the funnel) for a unit."""

    __tablename__ = "applicants"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    full_name: str = Field(max_length=120, index=True)
    email: str = Field(max_length=160, unique=True, index=True)
    phone: str = Field(max_length=30)

    monthly_income: Decimal = Field(default=Decimal("0"), max_digits=12, decimal_places=2)
    credit_score: int = Field(default=600, ge=300, le=850, index=True)
    employment_status: EmploymentStatus = Field(default=EmploymentStatus.FULL_TIME)
    employer: str | None = Field(default=None, max_length=120)

    rental_history: str | None = Field(default=None, description="Free-text history blurb")
    additional_notes: str | None = Field(default=None)

    # Relationships
    applications: list["Application"] = Relationship(back_populates="applicant")
