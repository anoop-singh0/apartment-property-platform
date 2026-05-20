"""Monthly KPIs — pre-aggregated metrics per property per month.

These rows are *seed data* for the synthetic case. In real production, dbt
fact tables (Phase 6) compute these from the transactional source-of-truth
tables (units, applications, maintenance_tickets, etc.). We keep this table
around so Evidence dashboards can render historical trends without needing
the full warehouse online.
"""

import uuid
from datetime import date
from decimal import Decimal

from sqlalchemy import Index, UniqueConstraint
from sqlmodel import Field

from core.models.base import TimestampedModel


class MonthlyKPI(TimestampedModel, table=True):
    """One row per (property, month) summarizing operational KPIs."""

    __tablename__ = "monthly_kpis"
    __table_args__ = (
        UniqueConstraint("property_id", "month", name="uq_monthly_kpis_property_month"),
        Index("ix_monthly_kpis_month", "month"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    property_id: uuid.UUID = Field(foreign_key="properties.id", index=True)
    month: date = Field(description="First day of the month")

    total_units: int = Field(ge=0)
    occupied_units: int = Field(ge=0)
    occupancy_rate: Decimal = Field(max_digits=5, decimal_places=4)

    total_revenue: Decimal = Field(default=Decimal("0"), max_digits=12, decimal_places=2)
    total_costs: Decimal = Field(default=Decimal("0"), max_digits=12, decimal_places=2)
    net_income: Decimal = Field(default=Decimal("0"), max_digits=12, decimal_places=2)

    new_applications: int = Field(default=0, ge=0)
    approved_applications: int = Field(default=0, ge=0)
    rejected_applications: int = Field(default=0, ge=0)

    tickets_opened: int = Field(default=0, ge=0)
    tickets_closed: int = Field(default=0, ge=0)
    avg_resolution_days: Decimal | None = Field(
        default=None,
        max_digits=6,
        decimal_places=2,
    )

    tours_completed: int = Field(default=0, ge=0)
    tour_to_application_rate: Decimal | None = Field(
        default=None,
        max_digits=5,
        decimal_places=4,
    )
