"""SQLModel ORM models for every table in the warehouse.

Importing this package registers all tables on `SQLModel.metadata`. Alembic's
`env.py` does exactly this so autogenerate sees the full schema.
"""

from core.models.applicants import Applicant
from core.models.applications import Application, ApplicationStatus
from core.models.base import TimestampedModel
from core.models.competitors import (
    CompetitorListing,
    CompetitorSnapshot,
    SourceProvider,
)
from core.models.embeddings import EmbeddingSourceType, ListingEmbedding
from core.models.enums import EmploymentStatus, Specialty, Urgency
from core.models.kpis import MonthlyKPI
from core.models.maintenance import (
    MaintenanceStaff,
    MaintenanceTicket,
    TicketStatus,
)
from core.models.properties import Property
from core.models.tours import Tour, TourStatus
from core.models.units import Unit

__all__ = [
    "Applicant",
    "Application",
    "ApplicationStatus",
    "CompetitorListing",
    "CompetitorSnapshot",
    "EmbeddingSourceType",
    "EmploymentStatus",
    "ListingEmbedding",
    "MaintenanceStaff",
    "MaintenanceTicket",
    "MonthlyKPI",
    "Property",
    "SourceProvider",
    "Specialty",
    "TicketStatus",
    "TimestampedModel",
    "Tour",
    "TourStatus",
    "Unit",
    "Urgency",
]
