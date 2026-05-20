"""Applicants router."""

import uuid

from apps.api.deps import SessionDep
from apps.api.repositories.base import BaseRepository
from apps.api.schemas.applicants import (
    ApplicantCreate,
    ApplicantRead,
    ApplicantUpdate,
)
from apps.api.schemas.common import Page
from core.models import Applicant
from core.models.enums import EmploymentStatus
from fastapi import APIRouter, Query, status

router = APIRouter()


class ApplicantRepository(BaseRepository[Applicant]):
    model = Applicant


@router.get("/", response_model=Page[ApplicantRead])
def list_applicants(
    session: SessionDep,
    *,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    min_credit_score: int | None = Query(None, ge=300, le=850),
    employment_status: EmploymentStatus | None = None,
    search: str | None = Query(None, description="Substring match on full_name or email"),
) -> Page[ApplicantRead]:
    repo = ApplicantRepository(session)
    filters = []
    if min_credit_score is not None:
        filters.append(Applicant.credit_score >= min_credit_score)
    if employment_status is not None:
        filters.append(Applicant.employment_status == employment_status)
    if search:
        # Simple ILIKE on name+email; could promote to full-text in Phase 5.
        pattern = f"%{search}%"
        from sqlalchemy import or_

        filters.append(or_(Applicant.full_name.ilike(pattern), Applicant.email.ilike(pattern)))
    items = repo.list(
        limit=limit, offset=offset, order_by=Applicant.created_at.desc(), filters=filters
    )
    total = repo.count(filters=filters)
    return Page[ApplicantRead](
        items=[ApplicantRead.model_validate(o) for o in items],
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{applicant_id}", response_model=ApplicantRead)
def get_applicant(applicant_id: uuid.UUID, session: SessionDep) -> ApplicantRead:
    return ApplicantRead.model_validate(ApplicantRepository(session).get_or_404(applicant_id))


@router.post("/", response_model=ApplicantRead, status_code=status.HTTP_201_CREATED)
def create_applicant(payload: ApplicantCreate, session: SessionDep) -> ApplicantRead:
    repo = ApplicantRepository(session)
    obj = Applicant(**payload.model_dump())
    return ApplicantRead.model_validate(repo.create(obj))


@router.patch("/{applicant_id}", response_model=ApplicantRead)
def update_applicant(
    applicant_id: uuid.UUID,
    payload: ApplicantUpdate,
    session: SessionDep,
) -> ApplicantRead:
    repo = ApplicantRepository(session)
    obj = repo.get_or_404(applicant_id)
    return ApplicantRead.model_validate(repo.update(obj, payload.model_dump(exclude_unset=True)))


@router.delete("/{applicant_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_applicant(applicant_id: uuid.UUID, session: SessionDep) -> None:
    repo = ApplicantRepository(session)
    repo.delete(repo.get_or_404(applicant_id))
