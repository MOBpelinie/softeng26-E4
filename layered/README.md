# Layered Implementation (`layered/`)

Implementare Layered (Presentation → Business → Data) pentru *Solar & Green Energy Estimator*, aliniată la `documentation/apis/openapi.yaml`.

## Pornire backend (în Codespaces)
```bash
export DATABASE_URL="${DATABASE_URL/postgresql:\/\//postgresql+psycopg2:\/\/}"
cd /workspaces/softeng26-E4/layered/backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
python /workspaces/softeng26-E4/layered/cli/solar_cli.py health
python /workspaces/softeng26-E4/layered/cli/solar_cli.py simulate --city "Athens" --kwp 5.0
python /workspaces/softeng26-E4/layered/cli/solar_cli.py systems
cd /workspaces/softeng26-E4/layered/backend
pytest -q
cd /workspaces/softeng26-E4
mkdir -p layered/backend/tests
touch layered/backend/tests/__init__.py

cat << 'EOF' > layered/backend/tests/test_api.py
from datetime import date
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.clients.open_meteo_client import OpenMeteoClient
from app.clients.pvgis_client import PVGISClient
from app.database import Base, get_db
from app.main import app
from app.routers import api as api_router

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


class FakePVGISClient(PVGISClient):
    def fetch_pv_calc(self, **kwargs):
        return {
            "annual_kwh": 7250.0,
            "monthly_kwh": {str(m): 600.0 for m in range(1, 13)},
            "avg_daily_irradiation": 5.1,
        }


class FakeOpenMeteoClient(OpenMeteoClient):
    def geocode_city(self, city_name: str):
        return {
            "city_name": city_name,
            "country": "Greece",
            "latitude": 37.9838,
            "longitude": 23.7275,
        }

    def fetch_7day_forecast(self, latitude: float, longitude: float):
        return [
            {
                "forecast_date": date(2026, 12, 19 + i),
                "cloud_cover_pct": 25.0,
                "wind_speed_kmh": 15.0,
                "shortwave_radiation": 4.2,
                "weather_code": 1,
            }
            for i in range(7)
        ]


app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[api_router._get_repo] = lambda: api_router.SolarRepository(
    TestingSessionLocal()
)


def test_health_endpoint(monkeypatch):
    monkeypatch.setattr(api_router, "check_db_connection", lambda: True)
    client = TestClient(app)
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["architecture"] == "layered"


def test_simulation_comparison_and_systems_flow(monkeypatch):
    monkeypatch.setattr(api_router, "PVGISClient", FakePVGISClient)
    monkeypatch.setattr(api_router, "OpenMeteoClient", FakeOpenMeteoClient)
    client = TestClient(app)

    sim_resp = client.post(
        "/api/simulations",
        json={
            "location": {"city_name": "Athens"},
            "peak_power_kwp": 5.0,
            "tilt_angle": 30.0,
            "azimuth_angle": 0.0,
            "system_loss_pct": 14.0,
            "save_system": False,
        },
    )
    assert sim_resp.status_code == 201
    assert sim_resp.json()["annual_kwh"] == 7250.0
    assert len(sim_resp.json()["forecast"]) == 7

    sys_resp = client.post(
        "/api/systems",
        json={
            "name": "Test Roof",
            "location": {"city_name": "Athens"},
            "peak_power_kwp": 5.0,
            "tilt_angle": 30.0,
            "azimuth_angle": 0.0,
            "system_loss_pct": 14.0,
        },
    )
    assert sys_resp.status_code == 201
    system_id = sys_resp.json()["system_id"]

    list_resp = client.get("/api/systems")
    assert list_resp.status_code == 200
    assert any(s["system_id"] == system_id for s in list_resp.json())

    alerts_resp = client.get(f"/api/systems/{system_id}/alerts")
    assert alerts_resp.status_code == 200
    assert alerts_resp.json()["weather_status"] == "normal"

    del_resp = client.delete(f"/api/systems/{system_id}")
    assert del_resp.status_code == 204
