# apps/evidence — BI dashboards

> **Status:** stub — built out in Phase 10.

A Git-versioned Evidence (https://evidence.dev) project that reads directly
from the Supabase Postgres warehouse and renders Markdown-defined dashboards.
Deployed to Netlify automatically via CI on every push to `main`.

## Planned pages

- `overview.md` — occupancy %, ARPU, monthly revenue trend, vacancy heatmap
- `pricing.md` — per-unit opportunity cost, market price comparison, drift
- `applicants.md` — funnel, conversion rate, time-to-fill, score distribution
- `maintenance.md` — SLA by urgency + specialty, ticket lifecycle
- `competitors.md` — competitor price-over-time charts (uses scraped snapshots)

## Why Evidence (vs Metabase / Looker / Power BI)

- 100% Git-versioned — the dashboard config is plain Markdown + SQL, so
  it lives next to the code that produces the data
- Free hosting on Netlify — no SaaS lock-in
- SQL-native — no proprietary modeling language
