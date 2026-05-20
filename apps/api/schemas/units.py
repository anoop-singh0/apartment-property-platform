"""Units — Create / Update / Read schemas."""

import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class UnitBase(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    bedrooms: int = Field(ge=0, le=10)
    bathrooms: float = Field(ge=0, le=10)
    sqft: int = Field(ge=100, le=10000)
    floor: int = Field(default=1, ge=0, le=50)
    rent: Decimal = Field(default=Decimal("0"), ge=0)
    is_vacant: bool = True
    features: list[str] = Field(default_factory=list)
    water_cost: Decimal = Field(default=Decimal("0"), ge=0)
    maintenance_cost: Decimal = Field(default=Decimal("0"), ge=0)
    listing_description: str | None = None


class UnitCreate(UnitBase):
    property_id: uuid.UUID


class UnitUpdate(BaseModel):
    name: str | None = Field(default=None, max_length=50)
    bedrooms: int | None = None
    bathrooms: float | None = None
    sqft: int | None = None
    floor: int | None = None
    rent: Decimal | None = None
    is_vacant: bool | None = None
    features: list[str] | None = None
    water_cost: Decimal | None = None
    maintenance_cost: Decimal | None = None
    listing_description: str | None = None


class UnitRead(UnitBase):
    id: uuid.UUID
    property_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
