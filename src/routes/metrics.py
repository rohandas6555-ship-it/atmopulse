"""Operational telemetry route using FastAPI dependency injection."""

from __future__ import annotations

from typing import Annotated, cast

from fastapi import APIRouter, Depends, Request

from src.domain.responses import MetricsResponse
from src.middleware.request_context import TelemetryStore

router = APIRouter(prefix="/api", tags=["observability"])


def get_metrics_store(request: Request) -> TelemetryStore:
    """Resolve the application-scoped TelemetryStore."""
    return cast(TelemetryStore, request.app.state.metrics)


@router.get("/metrics", response_model=MetricsResponse)
def get_metrics(
    store: Annotated[TelemetryStore, Depends(get_metrics_store)],
) -> MetricsResponse:
    """Return operational request count, error count, and average latency."""
    return store.snapshot()
