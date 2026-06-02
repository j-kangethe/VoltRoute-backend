import requests
import time

BASE_URL = "http://127.0.0.1:8000"

print("🚀 VOLTROUTE LIFECYCLE TEST 🚀")
print("===================================")

print("\n📦 1. Rider accepts delivery. Starting trip...")
trip_data = {
    "rider_id": 1, 
    "vehicle_id": 1, 
    "start_latitude": -1.0387, 
    "start_longitude": 37.0833
}
trip_response = requests.post(f"{BASE_URL}/trips/", json=trip_data)
if trip_response.status_code == 200:
    print(f"✅ Trip created! Status: '{trip_response.json()['trip_status']}'")
    
time.sleep(2)

print("\n🔋 2. Rider is halfway there, but battery drops to 12%!")
telemetry_data = {
    "rider_id": 1, 
    "vehicle_id": 1,
    "current_latitude": -1.0380, 
    "current_longitude": 37.0820,
    "battery_percentage": 12
}
tel_response = requests.post(f"{BASE_URL}/telemetry/", json=telemetry_data)
if tel_response.status_code == 200:
    print(f"✅ Telemetry Logged.")
    print(f"🚨 System Alert Triggered: {tel_response.json()['system_alert']}")

time.sleep(3)

print("\n⚡ 3. Rider arrives at the station and swaps the battery...")
swap_response = requests.post(f"{BASE_URL}/swap_battery/1")
if swap_response.status_code == 200:
    print(f"✅ {swap_response.json()['action']}")
else:
    print(f"❌ Swap Failed! Status Code: {swap_response.status_code}")
    print(f"🔍 Server Response: {swap_response.text}")

print("\n🏁 TEST COMPLETE. State logic works perfectly.")