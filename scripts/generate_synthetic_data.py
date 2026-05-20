"""Generate a realistic synthetic dataset and load it into the warehouse.

Run from the repo root:

    uv run python scripts/generate_synthetic_data.py

By default this is *idempotent-ish*: pass `--reset` to truncate every table
first. Without `--reset`, re-running adds duplicates and will fail uniqueness
constraints — so the explicit confirmation is on purpose.

What you get:

* 3 properties across SoCal (Rady Apartments, Sunset Heights, Pacific View)
* ~60 units distributed across them, mixed occupancy
* ~200 applicants with realistic credit / income / employment distributions
* ~150 applications in various pipeline stages, scored 0-100
* ~30 maintenance staff across 6 specialties
* ~75 maintenance tickets in various lifecycle states
* ~120 tours, half in the past (completed/no-show) and half upcoming
* 24 months of monthly KPI history per property, with seasonality
* 80 synthetic competitor listings + one snapshot each (real scrape comes in
  Phase 7)
"""

from __future__ import annotations

import argparse
import hashlib
import random
import sys
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from pathlib import Path

# Make repo root importable so this script can find `core.*` packages.
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from core.db import get_direct_engine  # noqa: E402
from core.logging import configure_logging, get_logger  # noqa: E402
from core.models import (  # noqa: E402
    Applicant,
    Application,
    ApplicationStatus,
    CompetitorListing,
    CompetitorSnapshot,
    EmploymentStatus,
    MaintenanceStaff,
    MaintenanceTicket,
    MonthlyKPI,
    Property,
    SourceProvider,
    Specialty,
    TicketStatus,
    Tour,
    TourStatus,
    Unit,
    Urgency,
)
from faker import Faker  # noqa: E402
from sqlalchemy import text  # noqa: E402
from sqlmodel import Session, select  # noqa: E402

configure_logging()
log = get_logger("seed")

SEED = 42  # for reproducibility across runs
random.seed(SEED)
fake = Faker()
Faker.seed(SEED)

# ─────────────────────────────────────────────────────────────────────────────
# Domain constants
# ─────────────────────────────────────────────────────────────────────────────

PROPERTIES = [
    {
        "name": "Rady Apartments",
        "address": "619 Vincent Ave",
        "city": "San Diego",
        "state": "CA",
        "zip_code": "92122",
        "year_built": 2015,
        "contact_email": "rady@radyapartments.com",
        "contact_phone": "(619) 123-4567",
        "amenities": ["Pool", "Fitness Center", "Underground Parking", "Rooftop Deck"],
        "unit_count": 24,
    },
    {
        "name": "Sunset Heights",
        "address": "1455 Sunset Blvd",
        "city": "Los Angeles",
        "state": "CA",
        "zip_code": "90026",
        "year_built": 2019,
        "contact_email": "leasing@sunsetheights.la",
        "contact_phone": "(323) 555-0142",
        "amenities": ["Co-working Lounge", "Pet Spa", "EV Chargers", "Concierge"],
        "unit_count": 20,
    },
    {
        "name": "Pacific View",
        "address": "3201 Geary Blvd",
        "city": "San Francisco",
        "state": "CA",
        "zip_code": "94118",
        "year_built": 2008,
        "contact_email": "hello@pacificviewsf.com",
        "contact_phone": "(415) 555-0199",
        "amenities": ["Courtyard", "Bike Storage", "Package Lockers"],
        "unit_count": 18,
    },
]

UNIT_FEATURES = [
    "Balcony",
    "Washer/Dryer in unit",
    "Stainless steel appliances",
    "Quartz countertops",
    "Hardwood floors",
    "Walk-in closet",
    "City view",
    "Pet-friendly",
    "Smart thermostat",
    "Floor-to-ceiling windows",
    "Updated bathroom",
    "Den / office nook",
]

MAINT_ISSUES_BY_SPECIALTY: dict[Specialty, list[str]] = {
    Specialty.PLUMBER: [
        "Kitchen faucet leaks at the base",
        "Bathroom sink drain clogged",
        "Toilet runs continuously",
        "Low water pressure in shower",
        "Garbage disposal jammed",
    ],
    Specialty.ELECTRICIAN: [
        "Outlet in living room has no power",
        "Bedroom light fixture flickering",
        "Breaker tripping repeatedly",
        "Hallway smoke detector chirping",
        "GFCI not resetting in bathroom",
    ],
    Specialty.HVAC: [
        "AC blowing warm air",
        "Heater making banging sound",
        "Thermostat not responding",
        "Air filter overdue, smells musty",
        "Furnace not igniting on startup",
    ],
    Specialty.HANDYMAN: [
        "Cabinet door hinge broken",
        "Bedroom door won't latch",
        "Loose railing on balcony",
        "Patch hole in wall from previous tenant",
        "Closet shelf collapsed",
    ],
    Specialty.LOCKSMITH: [
        "Replace front door lock cylinder",
        "Re-key all locks after move-out",
        "Mailbox key lost",
    ],
    Specialty.CLEANER: [
        "Carpet deep-clean between tenancies",
        "Move-out unit turnover",
        "Common-area weekly clean",
    ],
}

EMPLOYMENT_DIST = [
    (EmploymentStatus.FULL_TIME, 0.55),
    (EmploymentStatus.SELF_EMPLOYED, 0.15),
    (EmploymentStatus.CONTRACT, 0.10),
    (EmploymentStatus.PART_TIME, 0.08),
    (EmploymentStatus.STUDENT, 0.07),
    (EmploymentStatus.RETIRED, 0.03),
    (EmploymentStatus.UNEMPLOYED, 0.02),
]


# ─────────────────────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────────────────────


def weighted_choice(choices: list[tuple]) -> object:
    """Pick from [(value, weight), ...] respecting weights."""
    values, weights = zip(*choices, strict=False)
    return random.choices(values, weights=weights, k=1)[0]


def realistic_rent(bedrooms: int, sqft: int, city: str) -> Decimal:
    """Generate a plausible rent given size and market."""
    base = {"San Diego": 2.80, "Los Angeles": 3.40, "San Francisco": 4.80}.get(city, 3.0)
    raw = sqft * base + bedrooms * 150 + random.uniform(-200, 300)
    return Decimal(str(round(raw / 25) * 25))  # snap to nearest $25


def realistic_credit_score() -> int:
    """Credit-score distribution that *roughly* matches US adults."""
    return int(max(300, min(850, random.normalvariate(700, 75))))


def realistic_income(employment: EmploymentStatus) -> Decimal:
    """Monthly income, varying by employment type."""
    ranges = {
        EmploymentStatus.FULL_TIME: (4000, 14000),
        EmploymentStatus.SELF_EMPLOYED: (3000, 18000),
        EmploymentStatus.CONTRACT: (4500, 12000),
        EmploymentStatus.PART_TIME: (1500, 4000),
        EmploymentStatus.STUDENT: (800, 2500),
        EmploymentStatus.RETIRED: (2000, 6000),
        EmploymentStatus.UNEMPLOYED: (0, 1500),
    }
    lo, hi = ranges[employment]
    return Decimal(str(round(random.uniform(lo, hi), 2)))


def realistic_rental_history() -> str:
    templates = [
        "Excellent history — landlord reference available.",
        "No issues, always paid on time.",
        "First-time renter, no rental history yet.",
        "One late payment in the past 24 months.",
        "Moved twice in the last 3 years for job relocations.",
        "Previous eviction in 2022 due to a disputed lease termination.",
        "Has lived in current unit for 5+ years.",
    ]
    return random.choice(templates)


# ─────────────────────────────────────────────────────────────────────────────
# Seed functions
# ─────────────────────────────────────────────────────────────────────────────


def reset_tables(session: Session) -> None:
    """TRUNCATE every domain table. DESTRUCTIVE."""
    tables = [
        "competitor_snapshots",
        "competitor_listings",
        "listing_embeddings",
        "monthly_kpis",
        "tours",
        "maintenance_tickets",
        "maintenance_staff",
        "applications",
        "applicants",
        "units",
        "properties",
    ]
    # Skip tables that don't exist yet (e.g. listing_embeddings before pgvector
    # migration ran).
    for t in tables:
        try:
            session.exec(text(f"TRUNCATE TABLE {t} RESTART IDENTITY CASCADE"))
        except Exception as e:
            log.warning("truncate_skipped", table=t, error=str(e))
    session.commit()


def seed_properties(session: Session) -> list[Property]:
    log.info("seed_properties_start")
    props: list[Property] = []
    for p in PROPERTIES:
        prop = Property(
            name=p["name"],
            address=p["address"],
            city=p["city"],
            state=p["state"],
            zip_code=p["zip_code"],
            year_built=p["year_built"],
            contact_email=p["contact_email"],
            contact_phone=p["contact_phone"],
            amenities=p["amenities"],
        )
        session.add(prop)
        props.append(prop)
    session.commit()
    for p in props:
        session.refresh(p)
    log.info("seed_properties_done", count=len(props))
    return props


def seed_units(session: Session, properties: list[Property]) -> list[Unit]:
    log.info("seed_units_start")
    units: list[Unit] = []
    for prop, prop_cfg in zip(properties, PROPERTIES, strict=True):
        for i in range(1, prop_cfg["unit_count"] + 1):
            bedrooms = weighted_choice([(0, 0.10), (1, 0.35), (2, 0.35), (3, 0.20)])
            bathrooms = max(1.0, bedrooms - 0.5 + random.choice([0, 0, 0.5, 1]))
            sqft = {0: 480, 1: 720, 2: 1050, 3: 1380}[bedrooms] + random.randint(-80, 120)
            rent = realistic_rent(bedrooms, sqft, prop.city)
            is_vacant = random.random() < 0.18  # 18% vacancy rate
            features = random.sample(UNIT_FEATURES, k=random.randint(3, 7))
            unit = Unit(
                property_id=prop.id,
                name=f"Unit {(100 if i <= prop_cfg['unit_count'] // 2 else 200) + i}",
                bedrooms=bedrooms,
                bathrooms=bathrooms,
                sqft=sqft,
                floor=random.randint(1, 6),
                rent=rent,
                is_vacant=is_vacant,
                features=features,
                water_cost=Decimal(str(40 + bedrooms * 12)),
                maintenance_cost=Decimal(str(60 + sqft // 40)),
            )
            session.add(unit)
            units.append(unit)
    session.commit()
    for u in units:
        session.refresh(u)
    log.info("seed_units_done", count=len(units))
    return units


def seed_applicants(session: Session, n: int = 200) -> list[Applicant]:
    log.info("seed_applicants_start", n=n)
    apps: list[Applicant] = []
    used_emails: set[str] = set()
    while len(apps) < n:
        emp = weighted_choice(EMPLOYMENT_DIST)
        email = fake.unique.email()
        if email in used_emails:
            continue
        used_emails.add(email)
        apps.append(
            Applicant(
                full_name=fake.name(),
                email=email,
                phone=fake.phone_number()[:30],
                monthly_income=realistic_income(emp),
                credit_score=realistic_credit_score(),
                employment_status=emp,
                employer=fake.company() if emp != EmploymentStatus.UNEMPLOYED else None,
                rental_history=realistic_rental_history(),
                additional_notes=random.choice(
                    [
                        None,
                        "Non-smoker.",
                        "Has one cat (declawed indoor).",
                        "Has a small dog.",
                        "Looking to move within 30 days.",
                    ]
                ),
            )
        )
    session.add_all(apps)
    session.commit()
    for a in apps:
        session.refresh(a)
    log.info("seed_applicants_done", count=len(apps))
    return apps


def seed_applications(
    session: Session,
    applicants: list[Applicant],
    units: list[Unit],
    n: int = 150,
) -> list[Application]:
    log.info("seed_applications_start", n=n)
    seen: set[tuple] = set()
    out: list[Application] = []
    now = datetime.now(UTC)
    for _ in range(n * 2):  # try harder than n to deal with collisions
        if len(out) >= n:
            break
        applicant = random.choice(applicants)
        unit = random.choice(units)
        key = (applicant.id, unit.id)
        if key in seen:
            continue
        seen.add(key)
        days_ago = random.randint(0, 365)
        submitted_at = now - timedelta(days=days_ago)
        status = weighted_choice(
            [
                (ApplicationStatus.SUBMITTED, 0.20),
                (ApplicationStatus.UNDER_REVIEW, 0.25),
                (ApplicationStatus.APPROVED, 0.30),
                (ApplicationStatus.REJECTED, 0.20),
                (ApplicationStatus.WITHDRAWN, 0.05),
            ]
        )
        decided_at = (
            submitted_at + timedelta(days=random.randint(1, 10))
            if status not in (ApplicationStatus.SUBMITTED, ApplicationStatus.UNDER_REVIEW)
            else None
        )
        # AI score correlates weakly with credit + income-to-rent
        income_to_rent = float(applicant.monthly_income) / max(float(unit.rent), 1)
        score = int(
            max(
                0,
                min(
                    100,
                    25
                    + (applicant.credit_score - 600) * 0.07
                    + min(income_to_rent, 5) * 10
                    + random.uniform(-10, 10),
                ),
            )
        )
        out.append(
            Application(
                applicant_id=applicant.id,
                unit_id=unit.id,
                requested_rent=unit.rent,
                move_in_date=submitted_at + timedelta(days=random.randint(14, 60)),
                status=status,
                submitted_at=submitted_at,
                decided_at=decided_at,
                ai_score=score,
                ai_summary=None,  # real summaries come from the agent in Phase 4
            )
        )
    session.add_all(out)
    session.commit()
    log.info("seed_applications_done", count=len(out))
    return out


def seed_maintenance_staff(session: Session) -> list[MaintenanceStaff]:
    log.info("seed_maintenance_staff_start")
    out: list[MaintenanceStaff] = []
    for spec in Specialty:
        for _ in range(random.randint(3, 5)):
            out.append(
                MaintenanceStaff(
                    name=fake.name(),
                    email=fake.unique.company_email(),
                    phone=fake.phone_number()[:30],
                    specialty=spec,
                    rating=Decimal(str(round(random.uniform(3.5, 5.0), 2))),
                    num_reviews=random.randint(5, 250),
                    hourly_rate=Decimal(
                        str(
                            {
                                Specialty.PLUMBER: random.randint(75, 140),
                                Specialty.ELECTRICIAN: random.randint(85, 160),
                                Specialty.HVAC: random.randint(95, 170),
                                Specialty.HANDYMAN: random.randint(50, 95),
                                Specialty.LOCKSMITH: random.randint(70, 130),
                                Specialty.CLEANER: random.randint(35, 65),
                                Specialty.LANDSCAPER: random.randint(45, 80),
                                Specialty.APPLIANCE_TECH: random.randint(80, 150),
                            }[spec]
                        )
                    ),
                )
            )
    session.add_all(out)
    session.commit()
    for s in out:
        session.refresh(s)
    log.info("seed_maintenance_staff_done", count=len(out))
    return out


def seed_maintenance_tickets(
    session: Session,
    units: list[Unit],
    staff: list[MaintenanceStaff],
    n: int = 75,
) -> list[MaintenanceTicket]:
    log.info("seed_maintenance_tickets_start", n=n)
    by_spec = {s: [m for m in staff if m.specialty == s] for s in Specialty}
    out: list[MaintenanceTicket] = []
    now = datetime.now(UTC)
    for _ in range(n):
        unit = random.choice(units)
        spec = random.choice(list(MAINT_ISSUES_BY_SPECIALTY.keys()))
        issue = random.choice(MAINT_ISSUES_BY_SPECIALTY[spec])
        urgency = weighted_choice(
            [
                (Urgency.LOW, 0.30),
                (Urgency.MEDIUM, 0.45),
                (Urgency.HIGH, 0.20),
                (Urgency.EMERGENCY, 0.05),
            ]
        )
        status = weighted_choice(
            [
                (TicketStatus.OPEN, 0.10),
                (TicketStatus.ASSIGNED, 0.10),
                (TicketStatus.IN_PROGRESS, 0.10),
                (TicketStatus.AWAITING_PARTS, 0.05),
                (TicketStatus.COMPLETED, 0.60),
                (TicketStatus.CANCELLED, 0.05),
            ]
        )
        created_at_offset = timedelta(days=random.randint(0, 300))
        assigned = random.choice(by_spec[spec]) if by_spec[spec] else None
        ticket = MaintenanceTicket(
            unit_id=unit.id,
            assigned_staff_id=assigned.id if assigned and status != TicketStatus.OPEN else None,
            reported_by=fake.name(),
            issue_summary=issue,
            issue_description=fake.paragraph(nb_sentences=2),
            urgency=urgency,
            status=status,
            access_info=random.choice(
                [
                    "Tenant will be home",
                    "Key in lockbox 1234",
                    "Use master key",
                    "Call tenant 30 min before",
                ]
            ),
            scheduled_at=now - created_at_offset + timedelta(days=random.randint(1, 7)),
            completed_at=(
                now - created_at_offset + timedelta(days=random.randint(2, 14))
                if status == TicketStatus.COMPLETED
                else None
            ),
            cost=(
                Decimal(str(round(random.uniform(75, 850), 2)))
                if status == TicketStatus.COMPLETED
                else None
            ),
        )
        out.append(ticket)
    session.add_all(out)
    session.commit()
    log.info("seed_maintenance_tickets_done", count=len(out))
    return out


def seed_tours(session: Session, units: list[Unit], n: int = 120) -> list[Tour]:
    log.info("seed_tours_start", n=n)
    out: list[Tour] = []
    now = datetime.now(UTC)
    for _ in range(n):
        unit = random.choice(units)
        is_past = random.random() < 0.55
        offset = timedelta(days=random.randint(1, 90))
        scheduled = (now - offset) if is_past else (now + offset)
        status = (
            random.choice([TourStatus.COMPLETED, TourStatus.NO_SHOW, TourStatus.CANCELLED])
            if is_past
            else random.choice([TourStatus.SCHEDULED, TourStatus.CONFIRMED])
        )
        out.append(
            Tour(
                unit_id=unit.id,
                prospect_name=fake.name(),
                prospect_email=fake.email(),
                prospect_phone=fake.phone_number()[:30],
                scheduled_at=scheduled,
                duration_minutes=random.choice([30, 30, 30, 45, 60]),
                status=status,
                notes=None,
            )
        )
    session.add_all(out)
    session.commit()
    log.info("seed_tours_done", count=len(out))
    return out


def seed_monthly_kpis(session: Session, properties: list[Property]) -> None:
    log.info("seed_monthly_kpis_start")
    out: list[MonthlyKPI] = []
    today = date.today().replace(day=1)
    for prop, prop_cfg in zip(properties, PROPERTIES, strict=True):
        total_units = prop_cfg["unit_count"]
        for months_ago in range(24):
            year = today.year
            month = today.month - months_ago
            while month <= 0:
                month += 12
                year -= 1
            m = date(year, month, 1)
            # Seasonality: higher occupancy in summer, lower in winter
            season_boost = 0.03 * ((month - 6) ** 2 / -36 + 1)
            occupancy_rate = max(0.70, min(0.98, 0.85 + season_boost + random.uniform(-0.05, 0.05)))
            occupied = int(round(total_units * occupancy_rate))
            avg_rent = realistic_rent(2, 1000, prop.city)
            revenue = Decimal(str(round(float(avg_rent) * occupied, 2)))
            costs = revenue * Decimal("0.32")  # rough opex
            opened = random.randint(2, 8)
            closed = random.randint(2, 8)
            tours_done = random.randint(8, 25)
            applications_in = random.randint(5, 20)
            approved = int(applications_in * random.uniform(0.3, 0.6))
            rejected = int(applications_in * random.uniform(0.2, 0.4))
            out.append(
                MonthlyKPI(
                    property_id=prop.id,
                    month=m,
                    total_units=total_units,
                    occupied_units=occupied,
                    occupancy_rate=Decimal(str(round(occupancy_rate, 4))),
                    total_revenue=revenue,
                    total_costs=costs,
                    net_income=revenue - costs,
                    new_applications=applications_in,
                    approved_applications=approved,
                    rejected_applications=rejected,
                    tickets_opened=opened,
                    tickets_closed=closed,
                    avg_resolution_days=Decimal(str(round(random.uniform(1.5, 7.0), 2))),
                    tours_completed=tours_done,
                    tour_to_application_rate=Decimal(
                        str(round(applications_in / max(tours_done, 1), 4))
                    ),
                )
            )
    session.add_all(out)
    session.commit()
    log.info("seed_monthly_kpis_done", count=len(out))


def seed_competitor_listings(session: Session, n: int = 80) -> None:
    """Synthetic competitor listings + one snapshot each. Real scrape lands in Phase 7."""
    log.info("seed_competitor_listings_start", n=n)
    cities = [
        ("San Diego", "CA", "92122"),
        ("Los Angeles", "CA", "90026"),
        ("San Francisco", "CA", "94118"),
    ]
    listings: list[CompetitorListing] = []
    for i in range(n):
        city, state, zip_code = random.choice(cities)
        bedrooms = weighted_choice([(0, 0.10), (1, 0.35), (2, 0.40), (3, 0.15)])
        sqft = {0: 470, 1: 700, 2: 1020, 3: 1370}[bedrooms] + random.randint(-100, 150)
        name = (
            f"{fake.last_name()} {random.choice(['Apartments', 'Heights', 'Place', 'Residences'])}"
        )
        external_id = hashlib.md5(f"{name}-{i}".encode()).hexdigest()[:16]
        listing = CompetitorListing(
            source_provider=SourceProvider.SYNTHETIC,
            external_id=external_id,
            source_url=f"https://example-competitor.com/listing/{external_id}",
            property_name=name,
            address=fake.street_address(),
            city=city,
            state=state,
            zip_code=zip_code,
            bedrooms=bedrooms,
            bathrooms=max(1.0, bedrooms - 0.5),
            sqft=sqft,
            amenities=random.sample(
                ["Pool", "Gym", "Parking", "Laundry", "Pet-friendly", "Doorman", "Roof Deck"],
                k=random.randint(2, 5),
            ),
            description=fake.paragraph(nb_sentences=4),
        )
        session.add(listing)
        listings.append(listing)
    session.commit()
    for cl in listings:
        session.refresh(cl)

    # one snapshot per listing, dated today
    snaps = [
        CompetitorSnapshot(
            competitor_listing_id=cl.id,
            snapshot_date=date.today(),
            price_min=realistic_rent(cl.bedrooms or 1, cl.sqft or 800, cl.city),
            price_max=realistic_rent(cl.bedrooms or 1, cl.sqft or 800, cl.city) + Decimal("250"),
            is_available=random.random() < 0.7,
        )
        for cl in listings
    ]
    session.add_all(snaps)
    session.commit()
    log.info("seed_competitor_listings_done", count=len(listings))


# ─────────────────────────────────────────────────────────────────────────────
# Entrypoint
# ─────────────────────────────────────────────────────────────────────────────


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reset",
        action="store_true",
        help="TRUNCATE all domain tables before seeding (DESTRUCTIVE).",
    )
    args = parser.parse_args()

    engine = get_direct_engine()
    with Session(engine) as session:
        # Refuse to clobber by default
        existing = session.exec(select(Property)).all()
        if existing and not args.reset:
            log.error(
                "data_already_present",
                msg="Database already has data. Pass --reset to truncate first.",
                existing_properties=len(existing),
            )
            return 1

        if args.reset:
            log.warning("reset_requested", msg="Truncating all domain tables...")
            reset_tables(session)

        properties = seed_properties(session)
        units = seed_units(session, properties)
        applicants = seed_applicants(session)
        seed_applications(session, applicants, units)
        staff = seed_maintenance_staff(session)
        seed_maintenance_tickets(session, units, staff)
        seed_tours(session, units)
        seed_monthly_kpis(session, properties)
        seed_competitor_listings(session)

    # Print summary
    with Session(engine) as session:
        counts = {
            "properties": len(session.exec(select(Property)).all()),
            "units": len(session.exec(select(Unit)).all()),
            "applicants": len(session.exec(select(Applicant)).all()),
            "applications": len(session.exec(select(Application)).all()),
            "maintenance_staff": len(session.exec(select(MaintenanceStaff)).all()),
            "maintenance_tickets": len(session.exec(select(MaintenanceTicket)).all()),
            "tours": len(session.exec(select(Tour)).all()),
            "monthly_kpis": len(session.exec(select(MonthlyKPI)).all()),
            "competitor_listings": len(session.exec(select(CompetitorListing)).all()),
            "competitor_snapshots": len(session.exec(select(CompetitorSnapshot)).all()),
        }
    log.info("seed_complete", **counts)
    print()
    print("┌─────────────────────────────────────┐")
    print("│  Synthetic data loaded successfully │")
    print("├─────────────────────────────────────┤")
    for table, n in counts.items():
        print(f"│  {table:<26} {n:>7}  │")
    print("└─────────────────────────────────────┘")
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
