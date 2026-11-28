"""Strict typed API response contracts for core AtmoPulse endpoints."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from src.domain.plan_responses import (
    ActionPlanResponse,
    CommuteModeExposure,
    ExposureResponse,
    IAQHackItem,
    ImpactResponse,
    LifestyleSwapItem,
    RoomCADRResponse,
    RoutineItem,
)

__all__ = [
    "ActionPlanResponse",
    "AirQualityResponse",
    "CommuteModeExposure",
    "ExposureResponse",
    "HealthResponse",
    "HistoryResponse",
    "IAQHackItem",
    "ImpactResponse",
    "LifestyleSwapItem",
    "MetricsResponse",
    "PlanHistoryItem",
    "RoomCADRResponse",
    "RoutineItem",
    "SmogPoint",
]


class HealthResponse(BaseModel):
    """Service liveness response."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    status: str
    service: str
    version: str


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


class SmogPoint(BaseModel):
    """Single hourly point on the 24-hour thermal inversion curve."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    hour: int
    label: str
    pm25: float


class AirQualityResponse(BaseModel):
    """Adjusted city air quality, ventilation window, and 24h curve."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    city: str
    name_en: str
    name_hi: str
    adjusted_aqi: int
    band_code: str
    band_en: str
    band_hi: str
    baseline_pm25: float
    ventilation_window: str
    curve_24h: list[SmogPoint]
