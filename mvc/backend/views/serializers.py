from datetime import datetime
from typing import Dict, List, Literal, Optional
from uuid import UUID
from pydantic import BaseModel, Field

from models.entities import (
    Location,
    ScenarioComparison,
    SolarSystem,
    WeatherAlert,
    YieldSimulation,
)


# --- Request Schemas ---

class LocationInput(BaseModel):
    city_name: Optional[str] = None
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)


class PVParameters(BaseModel):
    peak_power_kwp: float = Field(..., gt=0)
    tilt_angle: float = Field(..., ge=0, le=90)
    azimuth_angle: float = Field(..., ge=-180, le=180)
    system_loss_pct: float = Field(..., ge=0, le=50)


class SimulationRequest(PVParameters):
    location: LocationInput
    system_name: Optional[str] = None
    save_system: bool = False


class ComparisonRequest(BaseModel):
    scenario_a: SimulationRequest
    scenario_b: SimulationRequest
    tariff_eur_kwh: float = Field(default=0.22, ge=0)


class SolarSystemRequest(PVParameters):
    name: str = Field(..., min_length=1, max_length=120)
    location: LocationInput


# --- Response Schemas ---

class LocationResponse(BaseModel):
    location_id: UUID
    city_name: Optional[str] = None
    country: Optional[str] = None
    latitude: float
    longitude: float


class WeatherDay(BaseModel):
    forecast_date: str
    cloud_cover_pct: float
    wind_speed_kmh: float
    shortwave_radiation: float
    weather_code: int
    estimated_kwh: Optional[float] = None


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


# --- View Formatting Helpers (Controller -> View) ---

def format_health(db_ok: bool) -> Dict[str, str]:
    return {
        "status": "ok" if db_ok else "degraded",
        "architecture": "mvc",
        "database": "connected" if db_ok else "disconnected",
    }


def format_location(loc: Location) -> LocationResponse:
    return LocationResponse(
        location_id=loc.location_id,
        city_name=loc.city_name,
        country=loc.country,
        latitude=loc.latitude,
        longitude=loc.longitude,
    )


def format_simulation(
    sim: YieldSimulation, system: SolarSystem, loc: Location
) -> SimulationResponse:
    return SimulationResponse(
        simulation_id=sim.simulation_id,
        system_id=system.system_id,
        location=format_location(loc),
        annual_kwh=sim.annual_kwh,
        monthly_kwh=sim.monthly_kwh,
        avg_daily_irradiation=sim.avg_daily_irradiation,
        adjusted_7day_kwh=sim.adjusted_7day_kwh,
        forecast=[WeatherDay(**day) for day in sim.forecast],
        simulated_at=sim.simulated_at,
    )


def format_comparison(
    comp: ScenarioComparison,
    scenario_a_tuple,
    scenario_b_tuple,
) -> ComparisonResponse:
    return ComparisonResponse(
        comparison_id=comp.comparison_id,
        scenario_a=format_simulation(*scenario_a_tuple),
        scenario_b=format_simulation(*scenario_b_tuple),
        tariff_eur_kwh=comp.tariff_eur_kwh,
        annual_kwh_diff=comp.annual_kwh_diff,
        annual_pct_diff=comp.annual_pct_diff,
        annual_savings_diff_eur=comp.annual_savings_diff_eur,
        recommended_scenario=comp.recommended_scenario,
        created_at=comp.created_at,
    )


def format_system(system: SolarSystem) -> SolarSystemResponse:
    return SolarSystemResponse(
        system_id=system.system_id,
        name=system.name,
        peak_power_kwp=system.peak_power_kwp,
        tilt_angle=system.tilt_angle,
        azimuth_angle=system.azimuth_angle,
        system_loss_pct=system.system_loss_pct,
        is_saved=system.is_saved,
        location=format_location(system.location),
        created_at=system.created_at,
    )


def format_alerts(
    system_id: UUID, status_label: str, alerts: List[WeatherAlert]
) -> SystemAlertsResponse:
    return SystemAlertsResponse(
        system_id=system_id,
        weather_status=status_label,
        active_alerts=[
            WeatherAlertResponse(
                alert_id=a.alert_id,
                system_id=a.system_id,
                severity=a.severity,
                alert_type=a.alert_type,
                message=a.message,
                triggered_at=a.triggered_at,
                is_active=a.is_active,
            )
            for a in alerts
        ],
    )