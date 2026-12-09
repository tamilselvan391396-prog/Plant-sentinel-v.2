# PHYTO-SENTINEL — Local Wi-Fi Plant Health Dashboard

A local-first web dashboard starter for the PHYTO-SENTINEL solar-powered plant monitoring project. Designed around the project architecture: Arduino UNO Q, STM32U585, Qualcomm Dragonwing QRB2210, ESP32-CAM, three capacitive soil-moisture sensors, DHT22, Isolation Forest and the proposed MobileNetV3Small image model.

## Features

- Rice, Tomato and Chilli crop cards
- Soil moisture, temperature, humidity, battery and solar voltage fields
- AI pipeline status area for Isolation Forest, MobileNetV3Small and decision fusion
- Plant alert list
- Local HTTP API for telemetry
- Responsive phone, tablet and desktop layout
- Python standard-library server; no cloud account or Python packages required

## Important status note

This repository is a **starter integration**, not a claim that the hardware is already connected. The dashboard starts with blank sensor values and `UNCERTAIN` crop status. The sample telemetry sender contains TEST values only. Replace the example sender values with actual calibrated sensor readings and real model outputs before field use.

## Run on Arduino UNO Q Linux or another computer

1. Copy or clone this repository to the Linux device.
2. Open a terminal in the repository folder.
3. Run:

   ```bash
   python3 server.py
   ```

4. Find the device's local Wi-Fi IP address:

   ```bash
   hostname -I
   ```

5. Connect your phone or laptop to the same Wi-Fi network.
6. Open `http://DEVICE_IP:8000` in its browser.

If you use a phone hotspot, connect both the UNO Q and phone/laptop to that same hotspot. The hotspot must allow connected devices to communicate with each other.

## Test the dashboard

On the server device, in a second terminal:

```bash
python3 examples/send_test_telemetry.py http://127.0.0.1:8000
```

Refresh the dashboard. The values shown are simulated test values, not sensor readings.

## API

### Read current state

`GET /api/status`

### Submit telemetry

`POST /api/telemetry`

Content-Type: `application/json`

Example body:

```json
{
  "temperature_c": 28.4,
  "humidity_pct": 71,
  "battery_pct": 86,
  "solar_voltage_v": 6.2,
  "crops": {
    "rice": {
      "soil_moisture_pct": 68,
      "status": "NORMAL",
      "ai_label": "Healthy-looking",
      "confidence_pct": 91
    },
    "tomato": {
      "soil_moisture_pct": 34,
      "status": "ALERT",
      "ai_label": "Possible stress",
      "confidence_pct": 82
    },
    "chilli": {
      "soil_moisture_pct": 57,
      "status": "NORMAL",
      "ai_label": "Healthy-looking",
      "confidence_pct": 89
    }
  },
  "alerts": [
    {"title": "Tomato: low-moisture threshold crossed", "time": "2026-12-09 10:00"}
  ]
}
```

Allowed crop status values: `NORMAL`, `ALERT`, `UNCERTAIN`.

## Hardware integration plan

- Read and calibrate each capacitive soil sensor independently.
- Read DHT22 temperature and relative humidity.
- Send measurements to `POST /api/telemetry` over the local network.
- Run Isolation Forest on the sensor data in the UNO Q Linux environment.
- Run the trained image model with TensorFlow Lite when the image model is ready.
- Send the model's result to the API; use `UNCERTAIN` if evidence is insufficient.
- Add camera preview as a separate local image endpoint in a later integration step.

The Arduino sketch in `examples/arduino_http_post_example.ino` is a template only. Confirm the correct UNO Q Wi-Fi and HTTP libraries for the installed Arduino environment and adapt the sketch to the actual board-side firmware. The UNO Q's Linux-side Python application may instead be the best place to host the dashboard and AI service.

## Network and security notes

- Keep this service on a trusted private Wi-Fi network.
- The starter server has no login or authentication. Do not expose port 8000 to the public internet.
- The server binds to `0.0.0.0` so other devices on the LAN can reach it.
- Cloudflare and NVIDIA API keys are not needed for this local dashboard. Do not put API keys or Wi-Fi passwords in GitHub.
- For production use, add authentication, HTTPS where appropriate, input validation, persistent storage, and device authorization.

## Repository layout

```text
phyto-sentinel-local-wifi/
├── server.py
├── static/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── examples/
│   ├── send_test_telemetry.py
│   └── arduino_http_post_example.ino
├── README.md
└── .gitignore
```

## License

MIT — see `LICENSE`.
