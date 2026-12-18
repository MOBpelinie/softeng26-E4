from datetime import date, datetime
from typing import Dict, List, Literal, Optional
from uuid import UUID

from pydantic import BaseModel, Field, model_validator


class LocationInput(BaseModel):
    city_name: Optional[str] = None
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)

    @model_validator(mode="after")
    def validate_location(self):
        has_city = bool(self.city_name and self.city_name.strip())
        has_coords = self.latitude is not None and self.longitude is not None
        if not has_city and not has_coords:
            raise ValueError("Provide either city_name or both latitude and longitude.")
        return self


class LocationResponse(BaseModel):
    location_id: UUID
    city_name: Optional[str] = None
    country: Optional[str] = None
    latitude: float
    longitude: float


class PVParameters(BaseModel):
    peak_power_kwp: float = Field(..., gt=0)
    tilt_angle: float = Field(..., ge=0, le=90)
    azimuth_angle: float = Field(..., ge=-180, le=180)
    system_loss_pct: float = Field(..., ge=0, le=50)


class SimulationRequest(PVParameters):
    location: LocationInput
    system_name: Optional[str] = None
    save_system: bool = False


class WeatherDay(BaseModel):
    forecast_date: date
    cloud_cover_pct: float
    wind_speed_kmh: float
    shortwave_radiation: float
    weather_code: int
    estimated_kwh: float


class SimulationResponse(BaseModel):
    simulation_id: UUID
    system_id: UUID
    location: LocationResponse
    annual_kwh: float
    monthly_kwh: Dict[str, float]
    avg_daily_irradiation: float
    adjusted_7day_kwh: float
    forecast: List[WeatherDay]
    simulated_at: datetime


class ComparisonRequest(BaseModel):
    scenario_a: SimulationRequest
    scenario_b: SimulationRequest
    tariff_eur_kwh: float = Field(default=0.22, ge=0)


class ComparisonResponse(BaseModel):
    comparison_id: UUID
    scenario_a: SimulationResponse
    scenario_b: SimulationResponse
    tariff_eur_kwh: float
    annual_kwh_diff: float
    annual_pct_diff: float
    annual_savings_diff_eur: float
    recommended_scenario: Literal["A", "B", "equal"]
    created_at: datetime


class SolarSystemRequest(PVParameters):
    name: str = Field(..., min_length=1, max_length=120)
    location: LocationInput


class SolarSystemResponse(PVParameters):
    system_id: UUID
    name: str
    is_saved: bool
    location: LocationResponse
    created_at: datetime


class WeatherAlertResponse(BaseModel):
    alert_id: UUID
    system_id: UUID
    severity: Literal["low", "medium", "high"]
    alert_type: str
    message: str
    triggered_at: datetime
    is_active: bool


class SystemAlertsResponse(BaseModel):
    system_id: UUID
    weather_status: Literal["normal", "warning", "critical"]
    active_alerts: List[WeatherAlertResponse]
