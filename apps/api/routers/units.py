"""Units router — individual apartments. Has the richest filter set."""

import uuid
from decimal import Decimal

from apps.api.deps import SessionDep
from apps.api.repositories.base import BaseRepository
from apps.api.schemas.common import Page
from apps.api.schemas.units import UnitCreate, UnitRead, UnitUpdate
from core.models import Unit
from fastapi import APIRouter, Query, status

router = APIRouter()


class UnitRepository(BaseRepository[Unit]):
    model = Unit


@router.get("/", response_model=Page[UnitRead])
def list_units(
    session: SessionDep,
    *,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    property_id: uuid.UUID | None = None,
    is_vacant: bool | None = None,
    min_bedrooms: int | None = Query(None, ge=0),
    max_bedrooms: int | None = Query(None, ge=0, le=10),
    min_rent: Decimal | None = Query(None, ge=0),
    max_rent: Decimal | None = Query(None, ge=0),
) -> Page[UnitRead]:
    """Paginated unit listing with rich filters.

    Combine filters freely — e.g. `?property_id=...&is_vacant=true&min_bedrooms=2`.
    """
    repo = UnitRepository(session)
    filters = []
    if property_id is not None:
        filters.append(Unit.property_id == property_id)
    if is_vacant is not None:
        filters.append(Unit.is_vacant == is_vacant)
    if min_bedrooms is not None:
        filters.append(Unit.bedrooms >= min_bedrooms)
    if max_bedrooms is not None:
        filters.append(Unit.bedrooms <= max_bedrooms)
    if min_rent is not None:
        filters.append(Unit.rent >= min_rent)
    if max_rent is not None:
        filters.append(Unit.rent <= max_rent)

    items = repo.list(limit=limit, offset=offset, order_by=Unit.name, filters=filters)
    total = repo.count(filters=filters)
    return Page[UnitRead](
        items=[UnitRead.model_validate(o) for o in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{unit_id}", response_model=UnitRead)
def get_unit(unit_id: uuid.UUID, session: SessionDep) -> UnitRead:
    return UnitRead.model_validate(UnitRepository(session).get_or_404(unit_id))


@router.post("/", response_model=UnitRead, status_code=status.HTTP_201_CREATED)
def create_unit(payload: UnitCreate, session: SessionDep) -> UnitRead:
    repo = UnitRepository(session)
    obj = Unit(**payload.model_dump())
    return UnitRead.model_validate(repo.create(obj))


@router.patch("/{unit_id}", response_model=UnitRead)
def update_unit(unit_id: uuid.UUID, payload: UnitUpdate, session: SessionDep) -> UnitRead:
    repo = UnitRepository(session)
    obj = repo.get_or_404(unit_id)
    return UnitRead.model_validate(repo.update(obj, payload.model_dump(exclude_unset=True)))


@router.delete("/{unit_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_unit(unit_id: uuid.UUID, session: SessionDep) -> None:
    repo = UnitRepository(session)
    repo.delete(repo.get_or_404(unit_id))
