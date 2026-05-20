"""Monthly KPIs — read-only schemas (computed by dbt/seed, not the API)."""

import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel


class MonthlyKPIRead(BaseModel):
    id: uuid.UUID
    property_id: uuid.UUID
    month: date
    total_units: int
    occupied_units: int
    occupancy_rate: Decimal
    total_revenue: Decimal
    total_costs: Decimal
    net_income: Decimal
    new_applications: int
    approved_applications: int
    rejected_applications: int
    tickets_opened: int
    tickets_closed: int
    avg_resolution_days: Decimal | None = None
    tours_completed: int
    tour_to_application_rate: Decimal | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PortfolioSummary(BaseModel):
    """Cross-property roll-up — computed on the fly by the /kpis/summary route."""

    properties: int
    total_units: int
    occupied_units: int
    occupancy_rate: float
    monthly_revenue: Decimal
    open_tickets: int
    pending_applications: int
