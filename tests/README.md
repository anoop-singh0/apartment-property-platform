# tests — pytest suite

> **Status:** stub — populated alongside each phase that introduces code.

```
tests/
├── conftest.py              # shared fixtures (test DB, FastAPI client, fakes)
├── api/                     # FastAPI router tests (Phase 3)
├── agent/                   # Tool-use agent loop tests (Phase 4)
├── pipelines/               # Prefect flow + GE suite tests (Phases 5, 7, 9)
└── unit/                    # Pure unit tests for services and helpers
```

Run with `make test` or `uv run pytest`.
