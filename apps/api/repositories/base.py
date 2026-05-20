"""Generic CRUD repository — inherit and set `model` for per-resource repos."""

# `from __future__ import annotations` makes all annotations lazy strings, so
# our `list` method name doesn't shadow the built-in `list` type when used in
# subsequent method signatures like `def count(self, *, filters: list[Any] | None)`.
from __future__ import annotations

from typing import TYPE_CHECKING, Any, ClassVar, Generic, TypeVar

from sqlalchemy import func
from sqlmodel import Session, SQLModel, select

if TYPE_CHECKING:
    import uuid

ModelT = TypeVar("ModelT", bound=SQLModel)


class BaseRepository(Generic[ModelT]):
    """CRUD + pagination + count for any SQLModel table.

    Subclass with:
        class UnitRepository(BaseRepository[Unit]):
            model = Unit
    """

    model: ClassVar[type[SQLModel]]

    def __init__(self, session: Session):
        self.session = session

    # ── Single-row reads ─────────────────────────────────────────────────
    def get(self, id_: uuid.UUID) -> ModelT | None:
        return self.session.get(self.model, id_)  # type: ignore[return-value]

    def get_or_404(self, id_: uuid.UUID) -> ModelT:
        from apps.api.exceptions import NotFoundError

        obj = self.get(id_)
        if obj is None:
            raise NotFoundError(f"{self.model.__name__} {id_} not found")
        return obj

    # ── Lists ────────────────────────────────────────────────────────────
    def list(
        self,
        *,
        limit: int = 50,
        offset: int = 0,
        order_by: Any | None = None,
        filters: list[Any] | None = None,
    ) -> list[ModelT]:
        stmt = select(self.model)
        if filters:
            stmt = stmt.where(*filters)
        if order_by is not None:
            stmt = stmt.order_by(order_by)
        stmt = stmt.offset(offset).limit(limit)
        return list(self.session.exec(stmt).all())  # type: ignore[return-value]

    def count(self, *, filters: list[Any] | None = None) -> int:
        stmt = select(func.count()).select_from(self.model)
        if filters:
            stmt = stmt.where(*filters)
        return self.session.exec(stmt).one()

    # ── Mutations ────────────────────────────────────────────────────────
    def create(self, obj: ModelT) -> ModelT:
        self.session.add(obj)
        self.session.commit()
        self.session.refresh(obj)
        return obj

    def update(self, db_obj: ModelT, patch: dict) -> ModelT:
        for key, value in patch.items():
            if value is not None or key in db_obj.model_fields_set:
                setattr(db_obj, key, value)
        self.session.commit()
        self.session.refresh(db_obj)
        return db_obj

    def delete(self, db_obj: ModelT) -> None:
        self.session.delete(db_obj)
        self.session.commit()
