"""HTTP middleware — request logging."""

import time
import uuid

from core.logging import get_logger
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

log = get_logger("api.http")


class LoggingMiddleware(BaseHTTPMiddleware):
    """Log every request with timing + a per-request UUID for correlation."""

    async def dispatch(self, request: Request, call_next) -> Response:
        request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
        start = time.perf_counter()
        try:
            response = await call_next(request)
            duration_ms = (time.perf_counter() - start) * 1000
            log.info(
                "http_request",
                method=request.method,
                path=request.url.path,
                status=response.status_code,
                duration_ms=round(duration_ms, 2),
                request_id=request_id,
            )
            response.headers["x-request-id"] = request_id
            return response
        except Exception as exc:
            duration_ms = (time.perf_counter() - start) * 1000
            log.exception(
                "http_unhandled_error",
                method=request.method,
                path=request.url.path,
                duration_ms=round(duration_ms, 2),
                request_id=request_id,
                error=str(exc),
            )
            raise
