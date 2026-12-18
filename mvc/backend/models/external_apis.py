from typing import Any, Dict, List, Optional, Tuple
import httpx


class ExternalAPIError(Exception):
    """Raised when PVGIS or Open-Meteo is unavailable or times out."""


class CityNotFoundError(Exception):
    """Raised when Open-Meteo Geocoding cannot resolve a city name."""


OPEN_METEO_GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
OPEN_METEO_FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
PVGIS_CALC_URL = "https://re.jrc.ec.europa.eu/api/v5_2/PVcalc"


def resolve_location(
    city_name: Optional[str],
    latitude: Optional[float],
    longitude: Optional[float],
) -> Tuple[float, float, Optional[str], Optional[str]]:
    """Resolve coordinates via Open-Meteo Geocoding if only city_name is provided."""
    if latitude is not None and longitude is not None:
        return float(latitude), float(longitude), city_name, None

    if not city_name or not city_name.strip():
        raise ValueError("Provide either city_name or both latitude and longitude.")

    try:
        resp = httpx.get(
            OPEN_METEO_GEOCODE_URL,
            params={"name": city_name.strip(), "count": 1, "language": "en", "format": "json"},
            timeout=10.0,
        )
        resp.raise_for_status()
        data = resp.json()
    except httpx.HTTPError as exc:
        raise ExternalAPIError(f"Open-Meteo Geocoding unavailable: {exc}") from exc

    results = data.get("results") or []
    if not results:
        raise CityNotFoundError(f"City '{city_name}' not found.")

    top = results[0]
    return (
        float(top["latitude"]),
        float(top["longitude"]),
        top.get("name", city_name),
        top.get("country"),
    )


def fetch_pvgis_yield(
    latitude: float,
    longitude: float,
    peak_power_kwp: float,
    tilt_angle: float,
    azimuth_angle: float,
    system_loss_pct: float,
) -> Dict[str, Any]:
    """Fetch annual/monthly PV energy output from EU JRC PVGIS API."""
    params = {
        "lat": latitude,
        "lon": longitude,
        "peakpower": peak_power_kwp,
        "loss": system_loss_pct,
        "angle": tilt_angle,
        "aspect": azimuth_angle,
        "outputformat": "json",
    }
    try:
        resp = httpx.get(PVGIS_CALC_URL, params=params, timeout=15.0)
        resp.raise_for_status()
        data = resp.json()
    except httpx.HTTPError as exc:
        raise ExternalAPIError(f"PVGIS API unavailable: {exc}") from exc

    outputs = data.get("outputs", {})
    totals = outputs.get("totals", {}).get("fixed", {})
    monthly_raw = outputs.get("monthly", {}).get("fixed", [])

    month_names = [
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
    ]
    monthly_kwh: Dict[str, float] = {}
    for entry in monthly_raw:
        m_idx = int(entry.get("month", 1)) - 1
        label = month_names[m_idx] if 0 <= m_idx < 12 else str(entry.get("month"))
        monthly_kwh[label] = round(float(entry.get("E_m", 0.0)), 2)

    annual_kwh = round(float(totals.get("E_y", sum(monthly_kwh.values()))), 2)
    avg_daily_irradiation = round(float(totals.get("H(i)_d", 0.0)), 2)

    return {
        "annual_kwh": annual_kwh,
        "monthly_kwh": monthly_kwh,
        "avg_daily_irradiation": avg_daily_irradiation,
    }


def fetch_open_meteo_forecast(
    latitude: float,
    longitude: float,
    peak_power_kwp: float,
    system_loss_pct: float,
) -> List[Dict[str, Any]]:
    """Fetch 7-day weather forecast from Open-Meteo and estimate daily kWh."""
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "weather_code,shortwave_radiation_sum,wind_speed_10m_max,cloud_cover_mean",
        "timezone": "auto",
        "forecast_days": 7,
    }
    try:
        resp = httpx.get(OPEN_METEO_FORECAST_URL, params=params, timeout=10.0)
        resp.raise_for_status()
        data = resp.json()
    except httpx.HTTPError as exc:
        raise ExternalAPIError(f"Open-Meteo Forecast API unavailable: {exc}") from exc

    daily = data.get("daily", {})
    dates = daily.get("time", [])
    codes = daily.get("weather_code", [])
    radiations = daily.get("shortwave_radiation_sum", [])
    winds = daily.get("wind_speed_10m_max", [])
    clouds = daily.get("cloud_cover_mean", [])

    efficiency_factor = max(0.0, 1.0 - (system_loss_pct / 100.0))
    forecast_days: List[Dict[str, Any]] = []

    for i in range(len(dates)):
        rad_mj = float(radiations[i]) if i < len(radiations) and radiations[i] is not None else 0.0
        rad_kwh_m2 = rad_mj / 3.6  # Convert MJ/m² to kWh/m²
        est_kwh = round(rad_kwh_m2 * peak_power_kwp * efficiency_factor, 2)

        forecast_days.append(
            {
                "forecast_date": dates[i],
                "cloud_cover_pct": round(float(clouds[i]) if i < len(clouds) and clouds[i] is not None else 0.0, 1),
                "wind_speed_kmh": round(float(winds[i]) if i < len(winds) and winds[i] is not None else 0.0, 1),
                "shortwave_radiation": round(rad_mj, 2),
                "weather_code": int(codes[i]) if i < len(codes) and codes[i] is not None else 0,
                "estimated_kwh": est_kwh,
            }
        )

    return forecast_days