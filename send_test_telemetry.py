"""Send sample telemetry to the dashboard to verify the local API.
Run this on the same Wi-Fi network:
python examples/send_test_telemetry.py http://ARDUINO_OR_SERVER_IP:8000
These are TEST values, not actual sensor readings.
"""
import json, sys, urllib.request
base = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8000"
payload = {
    "temperature_c": 28.4,
    "humidity_pct": 71.0,
    "battery_pct": 86,
    "solar_voltage_v": 6.2,
    "crops": {
        "rice": {"soil_moisture_pct": 68, "status": "NORMAL", "ai_label": "Healthy-looking", "confidence_pct": 91},
        "tomato": {"soil_moisture_pct": 34, "status": "ALERT", "ai_label": "Possible stress", "confidence_pct": 82},
        "chilli": {"soil_moisture_pct": 57, "status": "NORMAL", "ai_label": "Healthy-looking", "confidence_pct": 89}
    },
    "alerts": [{"title": "Tomato: example low-moisture alert", "time": "TEST DATA"}]
}
request = urllib.request.Request(base + "/api/telemetry", data=json.dumps(payload).encode(),
    headers={"Content-Type":"application/json"}, method="POST")
print(urllib.request.urlopen(request).read().decode())
