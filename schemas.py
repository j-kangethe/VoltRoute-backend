from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class VehicleCreate(BaseModel):
    plate_number: str
    total_capacity_wh: int
    efficiency_wh_per_km: float

class VehicleResponse(VehicleCreate):
    id: int
    status: str

    class Config:
        from_attributes = True

class RiderCreate(BaseModel):
    name: str
    phone: str
    assigned_vehicle_id: Optional[int] = None

class RiderResponse(RiderCreate):
    id: int

    class Config:
        from_attributes = True

class TelemetryCreate(BaseModel):
    rider_id: int
    vehicle_id: int
    current_latitude: float
    current_longitude: float
    battery_percentage: int

class TelemetryResponse(TelemetryCreate):
    id: int
    updated_at: datetime

    class Config:
        from_attributes = True\
        
class SwapStationCreate(BaseModel):
    station_name: str
    latitude: float
    longitude: float
    available_batteries: int

class SwapStationResponse(SwapStationCreate):
    id: int
    status: str

    class Config:
        from_attributes = True

class TripCreate(BaseModel):
    rider_id: int
    vehicle_id: int
    start_latitude: float
    start_longitude: float

class TripResponse(TripCreate):
    id: int
    trip_status: str

    class Config:
        from_attributes = True