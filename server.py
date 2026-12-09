#!/usr/bin/env python3
"""Local Wi-Fi dashboard server for PHYTO-SENTINEL (Python standard library only)."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse
import json, os, threading
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
HOST = os.environ.get("PHYTO_HOST", "0.0.0.0")
PORT = int(os.environ.get("PHYTO_PORT", "8000"))
lock = threading.Lock()

state = {
    "device_connected": False,
    "last_update": None,
    "temperature_c": None,
    "humidity_pct": None,
    "battery_pct": None,
    "solar_voltage_v": None,
    "crops": {
        "rice": {"soil_moisture_pct": None, "status": "UNCERTAIN", "ai_label": None, "confidence_pct": None},
        "tomato": {"soil_moisture_pct": None, "status": "UNCERTAIN", "ai_label": None, "confidence_pct": None},
        "chilli": {"soil_moisture_pct": None, "status": "UNCERTAIN", "ai_label": None, "confidence_pct": None},
    },
    "alerts": []
}

def clean_number(value, low, high):
    if value is None:
        return None
    number = float(value)
    if not low <= number <= high:
        raise ValueError(f"Value {number} outside allowed range {low}..{high}")
    return round(number, 2)

def update_from_payload(payload):
    if not isinstance(payload, dict):
        raise ValueError("JSON body must be an object")
    with lock:
        if "temperature_c" in payload:
            state["temperature_c"] = clean_number(payload["temperature_c"], -20, 80)
        if "humidity_pct" in payload:
            state["humidity_pct"] = clean_number(payload["humidity_pct"], 0, 100)
        if "battery_pct" in payload:
            state["battery_pct"] = clean_number(payload["battery_pct"], 0, 100)
        if "solar_voltage_v" in payload:
            state["solar_voltage_v"] = clean_number(payload["solar_voltage_v"], 0, 60)
        crops = payload.get("crops", {})
        if not isinstance(crops, dict):
            raise ValueError("'crops' must be an object")
        for crop in ("rice", "tomato", "chilli"):
            if crop in crops:
                item = crops[crop]
                if not isinstance(item, dict):
                    raise ValueError(f"{crop} must be an object")
                if "soil_moisture_pct" in item:
                    state["crops"][crop]["soil_moisture_pct"] = clean_number(item["soil_moisture_pct"], 0, 100)
                if "status" in item:
                    status = str(item["status"]).upper()
                    if status not in ("NORMAL", "ALERT", "UNCERTAIN"):
                        raise ValueError(f"Invalid status for {crop}")
                    state["crops"][crop]["status"] = status
                if "ai_label" in item:
                    state["crops"][crop]["ai_label"] = str(item["ai_label"])[:100]
                if "confidence_pct" in item:
                    state["crops"][crop]["confidence_pct"] = clean_number(item["confidence_pct"], 0, 100)
        state["alerts"] = payload.get("alerts", state["alerts"])[:20]
        state["device_connected"] = True
        state["last_update"] = datetime.now(timezone.utc).isoformat()

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC), **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_json(self, data, code=200):
        raw = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(raw)

    def do_OPTIONS(self):
        self.send_json({"ok": True})

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/status":
            with lock:
                snapshot = json.loads(json.dumps(state))
            self.send_json(snapshot)
        elif path == "/api/health":
            self.send_json({"ok": True, "service": "phyto-sentinel-local", "port": PORT})
        else:
            if path == "/":
                self.path = "/index.html"
            super().do_GET()

    def do_POST(self):
        if urlparse(self.path).path != "/api/telemetry":
            self.send_json({"ok": False, "error": "Not found"}, 404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 100_000:
                raise ValueError("Request body must be between 1 byte and 100 KB")
            payload = json.loads(self.rfile.read(length))
            update_from_payload(payload)
            self.send_json({"ok": True, "received_at": state["last_update"]})
        except (ValueError, TypeError, json.JSONDecodeError) as exc:
            self.send_json({"ok": False, "error": str(exc)}, 400)

if __name__ == "__main__":
    print(f"PHYTO-SENTINEL local dashboard: http://0.0.0.0:{PORT}")
    print("Open the device's LAN IP from a phone/laptop on the same Wi-Fi.")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
