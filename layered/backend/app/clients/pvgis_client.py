import json
import math
from pathlib import Path
from typing import Dict, Tuple

import httpx

PVGIS_URL = "https://re.jrc.ec.europa.eu/api/v5_3/PVcalc"
DATA_DIR = Path(__file__).resolve().parents[3] / "data"

CACHE_FILES: Tuple[Tuple[float, float, str], ...] = (
    (37.9838, 23.7275, "pvgis_athens.json"),
    (44.4268, 26.1025, "pvgis_bucharest.json"),
    (40.6401, 22.9444, "pvgis_thessaloniki.json"),
)


class PVGISClientError(Exception):
    pass


class PVGISClient:
    def fetch_pv_calc(
        self,
        latitude: float,
        longitude: float,
        peak_power_kwp: float,
        tilt_angle: float,
        azimuth_angle: float,
        system_loss_pct: float,
    ) -> Dict:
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
            with httpx.Client(timeout=10.0) as client:
                response = client.get(PVGIS_URL, params=params)
                response.raise_for_status()
                return self._parse_payload(response.json())
        except Exception:
            cached = self._load_closest_cache(latitude, longitude, peak_power_kwp)
            if cached is not None:
                return cached
            raise PVGISClientError(
                "PVGIS API is unavailable and no local cache fallback was found."
            )

    def _parse_payload(self, data: Dict, scale_factor: float = 1.0) -> Dict:
        outputs = data.get("outputs", {})
        monthly_list = outputs.get("monthly", {}).get("fixed", [])
        totals = outputs.get("totals", {}).get("fixed", {})

        monthly_kwh = {
            str(entry["month"]): round(float(entry["E_m"]) * scale_factor, 2)
            for entry in monthly_list
        }
        annual_kwh = round(float(totals.get("E_y", 0.0)) * scale_factor, 2)
        avg_daily_irradiation = round(float(totals.get("H(i)_d", 0.0)), 2)

        return {
            "annual_kwh": annual_kwh,
            "monthly_kwh": monthly_kwh,
            "avg_daily_irradiation": avg_daily_irradiation,
        }

    def _load_closest_cache(
        self, latitude: float, longitude: float, peak_power_kwp: float
    ):
        best_file = None
        best_dist = float("inf")
        for ref_lat, ref_lon, filename in CACHE_FILES:
            path = DATA_DIR / filename
            if not path.exists():
                continue
            dist = math.hypot(latitude - ref_lat, longitude - ref_lon)
            if dist < best_dist:
                best_dist = dist
                best_file = path

        if best_file is None:
            return None

        with best_file.open("r", encoding="utf-8") as f:
            raw = json.load(f)

        ref_kwp = float(raw.get("inputs", {}).get("pv_module", {}).get("peak_power", 5.0))
        scale = (peak_power_kwp / ref_kwp) if ref_kwp > 0 else 1.0
        return self._parse_payload(raw, scale_factor=scale)
