"""City baseline air quality and 24-hour thermal inversion curve endpoint."""

from __future__ import annotations

from fastapi import APIRouter

from src.config.cities import CITIES
from src.domain.aqi_bands import classify_aqi
from src.domain.models import CityCode, MicroZone
from src.domain.responses import AirQualityResponse, SmogPoint
from src.domain.smog_curve import build_24h_curve, compute_adjusted_metrics

router = APIRouter(prefix="/api", tags=["air-quality"])


@router.get("/air-quality", response_model=AirQualityResponse)
def get_air_quality(
    city: CityCode = "delhi",
    micro_zone: MicroZone = "residential",
) -> AirQualityResponse:
    """Return adjusted AQI, PM2.5, ventilation window, and 24h inversion curve."""
    profile = CITIES[city]
    aqi, pm25 = compute_adjusted_metrics(city, micro_zone)
    band = classify_aqi(aqi)
    curve = [SmogPoint(hour=int(pt["hour"]), label=str(pt["label"]), pm25=float(pt["pm25"])) for pt in build_24h_curve(pm25)]
    return AirQualityResponse(
        city=profile.code,
        name_en=profile.name_en,
        name_hi=profile.name_hi,
        adjusted_aqi=aqi,
        band_code=band.code,
        band_en=band.label_en,
        band_hi=band.label_hi,
        baseline_pm25=pm25,
        ventilation_window=profile.ventilation_window,
        curve_24h=curve,
    )
