from typing import Any, Dict, List, Tuple
from uuid import UUID
from sqlalchemy.orm import Session

from models.entities import (
    Location,
    ScenarioComparison,
    SolarSystem,
    WeatherAlert,
    YieldSimulation,
)
from models.external_apis import (
    fetch_open_meteo_forecast,
    fetch_pvgis_yield,
    resolve_location,
)


def _get_or_create_location(db: Session, loc_data: Dict[str, Any]) -> Location:
    lat, lon, city_name, country = resolve_location(
        loc_data.get("city_name"),
        loc_data.get("latitude"),
        loc_data.get("longitude"),
    )
    location = Location(
        city_name=city_name,
        country=country,
        latitude=lat,
        longitude=lon,
    )
    db.add(location)
    db.flush()
    return location


def run_simulation(db: Session, payload: Dict[str, Any]) -> Tuple[YieldSimulation, SolarSystem, Location]:
    """UC1: Create/save system, call PVGIS + Open-Meteo, persist simulation."""
    location = _get_or_create_location(db, payload["location"])

    system = SolarSystem(
        location_id=location.location_id,
        name=payload.get("system_name") or f"PV System ({location.city_name or 'Custom'})",
        peak_power_kwp=payload["peak_power_kwp"],
        tilt_angle=payload["tilt_angle"],
        azimuth_angle=payload["azimuth_angle"],
        system_loss_pct=payload["system_loss_pct"],
        is_saved=bool(payload.get("save_system", False)),
    )
    db.add(system)
    db.flush()

    pvgis = fetch_pvgis_yield(
        latitude=location.latitude,
        longitude=location.longitude,
        peak_power_kwp=system.peak_power_kwp,
        tilt_angle=system.tilt_angle,
        azimuth_angle=system.azimuth_angle,
        system_loss_pct=system.system_loss_pct,
    )
    forecast = fetch_open_meteo_forecast(
        latitude=location.latitude,
        longitude=location.longitude,
        peak_power_kwp=system.peak_power_kwp,
        system_loss_pct=system.system_loss_pct,
    )
    adjusted_7day_kwh = round(sum(day["estimated_kwh"] for day in forecast), 2)

    simulation = YieldSimulation(
        system_id=system.system_id,
        annual_kwh=pvgis["annual_kwh"],
        monthly_kwh=pvgis["monthly_kwh"],
        avg_daily_irradiation=pvgis["avg_daily_irradiation"],
        adjusted_7day_kwh=adjusted_7day_kwh,
        forecast=forecast,
    )
    db.add(simulation)
    db.commit()
    db.refresh(simulation)
    db.refresh(system)
    db.refresh(location)
    return simulation, system, location


def compare_scenarios(
    db: Session,
    scenario_a_payload: Dict[str, Any],
    scenario_b_payload: Dict[str, Any],
    tariff_eur_kwh: float = 0.22,
) -> Dict[str, Any]:
    """UC2: Run two simulations and persist side-by-side comparison."""
    sim_a, sys_a, loc_a = run_simulation(db, scenario_a_payload)
    sim_b, sys_b, loc_b = run_simulation(db, scenario_b_payload)

    kwh_diff = round(sim_b.annual_kwh - sim_a.annual_kwh, 2)
    pct_diff = round((kwh_diff / sim_a.annual_kwh) * 100.0, 2) if sim_a.annual_kwh > 0 else 0.0
    savings_diff = round(kwh_diff * tariff_eur_kwh, 2)

    if abs(kwh_diff) < 1e-6:
        recommended = "equal"
    elif kwh_diff > 0:
        recommended = "B"
    else:
        recommended = "A"

    comparison = ScenarioComparison(
        simulation_a_id=sim_a.simulation_id,
        simulation_b_id=sim_b.simulation_id,
        tariff_eur_kwh=tariff_eur_kwh,
        annual_kwh_diff=kwh_diff,
        annual_pct_diff=pct_diff,
        annual_savings_diff_eur=savings_diff,
        recommended_scenario=recommended,
    )
    db.add(comparison)
    db.commit()
    db.refresh(comparison)

    return {
        "comparison": comparison,
        "scenario_a": (sim_a, sys_a, loc_a),
        "scenario_b": (sim_b, sys_b, loc_b),
    }


def list_saved_systems(db: Session) -> List[SolarSystem]:
    """UC3: Return all saved solar systems."""
    return (
        db.query(SolarSystem)
        .filter(SolarSystem.is_saved.is_(True))
        .order_by(SolarSystem.created_at.desc())
        .all()
    )


def create_saved_system(db: Session, payload: Dict[str, Any]) -> SolarSystem:
    """UC3: Create and persist a saved solar system."""
    location = _get_or_create_location(db, payload["location"])
    system = SolarSystem(
        location_id=location.location_id,
        name=payload["name"],
        peak_power_kwp=payload["peak_power_kwp"],
        tilt_angle=payload["tilt_angle"],
        azimuth_angle=payload["azimuth_angle"],
        system_loss_pct=payload["system_loss_pct"],
        is_saved=True,
    )
    db.add(system)
    db.commit()
    db.refresh(system)
    return system


def update_saved_system(db: Session, system_id: UUID, payload: Dict[str, Any]) -> SolarSystem | None:
    """UC3: Update an existing saved solar system."""
    system = db.query(SolarSystem).filter(SolarSystem.system_id == system_id).first()
    if not system:
        return None

    location = _get_or_create_location(db, payload["location"])
    system.name = payload["name"]
    system.peak_power_kwp = payload["peak_power_kwp"]
    system.tilt_angle = payload["tilt_angle"]
    system.azimuth_angle = payload["azimuth_angle"]
    system.system_loss_pct = payload["system_loss_pct"]
    system.location_id = location.location_id
    system.is_saved = True

    db.commit()
    db.refresh(system)
    return system


def delete_saved_system(db: Session, system_id: UUID) -> bool:
    """UC3: Delete a saved solar system."""
    system = db.query(SolarSystem).filter(SolarSystem.system_id == system_id).first()
    if not system:
        return False
    db.delete(system)
    db.commit()
    return True


def evaluate_system_alerts(db: Session, system_id: UUID) -> Tuple[str, List[WeatherAlert]] | None:
    """UC3: Fetch 7-day forecast for a saved system and generate weather alerts."""
    system = db.query(SolarSystem).filter(SolarSystem.system_id == system_id).first()
    if not system:
        return None

    forecast = fetch_open_meteo_forecast(
        latitude=system.location.latitude,
        longitude=system.location.longitude,
        peak_power_kwp=system.peak_power_kwp,
        system_loss_pct=system.system_loss_pct,
    )

    # Mark previous alerts as inactive before creating fresh ones
    db.query(WeatherAlert).filter(
        WeatherAlert.system_id == system_id,
        WeatherAlert.is_active.is_(True),
    ).update({"is_active": False})

    new_alerts: List[WeatherAlert] = []
    max_severity = "normal"

    for day in forecast:
        date_str = day["forecast_date"]
        wind = day["wind_speed_kmh"]
        clouds = day["cloud_cover_pct"]
        code = day["weather_code"]

        if wind >= 60.0 or code in (95, 96, 99):
            max_severity = "critical"
            new_alerts.append(
                WeatherAlert(
                    system_id=system_id,
                    severity="high",
                    alert_type="STORM_OR_HIGH_WIND",
                    message=f"Severe weather on {date_str}: wind {wind} km/h (WMO code {code}). Inspect PV mounting.",
                    is_active=True,
                )
            )
        elif wind >= 40.0:
            if max_severity != "critical":
                max_severity = "warning"
            new_alerts.append(
                WeatherAlert(
                    system_id=system_id,
                    severity="medium",
                    alert_type="HIGH_WIND",
                    message=f"Strong wind expected on {date_str}: {wind} km/h.",
                    is_active=True,
                )
            )
        elif clouds >= 85.0:
            if max_severity == "normal":
                max_severity = "warning"
            new_alerts.append(
                WeatherAlert(
                    system_id=system_id,
                    severity="low",
                    alert_type="LOW_IRRADIANCE",
                    message=f"Heavy cloud cover ({clouds}%) on {date_str}; reduced solar yield expected.",
                    is_active=True,
                )
            )

    for alert in new_alerts:
        db.add(alert)
    db.commit()
    for alert in new_alerts:
        db.refresh(alert)

    return max_severity, new_alerts