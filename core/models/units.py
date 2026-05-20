"""Units — individual apartments within a property."""

import uuid
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Column, Index
from sqlalchemy.types import JSON
from sqlmodel import Field, Relationship

from core.models.base import TimestampedModel

if TYPE_CHECKING:
    from core.models.applications import Application
    from core.models.maintenance import MaintenanceTicket
    from core.models.properties import Property
    from core.models.tours import Tour


class Unit(TimestampedModel, table=True):
    """An individual rentable apartment."""

    __tablename__ = "units"
    __table_args__ = (Index("ix_units_vacant_bedrooms", "is_vacant", "bedrooms"),)

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    property_id: uuid.UUID = Field(foreign_key="properties.id", index=True)

    name: str = Field(max_length=50, index=True, description="e.g. 'Unit 101'")
    bedrooms: int = Field(ge=0, le=10)
    bathrooms: float = Field(ge=0.0, le=10.0)
    sqft: int = Field(ge=100, le=10000)
    floor: int = Field(default=1, ge=0, le=50)

    rent: Decimal = Field(default=Decimal("0"), max_digits=10, decimal_places=2)
    is_vacant: bool = Field(default=True, index=True)

    features: list[str] = Field(
        default_factory=list,
        sa_column=Column(JSON, nullable=False, default=list),
        description="Unit-level features: balcony, washer/dryer, view, etc.",
    )
    water_cost: Decimal = Field(default=Decimal("0"), max_digits=8, decimal_places=2)
    maintenance_cost: Decimal = Field(default=Decimal("0"), max_digits=8, decimal_places=2)

    listing_description: str | None = Field(default=None)

    # Relationships
    property: "Property" = Relationship(back_populates="units")
    applications: list["Application"] = Relationship(back_populates="unit")
    maintenance_tickets: list["MaintenanceTicket"] = Relationship(back_populates="unit")
    tours: list["Tour"] = Relationship(back_populates="unit")
