"""Shared FastAPI dependencies.

Import these via `Depends(get_session)` etc. in router signatures.
"""

from typing import Annotated

from core.db import get_session as _get_session
from fastapi import Depends
from sqlmodel import Session


def get_session_dep():
    """FastAPI dependency wrapper for the request-scoped DB session."""
    yield from _get_session()


# Reusable annotated alias — saves typing in every route signature.
SessionDep = Annotated[Session, Depends(get_session_dep)]
