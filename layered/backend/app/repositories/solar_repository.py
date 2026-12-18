from typing import Dict, List, Optional
from uuid import UUID

from sqlalchemy.orm import Session, joinedload

from app.models import (
    Location,
    ScenarioComparison,
    SolarSystem,
    WeatherAlert,
    WeatherForecast,
    YieldSimulation,
)


class SolarRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_or_create_location(
        self,
        latitude: float,
        longitude: float,
        city_name: Optional[str] = None,
        country: Optional[str] = None,
    ) -> Location:
        lat_r = round(latitude, 4)
        lon_r = round(longitude, 4)
        existing = (
            self.db.query(Location)
            .filter(Location.latitude == lat_r, Location.longitude == lon_r)
            .first()
        )
        if existing:
            if city_name and not existing.city_name:
                existing.city_name = city_name
            if country and not existing.country:
                existing.country = country
            self.db.commit()
            self.db.refresh(existing)
            return existing

        loc = Location(
            city_name=city_name,
            country=country,
            latitude=lat_r,
            longitude=lon_r,
        )
        self.db.add(loc)
        self.db.commit()
        self.db.refresh(loc)
        return loc

    def create_system(
        self,
        location_id: UUID,
        name: str,
        peak_power_kwp: float,
        tilt_angle: float,
        azimuth_angle: float,
        system_loss_pct: float,
        is_saved: bool = False,
    ) -> SolarSystem:
        system = SolarSystem(
            location_id=location_id,
            name=name,
            peak_power_kwp=peak_power_kwp,
            tilt_angle=tilt_angle,
            azimuth_angle=azimuth_angle,
            system_loss_pct=system_loss_pct,
            is_saved=is_saved,
        )
        self.db.add(system)
        self.db.commit()
        self.db.refresh(system)
        return system

    def list_saved_systems(self) -> List[SolarSystem]:
        return (
            self.db.query(SolarSystem)
            .options(joinedload(SolarSystem.location))
            .filter(SolarSystem.is_saved.is_(True))
            .order_by(SolarSystem.created_at.desc())
            .all()
        )

    def get_system_by_id(self, system_id: UUID) -> Optional[SolarSystem]:
        return (
            self.db.query(SolarSystem)
            .options(joinedload(SolarSystem.location))
            .filter(SolarSystem.system_id == system_id)
            .first()
        )

    def update_system(
        self,
        system: SolarSystem,
        location_id: UUID,
        name: str,
        peak_power_kwp: float,
        tilt_angle: float,
        azimuth_angle: float,
        system_loss_pct: float,
    ) -> SolarSystem:
        system.location_id = location_id
        system.name = name
        system.peak_power_kwp = peak_power_kwp
        system.tilt_angle = tilt_angle
        system.azimuth_angle = azimuth_angle
        system.system_loss_pct = system_loss_pct
        self.db.commit()
        self.db.refresh(system)
        return self.get_system_by_id(system.system_id)

    def delete_system(self, system: SolarSystem) -> None:
        self.db.delete(system)
        self.db.commit()

    def save_simulation(
        self,
        system_id: UUID,
        annual_kwh: float,
        monthly_kwh: Dict[str, float],
        avg_daily_irradiation: float,
        adjusted_7day_kwh: float,
    ) -> YieldSimulation:
        sim = YieldSimulation(
            system_id=system_id,
            annual_kwh=annual_kwh,
            monthly_kwh_json=monthly_kwh,
            avg_daily_irradiation=avg_daily_irradiation,
            adjusted_7day_kwh=adjusted_7day_kwh,
        )
        self.db.add(sim)
        self.db.commit()
        self.db.refresh(sim)
        return sim

    def save_forecasts(self, location_id: UUID, days: List[Dict]) -> None:
        self.db.query(WeatherForecast).filter(
            WeatherForecast.location_id == location_id
        ).delete()
        for day in days:
            self.db.add(
                WeatherForecast(
                    location_id=location_id,
                    forecast_date=day["forecast_date"],
                    cloud_cover_pct=day["cloud_cover_pct"],
                    wind_speed_kmh=day["wind_speed_kmh"],
                    shortwave_radiation=day["shortwave_radiation"],
                    weather_code=day["weather_code"],
                )
            )
        self.db.commit()

    def replace_alerts(self, system_id: UUID, alerts_data: List[Dict]) -> List[WeatherAlert]:
        self.db.query(WeatherAlert).filter(
            WeatherAlert.system_id == system_id, WeatherAlert.is_active.is_(True)
        ).update({"is_active": False})
        created: List[WeatherAlert] = []
        for item in alerts_data:
            alert = WeatherAlert(
                system_id=system_id,
                severity=item["severity"],
                alert_type=item["alert_type"],
                message=item["message"],
                is_active=True,
            )
            self.db.add(alert)
            created.append(alert)
        self.db.commit()
        for alert in created:
            self.db.refresh(alert)
        return created

    def save_comparison(
        self,
        simulation_a_id: UUID,
        simulation_b_id: UUID,
        tariff_eur_kwh: float,
        annual_kwh_diff: float,
        annual_pct_diff: float,
        annual_savings_diff_eur: float,
        recommended_scenario: str,
    ) -> ScenarioComparison:
        comp = ScenarioComparison(
            simulation_a_id=simulation_a_id,
            simulation_b_id=simulation_b_id,
            tariff_eur_kwh=tariff_eur_kwh,
            annual_kwh_diff=annual_kwh_diff,
            annual_pct_diff=annual_pct_diff,
            annual_savings_diff_eur=annual_savings_diff_eur,
            recommended_scenario=recommended_scenario,
        )
        self.db.add(comp)
        self.db.commit()
        self.db.refresh(comp)
        return comp
