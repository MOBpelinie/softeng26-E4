from datetime import date
from typing import Dict, List, Optional

import httpx

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


class OpenMeteoClientError(Exception):
    pass


class OpenMeteoClient:
    def geocode_city(self, city_name: str) -> Optional[Dict]:
        params = {"name": city_name, "count": 1, "language": "en", "format": "json"}
        try:
            with httpx.Client(timeout=8.0) as client:
                response = client.get(GEOCODING_URL, params=params)
                response.raise_for_status()
                results = response.json().get("results") or []
                if not results:
                    return None
                top = results[0]
                return {
                    "city_name": top.get("name", city_name),
                    "country": top.get("country"),
                    "latitude": float(top["latitude"]),
                    "longitude": float(top["longitude"]),
                }
        except Exception as exc:
            raise OpenMeteoClientError(f"Open-Meteo Geocoding failed: {exc}") from exc

    def fetch_7day_forecast(self, latitude: float, longitude: float) -> List[Dict]:
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "daily": (
                "weather_code,cloud_cover_mean,wind_speed_10m_max,"
                "shortwave_radiation_sum"
            ),
            "forecast_days": 7,
            "timezone": "auto",
        }
        try:
            with httpx.Client(timeout=8.0) as client:
                response = client.get(FORECAST_URL, params=params)
                response.raise_for_status()
                daily = response.json().get("daily", {})
        except Exception as exc:
            raise OpenMeteoClientError(f"Open-Meteo Forecast failed: {exc}") from exc

        dates = daily.get("time", [])
        clouds = daily.get("cloud_cover_mean", [])
        winds = daily.get("wind_speed_10m_max", [])
        radiations = daily.get("shortwave_radiation_sum", [])
        codes = daily.get("weather_code", [])

        forecast_days: List[Dict] = []
        for i, day_str in enumerate(dates):
            rad_mj = float(radiations[i] if i < len(radiations) and radiations[i] is not None else 0.0)
            rad_kwh = round(rad_mj / 3.6, 2)
            forecast_days.append(
                {
                    "forecast_date": date.fromisoformat(day_str),
                    "cloud_cover_pct": float(clouds[i] if i < len(clouds) and clouds[i] is not None else 0.0),
                    "wind_speed_kmh": float(winds[i] if i < len(winds) and winds[i] is not None else 0.0),
                    "shortwave_radiation": rad_kwh,
                    "weather_code": int(codes[i] if i < len(codes) and codes[i] is not None else 0),
                }
            )
        return forecast_days
