"""Maintenance staff and tickets."""

import uuid
from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import Index
from sqlmodel import Field, Relationship

from core.models.base import TimestampedModel
from core.models.enums import Specialty, Urgency

if TYPE_CHECKING:
    from core.models.units import Unit


class TicketStatus(StrEnum):
    """Maintenance-ticket lifecycle states."""

    OPEN = "open"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    AWAITING_PARTS = "awaiting_parts"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class MaintenanceStaff(TimestampedModel, table=True):
    """A maintenance contractor available for assignment."""

    __tablename__ = "maintenance_staff"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str = Field(max_length=120, index=True)
    email: str = Field(max_length=160, unique=True, index=True)
    phone: str = Field(max_length=30)
    specialty: Specialty = Field(index=True)

    rating: Decimal = Field(default=Decimal("4.0"), max_digits=3, decimal_places=2)
    num_reviews: int = Field(default=0, ge=0)
    hourly_rate: Decimal = Field(default=Decimal("75"), max_digits=8, decimal_places=2)
    is_active: bool = Field(default=True, index=True)

    # Relationships
    tickets: list["MaintenanceTicket"] = Relationship(back_populates="assigned_staff")


class MaintenanceTicket(TimestampedModel, table=True):
    """A maintenance request for a specific unit."""

    __tablename__ = "maintenance_tickets"
    __table_args__ = (Index("ix_tickets_status_urgency", "status", "urgency"),)

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    unit_id: uuid.UUID = Field(foreign_key="units.id", index=True)
    assigned_staff_id: uuid.UUID | None = Field(
        default=None,
        foreign_key="maintenance_staff.id",
        index=True,
    )

    reported_by: str = Field(max_length=120, description="Tenant name or 'system'")
    issue_summary: str = Field(max_length=200)
    issue_description: str = Field(default="")
    urgency: Urgency = Field(default=Urgency.MEDIUM, index=True)
    status: TicketStatus = Field(default=TicketStatus.OPEN, index=True)

    access_info: str | None = Field(default=None, description="How to enter the unit")
    scheduled_at: datetime | None = Field(default=None)
    completed_at: datetime | None = Field(default=None)
    resolution_notes: str | None = Field(default=None)
    cost: Decimal | None = Field(default=None, max_digits=10, decimal_places=2)

    # Relationships
    unit: "Unit" = Relationship(back_populates="maintenance_tickets")
    assigned_staff: MaintenanceStaff | None = Relationship(back_populates="tickets")
