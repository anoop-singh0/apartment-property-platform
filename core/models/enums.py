"""Enum types reused across multiple tables.

Single-table-specific enums (e.g. ApplicationStatus, TicketStatus) live with
their table. These ones cross tables.
"""

from enum import StrEnum


class EmploymentStatus(StrEnum):
    """How an applicant earns their income."""

    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    SELF_EMPLOYED = "self_employed"
    CONTRACT = "contract"
    UNEMPLOYED = "unemployed"
    STUDENT = "student"
    RETIRED = "retired"


class Specialty(StrEnum):
    """Maintenance-staff specialization."""

    PLUMBER = "plumber"
    ELECTRICIAN = "electrician"
    HVAC = "hvac"
    HANDYMAN = "handyman"
    LOCKSMITH = "locksmith"
    CLEANER = "cleaner"
    LANDSCAPER = "landscaper"
    APPLIANCE_TECH = "appliance_tech"


class Urgency(StrEnum):
    """Maintenance-ticket urgency classification."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    EMERGENCY = "emergency"
