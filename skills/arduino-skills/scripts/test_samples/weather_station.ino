/*
 * Multi-sensor Weather Station
 * Measures temp, humidity, pressure, light, and displays on OLED + sends to cloud
 */

#include <Wire.h>
#include <Adafruit_SSD1306.h>
#include <Adafruit_BME280.h>
#include <Adafruit_Sensor.h>
#include <BH1750.h>
#include <WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>

// ─── Pin Definitions ───
#define I2C_SDA         21
#define I2C_SCL         22
#define WIFI_LED        2
#define STATUS_BUTTON   15
#define BUZZER_PIN      5

// ─── Display ───
#define SCREEN_WIDTH    128
#define SCREEN_HEIGHT   64
#define OLED_ADDR       0x3C

// ─── WiFi ───
#define WIFI_SSID       "MyIoTNetwork"
#define WIFI_PASSWORD   "securepass123"

// ─── MQTT ───
#define MQTT_BROKER     "192.168.1.100"
#define MQTT_PORT       1883
#define MQTT_TOPIC      "home/weather"

// ─── Sensor Objects ───
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire);
Adafruit_BME280 bme;
BH1750 lightMeter;
WiFiClient espClient;
PubSubClient mqtt(espClient);

// ─── Timing ───
unsigned long lastReadTime = 0;
const unsigned long READ_INTERVAL = 5000;  // 5 seconds
unsigned long lastMqttReconnect = 0;

void setup() {
  Serial.begin(115200);
  Wire.begin(I2C_SDA, I2C_SCL);

  pinMode(WIFI_LED, OUTPUT);
  pinMode(STATUS_BUTTON, INPUT_PULLUP);
  pinMode(BUZZER_PIN, OUTPUT);

  digitalWrite(WIFI_LED, LOW);

  // Init OLED
  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    Serial.println(F("OLED init failed!"));
    while (1) delay(100);
  }

  // Init BME280
  if (!bme.begin(0x76)) {
    Serial.println(F("BME280 init failed!"));
  }

  // Init BH1750
  lightMeter.begin();

  // Init WiFi
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) {
    digitalWrite(WIFI_LED, !digitalRead(WIFI_LED));
    delay(250);
  }
  digitalWrite(WIFI_LED, HIGH);

  // Init MQTT
  mqtt.setServer(MQTT_BROKER, MQTT_PORT);

  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(WHITE);
  display.setCursor(0, 0);
  display.println("Weather Station");
  display.display();
}

void reconnectMQTT() {
  if (!mqtt.connected() && (millis() - lastMqttReconnect > 10000)) {
    lastMqttReconnect = millis();
    if (mqtt.connect("WeatherStation")) {
      Serial.println(F("MQTT connected"));
    }
  }
}

void readAndPublish() {
  float temp = bme.readTemperature();
  float humidity = bme.readHumidity();
  float pressure = bme.readPressure() / 100.0F;
  float light = lightMeter.readLightLevel();

  // Display on OLED
  display.clearDisplay();
  display.setCursor(0, 0);
  display.printf("T: %.1f C  H: %.1f%%\n", temp, humidity);
  display.printf("P: %.1f hPa\n", pressure);
  display.printf("L: %.1f lx\n", light);
  display.display();

  // Publish via MQTT
  JsonDocument doc;
  doc["temp"] = temp;
  doc["humidity"] = humidity;
  doc["pressure"] = pressure;
  doc["light"] = light;
  doc["uptime"] = millis() / 1000;

  char buffer[256];
  serializeJson(doc, buffer);
  mqtt.publish(MQTT_TOPIC, buffer);

  // Audible feedback
  digitalWrite(BUZZER_PIN, HIGH);
  delay(50);
  digitalWrite(BUZZER_PIN, LOW);

  Serial.printf("T:%.1f H:%.1f P:%.1f L:%.1f\n", temp, humidity, pressure, light);
}

void loop() {
  reconnectMQTT();
  mqtt.loop();

  if (millis() - lastReadTime >= READ_INTERVAL) {
    lastReadTime = millis();
    readAndPublish();
  }

  if (digitalRead(STATUS_BUTTON) == LOW) {
    Serial.println(F("Button pressed — immediate reading"));
    readAndPublish();
    delay(200);  // debounce
  }
}
