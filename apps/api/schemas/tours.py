"""Tours — Create / Update / Read schemas."""

import uuid
from datetime import datetime

from core.models.tours import TourStatus
from pydantic import BaseModel, EmailStr, Field


class TourBase(BaseModel):
    unit_id: uuid.UUID
    prospect_name: str = Field(min_length=1, max_length=120)
    prospect_email: EmailStr
    prospect_phone: str | None = Field(default=None, max_length=30)
    scheduled_at: datetime
    duration_minutes: int = Field(default=30, ge=15, le=180)
    status: TourStatus = TourStatus.SCHEDULED
    notes: str | None = None


class TourCreate(TourBase):
    pass


class TourUpdate(BaseModel):
    scheduled_at: datetime | None = None
    duration_minutes: int | None = None
    status: TourStatus | None = None
    notes: str | None = None
    google_calendar_event_id: str | None = None


class TourRead(TourBase):
    id: uuid.UUID
    google_calendar_event_id: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
