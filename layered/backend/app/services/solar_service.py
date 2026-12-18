from datetime import datetime, timezone
from uuid import UUID

from app.clients.open_meteo_client import OpenMeteoClient, OpenMeteoClientError
from app.clients.pvgis_client import PVGISClient, PVGISClientError
from app.repositories.solar_repository import SolarRepository
from app.schemas import (
    ComparisonRequest,
    ComparisonResponse,
    LocationInput,
    LocationResponse,
    SimulationRequest,
    SimulationResponse,
    SolarSystemRequest,
    SolarSystemResponse,
    SystemAlertsResponse,
    WeatherAlertResponse,
    WeatherDay,
)


class NotFoundError(Exception):
    pass


class ExternalServiceError(Exception):
    pass


def _to_location_response(loc) -> LocationResponse:
    return LocationResponse(
        location_id=loc.location_id,
        city_name=loc.city_name,
        country=loc.country,
        latitude=loc.latitude,
        longitude=loc.longitude,
    )


def _to_system_response(sys_obj) -> SolarSystemResponse:
    return SolarSystemResponse(
        system_id=sys_obj.system_id,
        name=sys_obj.name,
        is_saved=sys_obj.is_saved,
        peak_power_kwp=sys_obj.peak_power_kwp,
        tilt_angle=sys_obj.tilt_angle,
        azimuth_angle=sys_obj.azimuth_angle,
        system_loss_pct=sys_obj.system_loss_pct,
        location=_to_location_response(sys_obj.location),
        created_at=sys_obj.created_at,
    )


class LocationResolver:
    def __init__(self, repo: SolarRepository, meteo_client: OpenMeteoClient):
        self.repo = repo
        self.meteo_client = meteo_client

    def resolve(self, loc_input: LocationInput):
        if loc_input.latitude is not None and loc_input.longitude is not None:
            return self.repo.get_or_create_location(
                latitude=loc_input.latitude,
                longitude=loc_input.longitude,
                city_name=loc_input.city_name,
            )
        try:
            geo = self.meteo_client.geocode_city(loc_input.city_name.strip())
        except OpenMeteoClientError as exc:
            raise ExternalServiceError(str(exc)) from exc
        if geo is None:
            raise NotFoundError(f"City '{loc_input.city_name}' not found.")
        return self.repo.get_or_create_location(
            latitude=geo["latitude"],
            longitude=geo["longitude"],
            city_name=geo["city_name"],
            country=geo["country"],
        )


class SimulationService:
    def __init__(
        self,
        repo: SolarRepository,
        pvgis_client: PVGISClient,
        meteo_client: OpenMeteoClient,
    ):
        self.repo = repo
        self.pvgis_client = pvgis_client
        self.meteo_client = meteo_client
        self.resolver = LocationResolver(repo, meteo_client)

    def run_simulation(self, req: SimulationRequest) -> SimulationResponse:
        loc = self.resolver.resolve(req.location)
        try:
            pvgis = self.pvgis_client.fetch_pv_calc(
                latitude=loc.latitude,
                longitude=loc.longitude,
                peak_power_kwp=req.peak_power_kwp,
                tilt_angle=req.tilt_angle,
                azimuth_angle=req.azimuth_angle,
                system_loss_pct=req.system_loss_pct,
            )
        except PVGISClientError as exc:
            raise ExternalServiceError(str(exc)) from exc

        try:
            raw_days = self.meteo_client.fetch_7day_forecast(loc.latitude, loc.longitude)
        except OpenMeteoClientError as exc:
            raise ExternalServiceError(str(exc)) from exc

        eff = 1.0 - (req.system_loss_pct / 100.0)
        forecast_models = []
        adjusted_total = 0.0
        for d in raw_days:
            est_kwh = round(d["shortwave_radiation"] * req.peak_power_kwp * eff, 2)
            adjusted_total += est_kwh
            forecast_models.append(WeatherDay(**d, estimated_kwh=est_kwh))

        adjusted_7day_kwh = round(adjusted_total, 2)
        sys_name = req.system_name or f"Simulation {loc.city_name or f'{loc.latitude},{loc.longitude}'}"
        system = self.repo.create_system(
            location_id=loc.location_id,
            name=sys_name,
            peak_power_kwp=req.peak_power_kwp,
            tilt_angle=req.tilt_angle,
            azimuth_angle=req.azimuth_angle,
            system_loss_pct=req.system_loss_pct,
            is_saved=req.save_system,
        )
        self.repo.save_forecasts(loc.location_id, raw_days)
        sim = self.repo.save_simulation(
            system_id=system.system_id,
            annual_kwh=pvgis["annual_kwh"],
            monthly_kwh=pvgis["monthly_kwh"],
            avg_daily_irradiation=pvgis["avg_daily_irradiation"],
            adjusted_7day_kwh=adjusted_7day_kwh,
        )

        return SimulationResponse(
            simulation_id=sim.simulation_id,
            system_id=system.system_id,
            location=_to_location_response(loc),
            annual_kwh=sim.annual_kwh,
            monthly_kwh=sim.monthly_kwh_json,
            avg_daily_irradiation=sim.avg_daily_irradiation,
            adjusted_7day_kwh=sim.adjusted_7day_kwh,
            forecast=forecast_models,
            simulated_at=sim.simulated_at,
        )


class ComparisonService:
    def __init__(self, repo: SolarRepository, sim_service: SimulationService):
        self.repo = repo
        self.sim_service = sim_service

    def compare(self, req: ComparisonRequest) -> ComparisonResponse:
        sim_a = self.sim_service.run_simulation(req.scenario_a)
        sim_b = self.sim_service.run_simulation(req.scenario_b)

        diff_kwh = round(sim_b.annual_kwh - sim_a.annual_kwh, 2)
        pct_diff = (
            round((diff_kwh / sim_a.annual_kwh) * 100.0, 2)
            if sim_a.annual_kwh > 0
            else 0.0
        )
        savings_diff = round(diff_kwh * req.tariff_eur_kwh, 2)
        if abs(diff_kwh) < 1e-6:
            recommended = "equal"
        elif diff_kwh > 0:
            recommended = "B"
        else:
            recommended = "A"

        comp = self.repo.save_comparison(
            simulation_a_id=sim_a.simulation_id,
            simulation_b_id=sim_b.simulation_id,
            tariff_eur_kwh=req.tariff_eur_kwh,
            annual_kwh_diff=diff_kwh,
            annual_pct_diff=pct_diff,
            annual_savings_diff_eur=savings_diff,
            recommended_scenario=recommended,
        )
        return ComparisonResponse(
            comparison_id=comp.comparison_id,
            scenario_a=sim_a,
            scenario_b=sim_b,
            tariff_eur_kwh=comp.tariff_eur_kwh,
            annual_kwh_diff=comp.annual_kwh_diff,
            annual_pct_diff=comp.annual_pct_diff,
            annual_savings_diff_eur=comp.annual_savings_diff_eur,
            recommended_scenario=comp.recommended_scenario,
            created_at=comp.created_at,
        )


class SystemService:
    def __init__(self, repo: SolarRepository, meteo_client: OpenMeteoClient):
        self.repo = repo
        self.resolver = LocationResolver(repo, meteo_client)

    def list_systems(self):
        return [_to_system_response(s) for s in self.repo.list_saved_systems()]

    def create_system(self, req: SolarSystemRequest) -> SolarSystemResponse:
        loc = self.resolver.resolve(req.location)
        sys_obj = self.repo.create_system(
            location_id=loc.location_id,
            name=req.name,
            peak_power_kwp=req.peak_power_kwp,
            tilt_angle=req.tilt_angle,
            azimuth_angle=req.azimuth_angle,
            system_loss_pct=req.system_loss_pct,
            is_saved=True,
        )
        sys_obj = self.repo.get_system_by_id(sys_obj.system_id)
        return _to_system_response(sys_obj)

    def update_system(self, system_id: UUID, req: SolarSystemRequest) -> SolarSystemResponse:
        sys_obj = self.repo.get_system_by_id(system_id)
        if not sys_obj:
            raise NotFoundError(f"Solar system '{system_id}' not found.")
        loc = self.resolver.resolve(req.location)
        updated = self.repo.update_system(
            system=sys_obj,
            location_id=loc.location_id,
            name=req.name,
            peak_power_kwp=req.peak_power_kwp,
            tilt_angle=req.tilt_angle,
            azimuth_angle=req.azimuth_angle,
            system_loss_pct=req.system_loss_pct,
        )
        return _to_system_response(updated)

    def delete_system(self, system_id: UUID) -> None:
        sys_obj = self.repo.get_system_by_id(system_id)
        if not sys_obj:
            raise NotFoundError(f"Solar system '{system_id}' not found.")
        self.repo.delete_system(sys_obj)


class AlertService:
    def __init__(self, repo: SolarRepository, meteo_client: OpenMeteoClient):
        self.repo = repo
        self.meteo_client = meteo_client

    def evaluate_weather_risks(self, system_id: UUID) -> SystemAlertsResponse:
        sys_obj = self.repo.get_system_by_id(system_id)
        if not sys_obj:
            raise NotFoundError(f"Solar system '{system_id}' not found.")
        try:
            days = self.meteo_client.fetch_7day_forecast(
                sys_obj.location.latitude, sys_obj.location.longitude
            )
        except OpenMeteoClientError as exc:
            raise ExternalServiceError(str(exc)) from exc

        alerts_data = []
        has_high = False
        has_medium = False
        for d in days:
            date_str = d["forecast_date"].isoformat()
            if d["wind_speed_kmh"] > 60:
                has_high = True
                alerts_data.append(
                    {
                        "severity": "high",
                        "alert_type": "HIGH_WIND",
                        "message": f"Strong wind forecast on {date_str}: {d['wind_speed_kmh']} km/h.",
                    }
                )
            if d["weather_code"] >= 95:
                has_high = True
                alerts_data.append(
                    {
                        "severity": "high",
                        "alert_type": "THUNDERSTORM",
                        "message": f"Thunderstorm risk on {date_str} (WMO code {d['weather_code']}).",
                    }
                )
            if d["cloud_cover_pct"] > 85:
                has_medium = True
                alerts_data.append(
                    {
                        "severity": "medium",
                        "alert_type": "HEAVY_CLOUD",
                        "message": f"Heavy cloud cover on {date_str}: {d['cloud_cover_pct']}%.",
                    }
                )

        saved = self.repo.replace_alerts(system_id, alerts_data)
        status = "critical" if has_high else ("warning" if has_medium else "normal")
        return SystemAlertsResponse(
            system_id=system_id,
            weather_status=status,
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
                for a in saved
            ],
        )
