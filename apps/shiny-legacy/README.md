# apps/shiny-legacy — DEPRECATED

> **Status:** quarantined. Will be **deleted in Phase 11** the moment the
> Next.js frontend reaches feature parity.

This is the original course-project Shiny app. It is preserved here only as a
reference while we rebuild the same features on a modern stack (FastAPI +
Next.js).

## Why it's broken right now

- `apps/shiny-legacy/database/` was deleted in Phase 0 (data wipe). The
  pricing optimizer, applicant ranker, and apartment-info chatbot all read
  from CSVs that no longer exist.
- `.env` and `credentials.json` were deleted in Phase 0 (security triage).
  No Gemini calls or Google Calendar integration will succeed.

## Do not modify

Bug fixes, dependency upgrades, and feature additions should land in
`apps/api/` + `apps/web/`, not here. This directory is dead code walking.
