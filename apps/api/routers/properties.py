"""Properties router — apartment complexes."""

import uuid

from apps.api.deps import SessionDep
from apps.api.exceptions import NotFoundError
from apps.api.repositories.base import BaseRepository
from apps.api.schemas.common import Page
from apps.api.schemas.properties import (
    PropertyCreate,
    PropertyRead,
    PropertyUpdate,
)
from core.models import Property
from fastapi import APIRouter, Query, status

router = APIRouter()


class PropertyRepository(BaseRepository[Property]):
    model = Property


@router.get("/", response_model=Page[PropertyRead])
def list_properties(
    session: SessionDep,
    *,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    city: str | None = Query(None, description="Filter by city (case-sensitive exact match)"),
) -> Page[PropertyRead]:
    """List managed properties with optional city filter."""
    repo = PropertyRepository(session)
    filters = [Property.city == city] if city else []
    items = repo.list(limit=limit, offset=offset, order_by=Property.name, filters=filters)
    total = repo.count(filters=filters)
    return Page[PropertyRead](
        items=[PropertyRead.model_validate(o) for o in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{property_id}", response_model=PropertyRead)
def get_property(property_id: uuid.UUID, session: SessionDep) -> PropertyRead:
    repo = PropertyRepository(session)
    return PropertyRead.model_validate(repo.get_or_404(property_id))


@router.post("/", response_model=PropertyRead, status_code=status.HTTP_201_CREATED)
def create_property(payload: PropertyCreate, session: SessionDep) -> PropertyRead:
    repo = PropertyRepository(session)
    obj = Property(**payload.model_dump())
    return PropertyRead.model_validate(repo.create(obj))


@router.patch("/{property_id}", response_model=PropertyRead)
def update_property(
    property_id: uuid.UUID,
    payload: PropertyUpdate,
    session: SessionDep,
) -> PropertyRead:
    repo = PropertyRepository(session)
    obj = repo.get_or_404(property_id)
    return PropertyRead.model_validate(repo.update(obj, payload.model_dump(exclude_unset=True)))


@router.delete("/{property_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_property(property_id: uuid.UUID, session: SessionDep) -> None:
    repo = PropertyRepository(session)
    obj = repo.get(property_id)
    if obj is None:
        raise NotFoundError(f"Property {property_id} not found")
    repo.delete(obj)
