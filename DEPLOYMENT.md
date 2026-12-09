# PHYTO-SENTINEL dashboard deployment

## Run the complete local dashboard on Arduino UNO Q

The complete dashboard needs the Python server. GitHub Pages cannot run this server.

```bash
cd ~/phyto-sentinel
python3 server.py
```

Open `http://UNO_Q_IP_ADDRESS:8000` from a phone on the same Wi-Fi.
Find the IP with `hostname -I` on the UNO Q.

## GitHub Pages preview

The `docs/` folder is a static preview. In GitHub:
1. Open repository Settings -> Pages.
2. Choose Deploy from a branch.
3. Choose branch `main` and folder `/docs`.
4. Save and wait for deployment.

GitHub Pages can display the dashboard layout, but it cannot receive live sensor data from the UNO Q Python server. For live readings, open the UNO Q local IP address with port 8000.

## Send a test reading to the local server

In a second terminal on the UNO Q (or another computer with the example script), run:

```bash
python3 examples/send_test_telemetry.py http://127.0.0.1:8000
```

These are TEST values, not actual sensor measurements.

## Security and hardware notes

- Keep the unauthenticated local server on a trusted private network.
- Never commit API keys or passwords.
- The generic example `.ino` is not final UNO Q Bridge firmware.
- Confirm sensor voltage limits before wiring; UNO Q analog inputs must not exceed 3.3 V.
