/*
  Arduino-side integration sketch TEMPLATE.
  Replace WiFi credentials and sensor variables with your actual wiring/library code.
  This is a Wi-Fi HTTP POST example, not a complete UNO Q pin configuration.
*/
#include <WiFiS3.h>       // Check the correct Wi-Fi library for your UNO Q environment.
#include <ArduinoHttpClient.h>

char ssid[] = "YOUR_WIFI_NAME";
char pass[] = "YOUR_WIFI_PASSWORD";
const char server[] = "192.168.1.50"; // IP address of the machine running server.py
const int port = 8000;

WiFiClient wifi;
HttpClient client = HttpClient(wifi, server, port);

void setup() {
  Serial.begin(115200);
  while (WiFi.begin(ssid, pass) != WL_CONNECTED) {
    delay(3000);
    Serial.println("Connecting to local Wi-Fi...");
  }
  Serial.println("Connected to Wi-Fi");
}

void loop() {
  // TODO: Replace these example values with readings from your sensors.
  float riceMoisture = 68.0;
  float tomatoMoisture = 34.0;
  float chilliMoisture = 57.0;
  float temperature = 28.4;
  float humidity = 71.0;

  String body = "{";
  body += "\"temperature_c\":" + String(temperature, 1) + ",";
  body += "\"humidity_pct\":" + String(humidity, 1) + ",";
  body += "\"crops\":{";
  body += "\"rice\":{\"soil_moisture_pct\":" + String(riceMoisture, 1) + "},";
  body += "\"tomato\":{\"soil_moisture_pct\":" + String(tomatoMoisture, 1) + "},";
  body += "\"chilli\":{\"soil_moisture_pct\":" + String(chilliMoisture, 1) + "}";
  body += "}}";

  client.beginRequest();
  client.post("/api/telemetry");
  client.sendHeader("Content-Type", "application/json");
  client.sendHeader("Content-Length", body.length());
  client.beginBody();
  client.print(body);
  client.endRequest();

  Serial.print("Dashboard API response: ");
  Serial.println(client.responseStatusCode());
  client.stop();
  delay(5000);
}
