"""Tours router."""

import uuid
from datetime import datetime

from apps.api.deps import SessionDep
from apps.api.repositories.base import BaseRepository
from apps.api.schemas.common import Page
from apps.api.schemas.tours import TourCreate, TourRead, TourUpdate
from core.models import Tour
from core.models.tours import TourStatus
from fastapi import APIRouter, Query, status

router = APIRouter()


class TourRepository(BaseRepository[Tour]):
    model = Tour


@router.get("/", response_model=Page[TourRead])
def list_tours(
    session: SessionDep,
    *,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    unit_id: uuid.UUID | None = None,
    status_: TourStatus | None = Query(None, alias="status"),
    after: datetime | None = Query(None, description="Only tours scheduled at or after this time"),
    before: datetime | None = Query(None, description="Only tours scheduled before this time"),
) -> Page[TourRead]:
    repo = TourRepository(session)
    filters = []
    if unit_id is not None:
        filters.append(Tour.unit_id == unit_id)
    if status_ is not None:
        filters.append(Tour.status == status_)
    if after is not None:
        filters.append(Tour.scheduled_at >= after)
    if before is not None:
        filters.append(Tour.scheduled_at < before)
    items = repo.list(limit=limit, offset=offset, order_by=Tour.scheduled_at, filters=filters)
    total = repo.count(filters=filters)
    return Page[TourRead](
        items=[TourRead.model_validate(o) for o in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{tour_id}", response_model=TourRead)
def get_tour(tour_id: uuid.UUID, session: SessionDep) -> TourRead:
    return TourRead.model_validate(TourRepository(session).get_or_404(tour_id))


@router.post("/", response_model=TourRead, status_code=status.HTTP_201_CREATED)
def create_tour(payload: TourCreate, session: SessionDep) -> TourRead:
    repo = TourRepository(session)
    return TourRead.model_validate(repo.create(Tour(**payload.model_dump())))


@router.patch("/{tour_id}", response_model=TourRead)
def update_tour(tour_id: uuid.UUID, payload: TourUpdate, session: SessionDep) -> TourRead:
    repo = TourRepository(session)
    obj = repo.get_or_404(tour_id)
    return TourRead.model_validate(repo.update(obj, payload.model_dump(exclude_unset=True)))


@router.delete("/{tour_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tour(tour_id: uuid.UUID, session: SessionDep) -> None:
    repo = TourRepository(session)
    repo.delete(repo.get_or_404(tour_id))
