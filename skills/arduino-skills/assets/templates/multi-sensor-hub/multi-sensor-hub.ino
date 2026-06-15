/*
 * Multi-Sensor Hub Template — I2C Bus with 3+ Sensors
 * =====================================================
 * Target boards:  Uno / ESP32 (I2C SDA/SCL)
 * Dependencies:   Adafruit BME280, Adafruit TSL2561, Adafruit VEML7700,
 *                 or your own sensor libraries
 *
 * Template placeholders are marked with {{UPPER_CASE}} markers.
 *
 * Wiring (I2C):
 *   All devices share SDA / SCL lines
 *   ESP32: SDA → GPIO 21, SCL → GPIO 22
 *   Uno:   SDA → A4,     SCL → A5
 *   Power each sensor from 3.3 V (do NOT exceed their Vmax)
 *
 * Included sensors (swap for your own):
 *   BME280   — temperature, humidity, pressure  (0x76 or 0x77)
 *   TSL2561  — ambient light / lux               (0x29 / 0x39 / 0x49)
 *   VEML7700 — precision ambient light           (0x10)
 */

#include <Wire.h>
#include <Adafruit_BME280.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_TSL2561_U.h>
#include <Adafruit_VEML7700.h>

// ── Template Parameters ─────────────────────────────────────────────────────
#define READ_INTERVAL     {{READ_INTERVAL}}    // ms between reads
#define I2C_SDA           {{I2C_SDA}}          // custom I2C pins (ESP32 only)
#define I2C_SCL           {{I2C_SCL}}          // omit for Uno (default pins)

// ── Globals ──────────────────────────────────────────────────────────────────
Adafruit_BME280      bme;           // temp/humidity/pressure
Adafruit_TSL2561_Unified tsl = Adafruit_TSL2561_Unified(TSL2561_ADDR_FLOAT, 12345);
Adafruit_VEML7700     veml;           // high-accuracy lux
unsigned long         last_read_ms = 0;

// ── I2C bus scanner (diagnostic) ─────────────────────────────────────────────
void scanI2C() {
  Serial.println(F("── I2C Bus Scan ──"));
  byte count = 0;
  for (byte addr = 1; addr < 127; addr++) {
    Wire.beginTransmission(addr);
    if (Wire.endTransmission() == 0) {
      Serial.print(F("  Found device at 0x"));
      if (addr < 16) Serial.print('0');
      Serial.println(addr, HEX);
      count++;
    }
  }
  Serial.print(F("  Total devices: ")); Serial.println(count);
  Serial.println(F("──────────────────"));
}

// ── Setup ────────────────────────────────────────────────────────────────────
void setup() {
  Serial.begin(115200);
  delay(100);
  Serial.println(F("\n── Multi-Sensor Hub starting ──"));

  // I2C initialisation
  #if defined(ESP32) || defined(ARDUINO_ARCH_ESP32)
    Wire.begin(I2C_SDA, I2C_SCL);
  #else
    Wire.begin();
  #endif

  scanI2C();

  // BME280
  if (!bme.begin(0x76, &Wire)) {
    Serial.println(F("BME280 not found — check address (0x76 / 0x77)"));
  } else {
    Serial.println(F("BME280 ready"));
  }

  // TSL2561 light sensor
  if (!tsl.begin()) {
    Serial.println(F("TSL2561 not found"));
  } else {
    tsl.enableAutoRange(true);
    tsl.setIntegrationTime(TSL2561_INTEGRATIONTIME_402MS);
    Serial.println(F("TSL2561 ready"));
  }

  // VEML7700
  if (!veml.begin()) {
    Serial.println(F("VEML7700 not found"));
  } else {
    Serial.println(F("VEML7700 ready"));
  }

  Serial.println(F("─── Ready ───\n"));
}

// ── Loop ─────────────────────────────────────────────────────────────────────
void loop() {
  if (millis() - last_read_ms < READ_INTERVAL) return;
  last_read_ms = millis();

  // ── Build structured JSON-like output ──────────────────────────────────
  Serial.print(F("{\"ts\":")); Serial.print(millis());

  // BME280
  Serial.print(F(", \"temp\":"));
  Serial.print(bme.readTemperature());
  Serial.print(F(", \"hum\":"));
  Serial.print(bme.readHumidity());
  Serial.print(F(", \"press\":"));
  Serial.print(bme.readPressure() / 100.0F);   // Pa → hPa

  // TSL2561
  sensors_event_t tsl_event;
  tsl.getEvent(&tsl_event);
  Serial.print(F(", \"lux_tsl\":"));
  Serial.print((tsl_event.light > 65000) ? -1 : tsl_event.light);  // -1 = sat'd

  // VEML7700
  Serial.print(F(", \"lux_veml\":"));
  Serial.print(veml.readLux(VEML_LUX_AUTO));

  Serial.println(F("}"));

  // ── Compact per-sensor lines (un-comment for simpler output) ────────────
  // Serial.printf("Temp: %.1f C  Hum: %.1f %%  Press: %.1f hPa  Lux: %.1f\n",
  //               bme.readTemperature(), bme.readHumidity(),
  //               bme.readPressure() / 100.0F, veml.readLux(VEML_LUX_AUTO));
}
