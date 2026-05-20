"""Base classes and mixins shared by every table."""

from datetime import UTC, datetime

from sqlalchemy.sql import func
from sqlmodel import Field, SQLModel


def _utcnow() -> datetime:
    return datetime.now(UTC)


class TimestampedModel(SQLModel):
    """Inherit-from-me to get created_at/updated_at on every row.

    Server defaults use Postgres `now()`, so they fire correctly even for
    direct-SQL inserts (Alembic data migrations, bulk-load scripts).
    """

    created_at: datetime = Field(
        default_factory=_utcnow,
        sa_column_kwargs={
            "server_default": func.now(),
            "nullable": False,
        },
    )
    updated_at: datetime = Field(
        default_factory=_utcnow,
        sa_column_kwargs={
            "server_default": func.now(),
            "onupdate": func.now(),
            "nullable": False,
        },
    )
