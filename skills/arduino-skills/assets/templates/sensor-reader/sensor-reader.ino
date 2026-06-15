/*
 * Sensor Reader Template — DHT22 + OLED Display
 * ==============================================
 * Target boards:  Arduino Uno / ESP32
 * Dependencies:   DHT sensor library by Adafruit (v1.4+)
 *                 Adafruit SSD1306 + GFX (v2.5+)
 *
 * Template placeholders are marked with {{UPPER_CASE}} markers.
 * Replace them with your actual values before compiling.
 *
 * Wiring (ESP32):
 *   DHT22 DATA → GPIO {{SENSOR_PIN}}  (default: 4)
 *   OLED SDA   → GPIO 21 (I2C default)
 *   OLED SCL   → GPIO 22 (I2C default)
 */

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <DHT.h>

// ── Template Parameters ─────────────────────────────────────────────────────
#define DHTPIN          {{SENSOR_PIN}}       // DHT22 data pin
#define DHTTYPE         DHT22                // DHT sensor type (DHT11 / DHT22)
#define SCREEN_WIDTH    128                  // OLED width in pixels
#define SCREEN_HEIGHT   64                   // OLED height in pixels
#define OLED_ADDR       0x3C                 // I2C address (0x3C or 0x3D)
#define READ_INTERVAL   {{READ_INTERVAL}}    // Sensor read interval (ms)

// ── Globals ──────────────────────────────────────────────────────────────────
DHT dht(DHTPIN, DHTTYPE);
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);

unsigned long last_read_ms = 0;
float temperature = 0.0;
float humidity    = 0.0;

void setup() {
  Serial.begin(115200);
  Serial.println(F("\n── Sensor Reader starting ──"));

  // Initialise DHT sensor
  dht.begin();
  delay(1000);  // let DHT stabilise

  // Initialise OLED
  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    Serial.println(F("SSD1306 allocation failed — check wiring / I2C address"));
    for (;;);  // halt
  }
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.println(F("Sensor Reader"));
  display.display();

  Serial.println(F("Ready."));
}

void loop() {
  if (millis() - last_read_ms < READ_INTERVAL) return;
  last_read_ms = millis();

  // ── Read sensor ────────────────────────────────────────────────────────
  float h = dht.readHumidity();
  float t = dht.readTemperature();          // Celsius

  if (isnan(h) || isnan(t)) {
    Serial.println(F("DHT read failed — retrying next cycle"));
    return;
  }

  temperature = t;
  humidity    = h;

  // ── Serial debug output ────────────────────────────────────────────────
  Serial.print(F("Temp: "));  Serial.print(temperature);
  Serial.print(F(" °C  |  Humidity: "));  Serial.print(humidity);
  Serial.println(F(" %"));

  // ── Update OLED display ────────────────────────────────────────────────
  display.clearDisplay();
  display.setCursor(0, 0);
  display.print(F("Temp: "));  display.print(temperature, 1);  display.println(F(" C"));
  display.print(F("Hum : "));  display.print(humidity, 1);     display.println(F(" %"));
  display.display();
}
