import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import relationship

from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class Location(Base):
    __tablename__ = "locations"
    __table_args__ = (
        UniqueConstraint("latitude", "longitude", name="uq_location_coords"),
    )

    location_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    city_name = Column(String(120), nullable=True)
    country = Column(String(100), nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)

    systems = relationship("SolarSystem", back_populates="location")
    forecasts = relationship("WeatherForecast", back_populates="location")


class SolarSystem(Base):
    __tablename__ = "solar_systems"

    system_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    location_id = Column(
        UUID(as_uuid=True), ForeignKey("locations.location_id"), nullable=False
    )
    name = Column(String(120), nullable=False)
    peak_power_kwp = Column(Float, nullable=False)
    tilt_angle = Column(Float, nullable=False)
    azimuth_angle = Column(Float, nullable=False)
    system_loss_pct = Column(Float, nullable=False)
    is_saved = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    location = relationship("Location", back_populates="systems")
    simulations = relationship(
        "YieldSimulation", back_populates="system", cascade="all, delete-orphan"
    )
    alerts = relationship(
        "WeatherAlert", back_populates="system", cascade="all, delete-orphan"
    )


class YieldSimulation(Base):
    __tablename__ = "yield_simulations"

    simulation_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    system_id = Column(
        UUID(as_uuid=True), ForeignKey("solar_systems.system_id"), nullable=False
    )
    annual_kwh = Column(Float, nullable=False)
    monthly_kwh_json = Column(JSONB, nullable=False)
    avg_daily_irradiation = Column(Float, nullable=False)
    adjusted_7day_kwh = Column(Float, nullable=False)
    simulated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    system = relationship("SolarSystem", back_populates="simulations")


class WeatherForecast(Base):
    __tablename__ = "weather_forecasts"

    forecast_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    location_id = Column(
        UUID(as_uuid=True), ForeignKey("locations.location_id"), nullable=False
    )
    forecast_date = Column(Date, nullable=False)
    cloud_cover_pct = Column(Float, nullable=False)
    wind_speed_kmh = Column(Float, nullable=False)
    shortwave_radiation = Column(Float, nullable=False)
    weather_code = Column(Integer, nullable=False)

    location = relationship("Location", back_populates="forecasts")


class WeatherAlert(Base):
    __tablename__ = "weather_alerts"

    alert_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    system_id = Column(
        UUID(as_uuid=True), ForeignKey("solar_systems.system_id"), nullable=False
    )
    severity = Column(String(20), nullable=False)
    alert_type = Column(String(50), nullable=False)
    message = Column(Text, nullable=False)
    triggered_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    is_active = Column(Boolean, nullable=False, default=True)

    system = relationship("SolarSystem", back_populates="alerts")


class ScenarioComparison(Base):
    __tablename__ = "scenario_comparisons"

    comparison_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    simulation_a_id = Column(
        UUID(as_uuid=True),
        ForeignKey("yield_simulations.simulation_id"),
        nullable=False,
    )
    simulation_b_id = Column(
        UUID(as_uuid=True),
        ForeignKey("yield_simulations.simulation_id"),
        nullable=False,
    )
    tariff_eur_kwh = Column(Float, nullable=False)
    annual_kwh_diff = Column(Float, nullable=False)
    annual_pct_diff = Column(Float, nullable=False)
    annual_savings_diff_eur = Column(Float, nullable=False)
    recommended_scenario = Column(String(10), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
