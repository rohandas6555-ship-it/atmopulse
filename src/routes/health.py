"""Health and readiness endpoint."""

from __future__ import annotations

from fastapi import APIRouter

from src.domain.responses import HealthResponse

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """Return service liveness status."""
    return HealthResponse(status="ok", service="atmopulse", version="4.1.0")
