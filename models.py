from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, DECIMAL
from sqlalchemy.sql import func
from db import Base

class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(Integer, primary_key=True, index=True)
    plate_number = Column(String(50), unique=True, index=True)
    total_capacity_wh = Column(Integer)
    efficiency_wh_per_km = Column(Float)
    status = Column(String(20), default="idle")

class Rider(Base):
    __tablename__ = "riders"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100))
    phone = Column(String(20), unique=True)
    assigned_vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=True)

class SwapStation(Base):
    __tablename__ = "swap_stations"

    id = Column(Integer, primary_key=True, index=True)
    station_name = Column(String(100))
    latitude = Column(DECIMAL(10, 8)) 
    longitude = Column(DECIMAL(11, 8))
    available_batteries = Column(Integer, default=0)
    status = Column(String(20), default="operational")

class Trip(Base):
    __tablename__ = "trips"

    id = Column(Integer, primary_key=True, index=True)
    rider_id = Column(Integer, ForeignKey("riders.id"))
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"))
    start_latitude = Column(DECIMAL(10, 8))
    start_longitude = Column(DECIMAL(11, 8))
    end_latitude = Column(DECIMAL(10, 8), nullable=True)
    end_longitude = Column(DECIMAL(11, 8), nullable=True)
    distance_km = Column(Float, default=0.0)
    trip_status = Column(String(20), default="in_progress")

class RiderTelemetry(Base):
    __tablename__ = "rider_telemetry"

    id = Column(Integer, primary_key=True, index=True)
    rider_id = Column(Integer, ForeignKey("riders.id"))
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"))
    current_latitude = Column(DECIMAL(10, 8))
    current_longitude = Column(DECIMAL(11, 8))
    battery_percentage = Column(Integer)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
