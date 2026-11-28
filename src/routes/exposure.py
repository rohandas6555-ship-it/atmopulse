"""Commute dose, room CADR, and direct impact simulator endpoints."""

from __future__ import annotations

from fastapi import APIRouter

from src.domain.cadr import calculate_room_cadr
from src.domain.commute import compare_commute_modes
from src.domain.impact import simulate_impact
from src.domain.models import ExposureRequest, ImpactRequest
from src.domain.responses import (
    CommuteModeExposure,
    ExposureResponse,
    ImpactResponse,
    RoomCADRResponse,
)
from src.domain.smog_curve import compute_adjusted_metrics

router = APIRouter(prefix="/api", tags=["exposure"])


@router.post("/exposure", response_model=ExposureResponse)
def compute_exposure(req: ExposureRequest) -> ExposureResponse:
    """Return ranked commute doses and bedroom CADR recommendation."""
    _, pm25 = compute_adjusted_metrics(req.city, req.micro_zone)
    modes = [
        CommuteModeExposure(
            mode=str(row["mode"]),
            label_en=str(row["label_en"]),
            label_hi=str(row["label_hi"]),
            duration_min=int(row["duration_min"]),
            inhaled_pm25_ug=float(row["inhaled_pm25_ug"]),
        )
        for row in compare_commute_modes(pm25, req.commute_km)
    ]
    cadr_raw = calculate_room_cadr(req.room_sqft, req.ceiling_ft)
    cadr = RoomCADRResponse(
        room_volume_m3=float(cadr_raw["room_volume_m3"]),
        target_ach=float(cadr_raw["target_ach"]),
        recommended_cadr_m3h=int(cadr_raw["recommended_cadr_m3h"]),
        diy_box_fan_units=int(cadr_raw["diy_box_fan_units"]),
    )
    return ExposureResponse(baseline_pm25=pm25, commute_modes=modes, cadr=cadr)


@router.post("/impact", response_model=ImpactResponse)
def compute_impact(req: ImpactRequest) -> ImpactResponse:
    """Simulate weekly/annual CO2 savings and compounded PM2.5 reduction."""
    raw = simulate_impact(req.swaps)
    return ImpactResponse(
        active_swaps=int(raw["active_swaps"]),
        weekly_co2_kg=float(raw["weekly_co2_kg"]),
        annual_co2_kg=float(raw["annual_co2_kg"]),
        pm25_reduction_pct=float(raw["pm25_reduction_pct"]),
    )
