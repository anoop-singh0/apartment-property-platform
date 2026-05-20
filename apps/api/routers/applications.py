"""Applications router."""

import uuid
from datetime import UTC, datetime

from apps.api.deps import SessionDep
from apps.api.repositories.base import BaseRepository
from apps.api.schemas.applications import (
    ApplicationCreate,
    ApplicationRead,
    ApplicationUpdate,
)
from apps.api.schemas.common import Page
from core.models import Application
from core.models.applications import ApplicationStatus
from fastapi import APIRouter, Query, status

router = APIRouter()


class ApplicationRepository(BaseRepository[Application]):
    model = Application


@router.get("/", response_model=Page[ApplicationRead])
def list_applications(
    session: SessionDep,
    *,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    unit_id: uuid.UUID | None = None,
    applicant_id: uuid.UUID | None = None,
    status_: ApplicationStatus | None = Query(None, alias="status"),
    min_ai_score: int | None = Query(None, ge=0, le=100),
) -> Page[ApplicationRead]:
    repo = ApplicationRepository(session)
    filters = []
    if unit_id is not None:
        filters.append(Application.unit_id == unit_id)
    if applicant_id is not None:
        filters.append(Application.applicant_id == applicant_id)
    if status_ is not None:
        filters.append(Application.status == status_)
    if min_ai_score is not None:
        filters.append(Application.ai_score >= min_ai_score)
    items = repo.list(
        limit=limit,
        offset=offset,
        order_by=Application.submitted_at.desc(),
        filters=filters,
    )
    total = repo.count(filters=filters)
    return Page[ApplicationRead](
        items=[ApplicationRead.model_validate(o) for o in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{application_id}", response_model=ApplicationRead)
def get_application(application_id: uuid.UUID, session: SessionDep) -> ApplicationRead:
    return ApplicationRead.model_validate(ApplicationRepository(session).get_or_404(application_id))


@router.post("/", response_model=ApplicationRead, status_code=status.HTTP_201_CREATED)
def create_application(payload: ApplicationCreate, session: SessionDep) -> ApplicationRead:
    repo = ApplicationRepository(session)
    obj = Application(**payload.model_dump())
    return ApplicationRead.model_validate(repo.create(obj))


@router.patch("/{application_id}", response_model=ApplicationRead)
def update_application(
    application_id: uuid.UUID,
    payload: ApplicationUpdate,
    session: SessionDep,
) -> ApplicationRead:
    repo = ApplicationRepository(session)
    obj = repo.get_or_404(application_id)
    patch = payload.model_dump(exclude_unset=True)
    # If status transitions to a terminal state and decided_at isn't set, stamp it.
    terminal = {ApplicationStatus.APPROVED, ApplicationStatus.REJECTED, ApplicationStatus.WITHDRAWN}
    if patch.get("status") in terminal and "decided_at" not in patch and obj.decided_at is None:
        patch["decided_at"] = datetime.now(UTC)
    return ApplicationRead.model_validate(repo.update(obj, patch))


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(application_id: uuid.UUID, session: SessionDep) -> None:
    repo = ApplicationRepository(session)
    repo.delete(repo.get_or_404(application_id))
