"""KPIs router — read-only analytics.

These are pre-aggregated rows from `monthly_kpis` (seeded for now, dbt-computed
from Phase 6 onward). The `/summary` endpoint computes a real-time portfolio
roll-up by querying the source-of-truth tables directly.
"""

import uuid
from datetime import date

from apps.api.deps import SessionDep
from apps.api.repositories.base import BaseRepository
from apps.api.schemas.common import Page
from apps.api.schemas.kpis import MonthlyKPIRead, PortfolioSummary
from core.models import Application, MaintenanceTicket, MonthlyKPI, Unit
from core.models.applications import ApplicationStatus
from core.models.maintenance import TicketStatus
from fastapi import APIRouter, Query
from sqlalchemy import func
from sqlmodel import select

router = APIRouter()


class KPIRepository(BaseRepository[MonthlyKPI]):
    model = MonthlyKPI


@router.get("/", response_model=Page[MonthlyKPIRead])
def list_kpis(
    session: SessionDep,
    *,
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    property_id: uuid.UUID | None = None,
    start_month: date | None = None,
    end_month: date | None = None,
) -> Page[MonthlyKPIRead]:
    """List monthly KPI rows, filterable by property and date range."""
    repo = KPIRepository(session)
    filters = []
    if property_id is not None:
        filters.append(MonthlyKPI.property_id == property_id)
    if start_month is not None:
        filters.append(MonthlyKPI.month >= start_month)
    if end_month is not None:
        filters.append(MonthlyKPI.month <= end_month)
    items = repo.list(
        limit=limit,
        offset=offset,
        order_by=MonthlyKPI.month.desc(),
        filters=filters,
    )
    total = repo.count(filters=filters)
    return Page[MonthlyKPIRead](
        items=[MonthlyKPIRead.model_validate(o) for o in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/summary", response_model=PortfolioSummary)
def portfolio_summary(session: SessionDep) -> PortfolioSummary:
    """Real-time portfolio roll-up across all properties.

    Computed from the transactional tables, so it always reflects the current
    state (unlike the monthly KPI seed rows).
    """
    total_units = session.exec(select(func.count(Unit.id))).one()
    occupied = session.exec(select(func.count(Unit.id)).where(Unit.is_vacant.is_(False))).one()
    monthly_revenue = session.exec(
        select(func.coalesce(func.sum(Unit.rent), 0)).where(Unit.is_vacant.is_(False))
    ).one()
    properties = session.exec(select(func.count(func.distinct(Unit.property_id)))).one()
    open_tickets = session.exec(
        select(func.count(MaintenanceTicket.id)).where(
            MaintenanceTicket.status.in_(
                [
                    TicketStatus.OPEN,
                    TicketStatus.ASSIGNED,
                    TicketStatus.IN_PROGRESS,
                    TicketStatus.AWAITING_PARTS,
                ]
            )
        )
    ).one()
    pending_apps = session.exec(
        select(func.count(Application.id)).where(
            Application.status.in_([ApplicationStatus.SUBMITTED, ApplicationStatus.UNDER_REVIEW])
        )
    ).one()
    occupancy_rate = float(occupied) / max(total_units, 1)
    return PortfolioSummary(
        properties=properties,
        total_units=total_units,
        occupied_units=occupied,
        occupancy_rate=round(occupancy_rate, 4),
        monthly_revenue=monthly_revenue,
        open_tickets=open_tickets,
        pending_applications=pending_apps,
    )
