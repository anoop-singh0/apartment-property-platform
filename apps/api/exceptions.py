"""Centralized exception handling.

Every router can `raise NotFoundError(...)` / `raise ConflictError(...)` instead
of throwing FastAPI HTTPException directly. Makes routers more readable and
centralizes the error response shape.
"""

from core.logging import get_logger
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, NoResultFound

log = get_logger("api.exceptions")


class APIError(Exception):
    """Base class for explicit API errors. Subclass and set `status_code`."""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR

    def __init__(self, detail: str):
        self.detail = detail
        super().__init__(detail)


class NotFoundError(APIError):
    status_code = status.HTTP_404_NOT_FOUND


class ConflictError(APIError):
    status_code = status.HTTP_409_CONFLICT


class BadRequestError(APIError):
    status_code = status.HTTP_400_BAD_REQUEST


def _error_response(status_code: int, detail: str, code: str | None = None) -> JSONResponse:
    body: dict = {"detail": detail}
    if code:
        body["code"] = code
    return JSONResponse(status_code=status_code, content=body)


def register_exception_handlers(app: FastAPI) -> None:
    """Wire every custom + library exception to a consistent JSON response."""

    @app.exception_handler(APIError)
    async def _api_error(_request: Request, exc: APIError) -> JSONResponse:
        log.warning("api_error", status=exc.status_code, detail=exc.detail)
        return _error_response(exc.status_code, exc.detail, code=type(exc).__name__)

    @app.exception_handler(NoResultFound)
    async def _no_result(_request: Request, exc: NoResultFound) -> JSONResponse:
        return _error_response(status.HTTP_404_NOT_FOUND, str(exc) or "Not found")

    @app.exception_handler(IntegrityError)
    async def _integrity(_request: Request, exc: IntegrityError) -> JSONResponse:
        log.warning("integrity_error", error=str(exc.orig))
        return _error_response(
            status.HTTP_409_CONFLICT,
            "Database constraint violated. Likely a unique-key or foreign-key conflict.",
            code="IntegrityError",
        )

    @app.exception_handler(RequestValidationError)
    async def _validation(_request: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"detail": exc.errors()},
        )
