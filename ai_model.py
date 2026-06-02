import pandas as pd
from db import engine
import warnings
warnings.filterwarnings('ignore') # Hides annoying pandas warnings

print("🧠 Connecting to VoltRoute Database (Pure Math Bypass Mode)...")

query = "SELECT updated_at, battery_percentage FROM rider_telemetry WHERE vehicle_id = 1 ORDER BY updated_at ASC"
df = pd.read_sql(query, engine)

if df.empty or len(df) < 2:
    print("❌ Not enough data. Run your simulator first!")
else:
    df['updated_at'] = pd.to_datetime(df['updated_at'])
    start_time = df['updated_at'].min()
    df['minutes_active'] = (df['updated_at'] - start_time).dt.total_seconds() / 60.0

    x = df['minutes_active']
    y = df['battery_percentage']
    
    m = x.cov(y) / x.var()
    b = y.mean() - (m * x.mean())

    drain_rate = m
    starting_battery = b

    if drain_rate >= 0:
        print("🔋 Battery is stable or charging. No drain detected yet.")
    else:
        time_to_zero = -starting_battery / drain_rate
        current_time_active = x.max()
        minutes_left = time_to_zero - current_time_active
        current_battery = y.iloc[-1]

        print("=====================================")
        print("🔋 VOLTROUTE AI PREDICTION ENGINE")
        print("=====================================")
        print(f"Current Battery:     {current_battery}%")
        print(f"Calculated Drain:    {abs(round(drain_rate, 2))}% per minute")
        
        if current_battery <= 0:
            print("🚨 VEHICLE IS DEAD. Rescue required immediately.")
        else:
            print(f"⏱️ Time until 0%:     {round(minutes_left, 2)} minutes left")
        print("=====================================")  

    print("🧠 Disconnecting from VoltRoute Database...")