# apps/api — FastAPI backend

> **Status:** stub — built out in Phase 3.

This is the REST API that the Next.js frontend and Evidence dashboards talk to.
It owns all business logic, the agent loop, tool execution, and database access.

## Planned layout (Phase 3)

```
apps/api/
├── main.py                  # FastAPI app factory + middleware
├── core/
│   ├── config.py            # pydantic-settings
│   ├── db.py                # SQLModel engine + session dependency
│   ├── logging.py           # structlog config
│   └── security.py
├── models/                  # SQLModel ORM models
├── schemas/                 # Pydantic request/response models
├── repositories/            # Data access layer
├── routers/                 # FastAPI routers per resource
├── services/                # llm.py, embeddings.py, retrieval.py, ml.py
└── agent/                   # Anthropic tool-use agent loop + tool schemas
```
