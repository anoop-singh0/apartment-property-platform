# dbt_project — analytics warehouse

> **Status:** stub — built out in Phase 6.

dbt transforms raw Supabase Postgres tables into a clean, tested, documented
analytics layer that Evidence dashboards and the ML notebooks read from.

## Planned model layout (Phase 6)

```
dbt_project/
├── dbt_project.yml
├── profiles.yml.template
├── models/
│   ├── staging/
│   │   ├── stg_apartments.sql
│   │   ├── stg_units.sql
│   │   ├── stg_applicants.sql
│   │   ├── stg_applications.sql
│   │   ├── stg_competitor_listings.sql
│   │   ├── stg_maintenance_tickets.sql
│   │   └── stg_monthly_kpis.sql
│   └── marts/
│       ├── dim_unit.sql
│       ├── dim_applicant.sql
│       ├── fct_monthly_revenue.sql
│       ├── fct_pricing_opportunity.sql
│       ├── fct_maintenance_sla.sql
│       ├── fct_application_funnel.sql
│       └── fct_competitor_price_drift.sql
├── tests/                   # singular tests
├── macros/
└── seeds/
```
