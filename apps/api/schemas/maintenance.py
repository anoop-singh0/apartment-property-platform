"""Maintenance staff + tickets — Create / Update / Read schemas."""

import uuid
from datetime import datetime
from decimal import Decimal

from core.models.enums import Specialty, Urgency
from core.models.maintenance import TicketStatus
from pydantic import BaseModel, EmailStr, Field

# ── Staff ─────────────────────────────────────────────────────────────────


class MaintenanceStaffBase(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    phone: str = Field(min_length=1, max_length=30)
    specialty: Specialty
    rating: Decimal = Field(default=Decimal("4.0"), ge=0, le=5)
    num_reviews: int = Field(default=0, ge=0)
    hourly_rate: Decimal = Field(default=Decimal("75"), ge=0)
    is_active: bool = True


class MaintenanceStaffCreate(MaintenanceStaffBase):
    pass


class MaintenanceStaffUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    specialty: Specialty | None = None
    rating: Decimal | None = None
    num_reviews: int | None = None
    hourly_rate: Decimal | None = None
    is_active: bool | None = None


class MaintenanceStaffRead(MaintenanceStaffBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ── Tickets ───────────────────────────────────────────────────────────────


class MaintenanceTicketBase(BaseModel):
    unit_id: uuid.UUID
    reported_by: str = Field(min_length=1, max_length=120)
    issue_summary: str = Field(min_length=1, max_length=200)
    issue_description: str = ""
    urgency: Urgency = Urgency.MEDIUM
    status: TicketStatus = TicketStatus.OPEN
    access_info: str | None = None
    scheduled_at: datetime | None = None


class MaintenanceTicketCreate(MaintenanceTicketBase):
    assigned_staff_id: uuid.UUID | None = None


class MaintenanceTicketUpdate(BaseModel):
    issue_summary: str | None = None
    issue_description: str | None = None
    urgency: Urgency | None = None
    status: TicketStatus | None = None
    assigned_staff_id: uuid.UUID | None = None
    access_info: str | None = None
    scheduled_at: datetime | None = None
    completed_at: datetime | None = None
    resolution_notes: str | None = None
    cost: Decimal | None = None


class MaintenanceTicketRead(MaintenanceTicketBase):
    id: uuid.UUID
    assigned_staff_id: uuid.UUID | None = None
    completed_at: datetime | None = None
    resolution_notes: str | None = None
    cost: Decimal | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
