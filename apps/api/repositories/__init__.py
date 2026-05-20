"""Repository layer — wraps SQLModel queries.

Routers depend on repositories, never directly on SQLModel/SQLAlchemy. This
keeps query logic testable in isolation and lets us swap storage backends
(or add caching) without touching routes.
"""
