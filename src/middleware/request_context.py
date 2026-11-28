"""Request correlation ID, Server-Timing, and injected latency telemetry."""

from __future__ import annotations

import time
import uuid
from collections.abc import Awaitable, Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from src.domain.responses import MetricsResponse
from src.lib.logger import get_logger, log_event

_LOGGER = get_logger("atmopulse.http")


class TelemetryStore:
    """Instance-scoped in-memory operational metrics counter."""

    def __init__(self) -> None:
        self._total_requests = 0
        self._total_errors = 0
        self._total_latency_ms = 0.0

    def record(self, status_code: int, latency_ms: float) -> None:
        """Record a completed HTTP response status and duration."""
        self._total_requests += 1
        if status_code >= 500:
            self._total_errors += 1
        self._total_latency_ms += latency_ms

    def snapshot(self) -> MetricsResponse:
        """Return an immutable snapshot of collected telemetry."""
        avg = round(self._total_latency_ms / self._total_requests, 2) if self._total_requests else 0.0
        return MetricsResponse(
            total_requests=self._total_requests,
            total_errors=self._total_errors,
            avg_latency_ms=avg,
        )


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Attach X-Request-ID & Server-Timing headers and record metrics."""

    def __init__(self, app: ASGIApp, metrics: TelemetryStore) -> None:
        super().__init__(app)
        self._metrics = metrics

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        req_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
        start = time.perf_counter()
        response = await call_next(request)
        elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)
        self._metrics.record(response.status_code, elapsed_ms)
        response.headers["X-Request-ID"] = req_id
        response.headers["Server-Timing"] = f"app;dur={elapsed_ms}"
        log_event(
            _LOGGER,
            "http_request",
            req_id=req_id,
            path=request.url.path,
            status=response.status_code,
        )
        return response
