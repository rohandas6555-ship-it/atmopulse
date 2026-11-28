"""Strict typed response contracts for exposure, impact, and action-plan endpoints."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class CommuteModeExposure(BaseModel):
    """Estimated round-trip inhaled PM2.5 dose for a transit mode."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    mode: str
    label_en: str
    label_hi: str
    duration_min: int
    inhaled_pm25_ug: float


class RoomCADRResponse(BaseModel):
    """Recommended purifier CADR and DIY box-fan unit sizing."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    room_volume_m3: float
    target_ach: float
    recommended_cadr_m3h: int
    diy_box_fan_units: int


class ExposureResponse(BaseModel):
    """Combined commute exposure ranking and bedroom CADR recommendation."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    baseline_pm25: float
    commute_modes: list[CommuteModeExposure]
    cadr: RoomCADRResponse


class ImpactResponse(BaseModel):
    """Weekly/annual CO2 savings and compounded PM2.5 reduction."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    active_swaps: int
    weekly_co2_kg: float
    annual_co2_kg: float
    pm25_reduction_pct: float


class RoutineItem(BaseModel):
    """Time-slotted daily low-exposure routine."""

    model_config = ConfigDict(frozen=True)

    slot: str
    action: str


class IAQHackItem(BaseModel):
    """Budget-tiered indoor air quality action."""

    model_config = ConfigDict(frozen=True)

    tier: str
    tip: str


class LifestyleSwapItem(BaseModel):
    """Sustainable daily swap and quantified benefit."""

    model_config = ConfigDict(frozen=True)

    swap: str
    benefit: str


class ActionPlanResponse(BaseModel):
    """Structured bilingual AI or offline-fallback smog action plan."""

    model_config = ConfigDict(frozen=True)

    source: str
    risk_summary: str
    routines: list[RoutineItem]
    iaq_hacks: list[IAQHackItem]
    lifestyle_swaps: list[LifestyleSwapItem]
    guard_flagged: bool
    cached: bool
