from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import models
from db import engine, get_db
import schemas
from fastapi.middleware.cors import CORSMiddleware
import utils

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="VoltRoute Fleet API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, you'd put your actual website URL here
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "VoltRoute Fleet Management System is online."}

@app.post("/vehicles/", response_model=schemas.VehicleResponse)
def create_vehicle(vehicle: schemas.VehicleCreate, db: Session = Depends(get_db)):

    db_vehicle = db.query(models.Vehicle).filter(models.Vehicle.plate_number == vehicle.plate_number).first()
    if db_vehicle:
        raise HTTPException(status_code=400, detail="Vehicle with this plate number already exists.")
    
    new_vehicle = models.Vehicle(**vehicle.model_dump())
    db.add(new_vehicle)
    db.commit()
    db.refresh(new_vehicle)
    return new_vehicle

@app.get("/vehicles/", response_model=list[schemas.VehicleResponse])
def get_all_vehicles(db: Session = Depends(get_db)):
    return db.query(models.Vehicle).all()

@app.post("/riders/", response_model=schemas.RiderResponse)
def create_rider(rider: schemas.RiderCreate, db: Session = Depends(get_db)):
    db_rider = db.query(models.Rider).filter(models.Rider.phone == rider.phone).first()
    if db_rider:
        raise HTTPException(status_code=400, detail="Rider with this phone number already exists.")
    
    new_rider = models.Rider(**rider.model_dump())
    db.add(new_rider)
    db.commit()
    db.refresh(new_rider)
    return new_rider

@app.get("/riders/", response_model=list[schemas.RiderResponse])
def get_all_riders(db: Session = Depends(get_db)):
    return db.query(models.Rider).all() 

@app.post("/stations/", response_model=schemas.SwapStationResponse)
def create_station(station: schemas.SwapStationCreate, db: Session = Depends(get_db)):
    new_station = models.SwapStation(**station.model_dump())
    db.add(new_station)
    db.commit()
    db.refresh(new_station)
    return new_station

@app.post("/telemetry/")           
def log_telemetry(telemetry: schemas.TelemetryCreate, db: Session = Depends(get_db)):
    new_telemetry = models.RiderTelemetry(**telemetry.model_dump())
    db.add(new_telemetry)

    alert_message = None

    # The Rescue Engine
    vehicle = db.query(models.Vehicle).filter(models.Vehicle.id == telemetry.vehicle_id).first()
    if vehicle:
        if telemetry.battery_percentage <= 15:
            vehicle.status = "needs_swap"

            active_trip = db.query(models.Trip).filter(
                models.Trip.vehicle_id == vehicle.id,
                models.Trip.trip_status == "in_progress"
            ).first()

            if active_trip:
                active_trip.trip_status = "diverted_to_swap"
                print(f"Trip {active_trip.id} paused. Diverting to swap station.")

                # Find all swap stations
                stations = db.query(models.SwapStation).all()
                if stations:
                    nearest_station = None
                    shortest_distance = 999999.0

                    for station in stations:
                        dist = utils.calculate_haversine_distance(
                            telemetry.current_latitude, telemetry.current_longitude,
                            float(station.latitude), float(station.longitude)
                        )
                        if dist < shortest_distance:
                            shortest_distance = dist
                            nearest_station = station
                    
                    if nearest_station:
                        alert_message = f"🚨 CRITICAL: Battery at {telemetry.battery_percentage}%. Active trip paused. Divert to {nearest_station.station_name} immediately. Distance: {shortest_distance} km."
        else:
            vehicle.status = "active"
    db.commit()
    db.refresh(new_telemetry)

    return {"telemetry": new_telemetry, "system_alert": alert_message}
                

@app.post("/swap_battery/{vehicle_id}")
def execute_battery_swap(vehicle_id: int, db: Session = Depends(get_db)):
    vehicle = db.query(models.Vehicle).filter(models.Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    
    vehicle.status = "active"

    paused_trip = db.query(models.Trip).filter(
        models.Trip.vehicle_id == vehicle.id,
        models.Trip.trip_status == "diverted_to_swap"
    ).first()

    trip_message = "Vehicle recharged."
    if paused_trip:
        paused_trip.trip_status = "in_progress"
        trip_message = f"Vehicle recharged. Trip {paused_trip.id} resumed! Proceed to drop-off."

    db.commit()

    return {"message": "Swap successful. Battery is effectively 100%.", "action": trip_message}

@app.post("/trips/", response_model=schemas.TripResponse)
def start_trip(trip: schemas.TripCreate, db: Session = Depends(get_db)):
    new_trip = models.Trip(**trip.model_dump())
    db.add(new_trip)
    db.commit()
    db.refresh(new_trip)
    return new_trip
@app.get("/telemetry/latest")
def get_latest_telemetry(db: Session = Depends(get_db)):

    latest = db.query(models.RiderTelemetry).order_by(models.RiderTelemetry.id.desc()).first()
    return latest