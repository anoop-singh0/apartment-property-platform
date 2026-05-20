# apps/web — Next.js 15 frontend

> **Status:** stub — built out in Phase 11.

The polished, public-facing UI. Replaces the Shiny app in Phase 11.

## Stack (Phase 11)

- Next.js 15 (App Router)
- TypeScript
- Tailwind CSS + shadcn/ui
- TanStack Query + Table
- Recharts for charts
- Vercel AI SDK (`@ai-sdk/anthropic`) for streaming chat
- Supabase Auth for manager login

## Pages

- `/` — landing
- `/chat` — tenant streaming chat (anonymous)
- `/manager` — dashboard (KPI cards, occupancy heatmap, charts)
- `/manager/applicants` — sortable/filterable applicant table
- `/manager/listings` — listing generator with drag-and-drop upload
- `/manager/maintenance` — ticket kanban board
- `/manager/contracts` — lease preview + download

## Assets carried over

The 11 stock home images from the old Shiny app are at `public/images/`
ready for use in the new landing page gallery.
