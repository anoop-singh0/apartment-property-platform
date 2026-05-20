"""Vector embeddings for hybrid retrieval over units + competitor listings.

Uses `pgvector` extension. Voyage-3 produces 1024-dim embeddings.

The (source_type, source_id) pair is logically a polymorphic FK. We don't
enforce it at the DB level — there's no clean way to do polymorphic FKs in
Postgres without three tables — but we DO enforce uniqueness on the pair so
re-embedding the same source updates the existing row.
"""

import uuid
from enum import StrEnum

from pgvector.sqlalchemy import Vector
from sqlalchemy import Column, Index, UniqueConstraint
from sqlmodel import Field

from core.config import settings
from core.models.base import TimestampedModel


class EmbeddingSourceType(StrEnum):
    """Which kind of entity an embedding refers to."""

    UNIT = "unit"
    COMPETITOR_LISTING = "competitor_listing"


class ListingEmbedding(TimestampedModel, table=True):
    """One embedding row per (source_type, source_id)."""

    __tablename__ = "listing_embeddings"
    __table_args__ = (
        UniqueConstraint(
            "source_type",
            "source_id",
            name="uq_embeddings_source",
        ),
        # IVFFlat index gets created in a follow-up Alembic op after we have
        # enough rows to train it (~1000+). For now, a plain B-tree on the
        # source columns is enough.
        Index("ix_embeddings_source_type", "source_type"),
    )

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    source_type: EmbeddingSourceType = Field(index=True)
    source_id: uuid.UUID = Field(index=True)

    content_hash: str = Field(
        max_length=64,
        description="SHA-256 of the embedded text — for change detection",
    )
    embedded_text: str = Field(description="The exact text that was embedded")

    embedding: list[float] = Field(
        sa_column=Column(
            Vector(settings.voyage_embedding_dimensions),
            nullable=False,
        ),
    )
    model_name: str = Field(
        default_factory=lambda: settings.voyage_embedding_model,
        max_length=80,
    )
