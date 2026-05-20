"""Applicants — Create / Update / Read schemas."""

import uuid
from datetime import datetime
from decimal import Decimal

from core.models.enums import EmploymentStatus
from pydantic import BaseModel, EmailStr, Field


class ApplicantBase(BaseModel):
    full_name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    phone: str = Field(min_length=1, max_length=30)
    monthly_income: Decimal = Field(default=Decimal("0"), ge=0)
    credit_score: int = Field(default=600, ge=300, le=850)
    employment_status: EmploymentStatus = EmploymentStatus.FULL_TIME
    employer: str | None = Field(default=None, max_length=120)
    rental_history: str | None = None
    additional_notes: str | None = None


class ApplicantCreate(ApplicantBase):
    pass


class ApplicantUpdate(BaseModel):
    full_name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    monthly_income: Decimal | None = None
    credit_score: int | None = None
    employment_status: EmploymentStatus | None = None
    employer: str | None = None
    rental_history: str | None = None
    additional_notes: str | None = None


class ApplicantRead(ApplicantBase):
    id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
