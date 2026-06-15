/*
 * WiFi IoT Device Template — MQTT Sensor Publisher
 * =================================================
 * Target board:  ESP32 (WiFi built-in)
 * Dependencies:  PubSubClient by Nick O'Leary
 *                ArduinoJson (optional, for structured payloads)
 *
 * Template placeholders are marked with {{UPPER_CASE}} markers.
 * Replace them with your actual credentials and pin assignments.
 *
 * Wiring:
 *   Sensor data pin → GPIO {{SENSOR_PIN}}
 */

#include <WiFi.h>
#include <PubSubClient.h>

// ── Template Parameters ─────────────────────────────────────────────────────
// WiFi
const char* WIFI_SSID     = "{{WIFI_SSID}}";
const char* WIFI_PASSWORD = "{{WIFI_PASSWORD}}";

// MQTT
const char* MQTT_BROKER   = "{{MQTT_BROKER}}";   // e.g. "192.168.1.100"
const int   MQTT_PORT     = {{MQTT_PORT}};         // default: 1883
const char* MQTT_TOPIC    = "{{MQTT_TOPIC}}";      // e.g. "home/sensors/temp"
const char* DEVICE_ID     = "{{DEVICE_ID}}";       // unique client id

// Sensor
#define SENSOR_PIN       {{SENSOR_PIN}}
#define PUBLISH_INTERVAL  {{PUBLISH_INTERVAL}}     // ms between publishes

// Timing
#define WIFI_TIMEOUT_MS   15000                    // WiFi connection timeout

// ── Globals ──────────────────────────────────────────────────────────────────
WiFiClient   wifi_client;
PubSubClient mqtt(wifi_client);

unsigned long last_publish_ms = 0;

// ── WiFi: connect with timeout ───────────────────────────────────────────────
bool connectWiFi() {
  Serial.print(F("Connecting to ")); Serial.print(WIFI_SSID);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  unsigned long start = millis();
  while (WiFi.status() != WL_CONNECTED) {
    if (millis() - start > WIFI_TIMEOUT_MS) {
      Serial.println(F("\nWiFi timeout — will retry"));
      return false;
    }
    delay(500);
    Serial.print('.');
  }
  Serial.print(F("\nConnected. IP: ")); Serial.println(WiFi.localIP());
  return true;
}

// ── MQTT: connect with will + reconnect ──────────────────────────────────────
bool connectMQTT() {
  Serial.print(F("Connecting to MQTT broker… "));
  // Last-will message so other clients know when we go offline
  if (mqtt.connect(DEVICE_ID, nullptr, 0, true, "offline")) {
    Serial.println(F("connected"));
    mqtt.publish(MQTT_TOPIC, "online");
    return true;
  }
  Serial.print(F("failed, rc=")); Serial.println(mqtt.state());
  return false;
}

// ── Sensor read (stub — replace with your actual sensor) ─────────────────────
float readSensor() {
  // Replace with DHT, analog, or I2C sensor read
  int raw = analogRead(SENSOR_PIN);
  return raw * (3.3f / 4095.0f);  // ESP32 12-bit ADC → voltage
}

// ── MQTT maintain: reconnect if dropped ──────────────────────────────────────
void maintainMQTT() {
  if (!mqtt.connected()) {
    Serial.println(F("MQTT lost — reconnecting…"));
    if (connectMQTT()) return;
    delay(5000);  // back-off before retry
  }
  mqtt.loop();
}

// ── Setup ────────────────────────────────────────────────────────────────────
void setup() {
  Serial.begin(115200);
  Serial.println(F("\n── WiFi IoT Device starting ──"));

  pinMode(SENSOR_PIN, INPUT);

  mqtt.setServer(MQTT_BROKER, MQTT_PORT);

  if (connectWiFi()) {
    connectMQTT();
  }
}

// ── Loop ─────────────────────────────────────────────────────────────────────
void loop() {
  maintainMQTT();

  if (millis() - last_publish_ms >= PUBLISH_INTERVAL) {
    last_publish_ms = millis();

    // Reconnect WiFi if needed
    if (WiFi.status() != WL_CONNECTED) {
      connectWiFi();
      return;
    }

    float value = readSensor();
    char payload[16];
    snprintf(payload, sizeof(payload), "%.2f", value);

    Serial.print(F("Publishing: ")); Serial.println(payload);
    mqtt.publish(MQTT_TOPIC, payload);
  }
}
