"""Properties — apartment complexes managed by the platform.

Each Property owns many Units. Multi-property modeling lets us compare
revenue, occupancy, and competitor pricing across locations.
"""

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Column
from sqlalchemy.types import JSON
from sqlmodel import Field, Relationship

from core.models.base import TimestampedModel

if TYPE_CHECKING:
    from core.models.units import Unit


class Property(TimestampedModel, table=True):
    """An apartment complex managed by the platform."""

    __tablename__ = "properties"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    name: str = Field(max_length=120, unique=True, index=True)
    address: str = Field(max_length=200)
    city: str = Field(max_length=80, index=True)
    state: str = Field(max_length=2)
    zip_code: str = Field(max_length=10, index=True)
    year_built: int | None = Field(default=None, ge=1800, le=2100)
    contact_email: str = Field(max_length=120)
    contact_phone: str = Field(max_length=30)
    amenities: list[str] = Field(
        default_factory=list,
        sa_column=Column(JSON, nullable=False, default=list),
        description="Building-level amenities (pool, gym, parking, etc.)",
    )

    # Relationships
    units: list["Unit"] = Relationship(back_populates="property")
