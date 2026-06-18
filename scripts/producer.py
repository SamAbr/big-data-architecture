import json
import time
import os
import random
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv
from kafka import KafkaProducer

# Load settings & API Key
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BASE_DIR, "../.env"))
API_KEY = os.getenv("OPENAQ_API_KEY")

# Kafka configuration
BOOTSTRAP_SERVERS = "localhost:9092"
TOPIC = "openaq-stream"

# Target location: Providence Academy, Kenya (Location ID: 6237507)
LATITUDE = -1.230255
LONGITUDE = 36.881388

# Map of sensor IDs to parameter metadata
SENSORS = {
    "15427114": {"parameter": "pm1", "unit": "µg/m³", "default_avg": 5.0},
    "15427115": {"parameter": "pm25", "unit": "µg/m³", "default_avg": 12.0},
    "15427116": {"parameter": "relativehumidity", "unit": "%", "default_avg": 65.0},
    "15427117": {"parameter": "temperature", "unit": "c", "default_avg": 22.0},
    "15427118": {"parameter": "um003", "unit": "particles/cm³", "default_avg": 50.0}
}

producer = KafkaProducer(
    bootstrap_servers=BOOTSTRAP_SERVERS,
    value_serializer=lambda v: json.dumps(v).encode("utf-8")
)

def fetch_historical_data():
    """Fetch recent historical measurements for each sensor from the OpenAQ v3 API."""
    historical_records = []
    headers = {"X-API-Key": API_KEY} if API_KEY else {}
    
    print("Fetching historical data from OpenAQ API...")
    for sensor_id, meta in SENSORS.items():
        url = f"https://api.openaq.org/v3/sensors/{sensor_id}/measurements"
        params = {"limit": 50}
        try:
            response = requests.get(url, headers=headers, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                results = data.get("results", [])
                print(f"  Sensor {sensor_id} ({meta['parameter']}): Found {len(results)} records")
                for r in results:
                    # Parse local time
                    raw_dt = r.get("period", {}).get("datetimeTo", {}).get("local")
                    if raw_dt:
                        # Extract "YYYY-MM-DD HH:MM:SS"
                        try:
                            dt = datetime.fromisoformat(raw_dt.replace("Z", "+00:00"))
                            formatted_time = dt.strftime("%Y-%m-%d %H:%M:%S")
                        except Exception:
                            formatted_time = raw_dt[:19].replace("T", " ")
                    else:
                        formatted_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        
                    historical_records.append({
                        "timestamp": formatted_time,
                        "value": float(r.get("value", meta["default_avg"])),
                        "lat": LATITUDE,
                        "lon": LONGITUDE,
                        "sensorsId": str(sensor_id),
                        "parameter": meta["parameter"],
                        "unit": meta["unit"]
                    })
            else:
                print(f"  Sensor {sensor_id} failed with status code {response.status_code}")
        except Exception as e:
            print(f"  Error fetching sensor {sensor_id}: {e}")
            
    # Sort all historical records chronologically
    historical_records.sort(key=lambda x: x["timestamp"])
    return historical_records

def main():
    print("Starting OpenAQ Real-Time Producer...")
    
    # 1. Fetch and stream historical records
    history = fetch_historical_data()
    print(f"Publishing {len(history)} historical records to bootstrap the pipeline...")
    for record in history:
        producer.send(TOPIC, record)
    producer.flush()
    print("Historical data bootstrapping complete!")
    
    # Track rolling averages for generating synthetic stream
    averages = {s_id: meta["default_avg"] for s_id, meta in SENSORS.items()}
    if history:
        for s_id in averages.keys():
            sensor_vals = [r["value"] for r in history if r["sensorsId"] == s_id]
            if sensor_vals:
                averages[s_id] = sum(sensor_vals) / len(sensor_vals)
                
    print("Entering real-time streaming mode (sending data every 2 seconds)...")
    while True:
        try:
            # Pick a random sensor to stream
            sensor_id = random.choice(list(SENSORS.keys()))
            meta = SENSORS[sensor_id]
            
            # Generate value close to average with some random walk
            base_val = averages[sensor_id]
            noise = random.normalvariate(0, base_val * 0.05) # 5% standard deviation
            sim_value = max(0.1, round(base_val + noise, 2))
            
            # Update the baseline slightly to simulate drift
            averages[sensor_id] = averages[sensor_id] * 0.95 + sim_value * 0.05
            
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            record = {
                "timestamp": current_time,
                "value": sim_value,
                "lat": LATITUDE,
                "lon": LONGITUDE,
                "sensorsId": sensor_id,
                "parameter": meta["parameter"],
                "unit": meta["unit"]
            }
            
            producer.send(TOPIC, record)
            print(f"Sent: Sensor {sensor_id} | {meta['parameter']} = {sim_value} {meta['unit']} at {current_time}")
            
            time.sleep(2)
        except KeyboardInterrupt:
            print("Producer stopped by user.")
            break
        except Exception as e:
            print(f"Error in streaming loop: {e}")
            time.sleep(5)

if __name__ == "__main__":
    main()
