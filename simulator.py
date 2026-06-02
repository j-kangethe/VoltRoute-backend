import requests
import time
import random

API_URL = "http://127.0.0.1:8000/telemetry/"

current_lat = -1.0387
current_lng = 37.0833
battery = 100

print("🏍️ Starting Ghost Fleet Simulator...")

for i in range(50):
    if battery <= 0:
        print(f"🛑 Bike is dead at Lat: {current_lat}, Lng: {current_lng}. Stopping movement.")
        break
    
    current_lat += random.uniform(-0.001, 0.001)
    current_lng += random.uniform(-0.001, 0.001)

    battery -= random.randint(1, 3)
    if battery <= 0:
        battery = 0

    data = {
        "rider_id": 1,
        "vehicle_id": 1,
        "current_latitude": round(current_lat, 6),
        "current_longitude": round(current_lng, 6),
        "battery_percentage": battery
    }

    try:
        response = requests.post(API_URL, json=data)
        if response.status_code == 200:
            print(f"✅ Ping {i+1}/50 sent! Lat: {data['current_latitude']}, Lng: {data['current_longitude']} | Battery: {battery}%")
        else:
            print(f"❌ Error from server ({response.status_code}): {response.text}")
    except requests.exceptions.ConnectionError:
        print("🚨 Error: Could not connect. Is your FastAPI server (main.py) currently running?")
        break

    time.sleep(5)

print("🏁 Simulation complete. Check your database!")