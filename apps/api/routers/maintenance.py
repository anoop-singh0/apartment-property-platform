"""Maintenance router — nested resources: /maintenance/staff and /maintenance/tickets."""

import uuid

from apps.api.deps import SessionDep
from apps.api.repositories.base import BaseRepository
from apps.api.schemas.common import Page
from apps.api.schemas.maintenance import (
    MaintenanceStaffCreate,
    MaintenanceStaffRead,
    MaintenanceStaffUpdate,
    MaintenanceTicketCreate,
    MaintenanceTicketRead,
    MaintenanceTicketUpdate,
)
from core.models import MaintenanceStaff, MaintenanceTicket
from core.models.enums import Specialty, Urgency
from core.models.maintenance import TicketStatus
from fastapi import APIRouter, Query, status

router = APIRouter()


# ── Staff ─────────────────────────────────────────────────────────────────


class StaffRepository(BaseRepository[MaintenanceStaff]):
    model = MaintenanceStaff


@router.get("/staff", response_model=Page[MaintenanceStaffRead])
def list_staff(
    session: SessionDep,
    *,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    specialty: Specialty | None = None,
    is_active: bool | None = None,
) -> Page[MaintenanceStaffRead]:
    repo = StaffRepository(session)
    filters = []
    if specialty is not None:
        filters.append(MaintenanceStaff.specialty == specialty)
    if is_active is not None:
        filters.append(MaintenanceStaff.is_active == is_active)
    items = repo.list(
        limit=limit,
        offset=offset,
        order_by=MaintenanceStaff.rating.desc(),
        filters=filters,
    )
    total = repo.count(filters=filters)
    return Page[MaintenanceStaffRead](
        items=[MaintenanceStaffRead.model_validate(o) for o in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/staff/{staff_id}", response_model=MaintenanceStaffRead)
def get_staff(staff_id: uuid.UUID, session: SessionDep) -> MaintenanceStaffRead:
    return MaintenanceStaffRead.model_validate(StaffRepository(session).get_or_404(staff_id))


@router.post("/staff", response_model=MaintenanceStaffRead, status_code=status.HTTP_201_CREATED)
def create_staff(payload: MaintenanceStaffCreate, session: SessionDep) -> MaintenanceStaffRead:
    repo = StaffRepository(session)
    return MaintenanceStaffRead.model_validate(
        repo.create(MaintenanceStaff(**payload.model_dump()))
    )


@router.patch("/staff/{staff_id}", response_model=MaintenanceStaffRead)
def update_staff(
    staff_id: uuid.UUID,
    payload: MaintenanceStaffUpdate,
    session: SessionDep,
) -> MaintenanceStaffRead:
    repo = StaffRepository(session)
    obj = repo.get_or_404(staff_id)
    return MaintenanceStaffRead.model_validate(
        repo.update(obj, payload.model_dump(exclude_unset=True))
    )


# ── Tickets ───────────────────────────────────────────────────────────────


class TicketRepository(BaseRepository[MaintenanceTicket]):
    model = MaintenanceTicket


@router.get("/tickets", response_model=Page[MaintenanceTicketRead])
def list_tickets(
    session: SessionDep,
    *,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    unit_id: uuid.UUID | None = None,
    assigned_staff_id: uuid.UUID | None = None,
    status_: TicketStatus | None = Query(None, alias="status"),
    urgency: Urgency | None = None,
) -> Page[MaintenanceTicketRead]:
    repo = TicketRepository(session)
    filters = []
    if unit_id is not None:
        filters.append(MaintenanceTicket.unit_id == unit_id)
    if assigned_staff_id is not None:
        filters.append(MaintenanceTicket.assigned_staff_id == assigned_staff_id)
    if status_ is not None:
        filters.append(MaintenanceTicket.status == status_)
    if urgency is not None:
        filters.append(MaintenanceTicket.urgency == urgency)
    items = repo.list(
        limit=limit,
        offset=offset,
        order_by=MaintenanceTicket.created_at.desc(),
        filters=filters,
    )
    total = repo.count(filters=filters)
    return Page[MaintenanceTicketRead](
        items=[MaintenanceTicketRead.model_validate(o) for o in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/tickets/{ticket_id}", response_model=MaintenanceTicketRead)
def get_ticket(ticket_id: uuid.UUID, session: SessionDep) -> MaintenanceTicketRead:
    return MaintenanceTicketRead.model_validate(TicketRepository(session).get_or_404(ticket_id))


@router.post("/tickets", response_model=MaintenanceTicketRead, status_code=status.HTTP_201_CREATED)
def create_ticket(payload: MaintenanceTicketCreate, session: SessionDep) -> MaintenanceTicketRead:
    repo = TicketRepository(session)
    return MaintenanceTicketRead.model_validate(
        repo.create(MaintenanceTicket(**payload.model_dump()))
    )


@router.patch("/tickets/{ticket_id}", response_model=MaintenanceTicketRead)
def update_ticket(
    ticket_id: uuid.UUID,
    payload: MaintenanceTicketUpdate,
    session: SessionDep,
) -> MaintenanceTicketRead:
    repo = TicketRepository(session)
    obj = repo.get_or_404(ticket_id)
    return MaintenanceTicketRead.model_validate(
        repo.update(obj, payload.model_dump(exclude_unset=True))
    )
