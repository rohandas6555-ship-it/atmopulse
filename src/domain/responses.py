"""Strict typed API response contracts."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class MetricsResponse(BaseModel):
    """Operational request telemetry snapshot."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    total_requests: int
    total_errors: int
    avg_latency_ms: float


class PlanHistoryItem(BaseModel):
    """Anonymized persisted action-plan audit record."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: int
    city: str
    micro_zone: str
    language: str
    source: str
    guard_flagged: bool
    created_at: str


class HistoryResponse(BaseModel):
    """Paginated response wrapper for persisted plan history."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    count: int
    items: list[PlanHistoryItem]
