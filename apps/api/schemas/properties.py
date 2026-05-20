"""Properties — Create / Update / Read schemas."""

import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class PropertyBase(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    address: str = Field(min_length=1, max_length=200)
    city: str = Field(min_length=1, max_length=80)
    state: str = Field(min_length=2, max_length=2)
    zip_code: str = Field(min_length=5, max_length=10)
    year_built: int | None = Field(default=None, ge=1800, le=2100)
    contact_email: EmailStr
    contact_phone: str = Field(min_length=1, max_length=30)
    amenities: list[str] = Field(default_factory=list)


class PropertyCreate(PropertyBase):
    pass


class PropertyUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    address: str | None = Field(default=None, min_length=1, max_length=200)
    city: str | None = Field(default=None, min_length=1, max_length=80)
    state: str | None = Field(default=None, min_length=2, max_length=2)
    zip_code: str | None = Field(default=None, min_length=5, max_length=10)
    year_built: int | None = None
    contact_email: EmailStr | None = None
    contact_phone: str | None = None
    amenities: list[str] | None = None


class PropertyRead(PropertyBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
