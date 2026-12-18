import uuid
from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, JSON, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from models.database import Base


def utc_now():
    return datetime.now(timezone.utc)


class Location(Base):
    __tablename__ = "locations"

    location_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    city_name = Column(String(120), nullable=True)
    country = Column(String(120), nullable=True)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    systems = relationship("SolarSystem", back_populates="location")


class SolarSystem(Base):
    __tablename__ = "solar_systems"

    system_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.location_id"), nullable=False)
    name = Column(String(120), nullable=False)
    peak_power_kwp = Column(Float, nullable=False)
    tilt_angle = Column(Float, nullable=False)
    azimuth_angle = Column(Float, nullable=False)
    system_loss_pct = Column(Float, nullable=False, default=14.0)
    is_saved = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    location = relationship("Location", back_populates="systems")
    simulations = relationship("YieldSimulation", back_populates="system", cascade="all, delete-orphan")
    alerts = relationship("WeatherAlert", back_populates="system", cascade="all, delete-orphan")


class YieldSimulation(Base):
    __tablename__ = "yield_simulations"

    simulation_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    system_id = Column(UUID(as_uuid=True), ForeignKey("solar_systems.system_id"), nullable=False)
    annual_kwh = Column(Float, nullable=False)
    monthly_kwh = Column(JSON, nullable=False)
    avg_daily_irradiation = Column(Float, nullable=False)
    adjusted_7day_kwh = Column(Float, nullable=False)
    forecast = Column(JSON, nullable=False)
    simulated_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    system = relationship("SolarSystem", back_populates="simulations")


class ScenarioComparison(Base):
    __tablename__ = "scenario_comparisons"

    comparison_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    simulation_a_id = Column(UUID(as_uuid=True), ForeignKey("yield_simulations.simulation_id"), nullable=False)
    simulation_b_id = Column(UUID(as_uuid=True), ForeignKey("yield_simulations.simulation_id"), nullable=False)
    tariff_eur_kwh = Column(Float, nullable=False, default=0.22)
    annual_kwh_diff = Column(Float, nullable=False)
    annual_pct_diff = Column(Float, nullable=False)
    annual_savings_diff_eur = Column(Float, nullable=False)
    recommended_scenario = Column(String(10), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)


class WeatherAlert(Base):
    __tablename__ = "weather_alerts"

    alert_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    system_id = Column(UUID(as_uuid=True), ForeignKey("solar_systems.system_id"), nullable=False)
    severity = Column(String(20), nullable=False)  # low, medium, high
    alert_type = Column(String(50), nullable=False)
    message = Column(Text, nullable=False)
    triggered_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)

    system = relationship("SolarSystem", back_populates="alerts")
    