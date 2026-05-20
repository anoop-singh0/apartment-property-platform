"""Applications — Create / Update / Read schemas."""

import uuid
from datetime import datetime
from decimal import Decimal

from core.models.applications import ApplicationStatus
from pydantic import BaseModel, Field


class ApplicationBase(BaseModel):
    applicant_id: uuid.UUID
    unit_id: uuid.UUID
    requested_rent: Decimal = Field(default=Decimal("0"), ge=0)
    move_in_date: datetime | None = None
    status: ApplicationStatus = ApplicationStatus.SUBMITTED


class ApplicationCreate(ApplicationBase):
    pass


class ApplicationUpdate(BaseModel):
    requested_rent: Decimal | None = None
    move_in_date: datetime | None = None
    status: ApplicationStatus | None = None
    decided_at: datetime | None = None
    decision_reason: str | None = None
    ai_score: int | None = Field(default=None, ge=0, le=100)
    ai_summary: str | None = None


class ApplicationRead(ApplicationBase):
    id: uuid.UUID
    submitted_at: datetime
    decided_at: datetime | None = None
    decision_reason: str | None = None
    ai_score: int | None = None
    ai_summary: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
