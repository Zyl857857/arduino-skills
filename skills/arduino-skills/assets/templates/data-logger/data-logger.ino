/*
 * SD Card Data Logger Template — RTC + Sensor + CSV Logging
 * ==========================================================
 * Target boards:  Uno (with RTC+SD shields) / ESP32
 * Dependencies:   RTClib by Adafruit, SD by Arduino
 *
 * Template placeholders are marked with {{UPPER_CASE}} markers.
 *
 * Wiring (ESP32 SPI / VSPI default):
 *   SD CS   → GPIO {{SD_CS_PIN}}  (default: 5)
 *   SD MOSI → GPIO 23, MISO → 19, SCK → 18
 *   RTC SDA → GPIO 21, RTC SCL → 22 (I2C)
 *   Sensor  → GPIO {{SENSOR_PIN}}
 */

#include <Wire.h>
#include <RTClib.h>
#include <SD.h>
#include <SPI.h>

// ── Template Parameters ─────────────────────────────────────────────────────
#define SD_CS_PIN      {{SD_CS_PIN}}        // SD card chip-select
#define SENSOR_PIN     {{SENSOR_PIN}}       // Analog / digital sensor pin
#define LOG_INTERVAL   {{LOG_INTERVAL}}     // Log interval in ms  (e.g. 5000)
#define LOG_FILENAME   "{{LOG_FILENAME}}"   // e.g. "datalog.csv"

// ── Globals ──────────────────────────────────────────────────────────────────
RTC_DS3231 rtc;               // DS3231 RTC module
File        log_file;
unsigned long last_log_ms = 0;
bool         sd_ready    = false;

// ── RTC initialisation ───────────────────────────────────────────────────────
bool initRTC() {
  if (!rtc.begin()) {
    Serial.println(F("RTC not found — check wiring"));
    return false;
  }
  if (rtc.lostPower()) {
    Serial.println(F("RTC lost power — set to compile time"));
    rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
  }
  Serial.println(F("RTC ready"));
  return true;
}

// ── SD initialisation ────────────────────────────────────────────────────────
bool initSD() {
  if (!SD.begin(SD_CS_PIN)) {
    Serial.println(F("SD init failed — check card & wiring"));
    return false;
  }
  // Create / append CSV header if file is new
  if (!SD.exists(LOG_FILENAME)) {
    log_file = SD.open(LOG_FILENAME, FILE_WRITE);
    if (log_file) {
      log_file.println(F("timestamp,value"));
      log_file.close();
    }
  }
  Serial.println(F("SD ready"));
  return true;
}

// ── Log a data point ─────────────────────────────────────────────────────────
bool logData(DateTime dt, float value) {
  log_file = SD.open(LOG_FILENAME, FILE_APPEND);
  if (!log_file) {
    Serial.println(F("Failed to open log file"));
    return false;
  }

  // Write CSV row: ISO timestamp,value
  log_file.print(dt.year());
  log_file.print('/');
  log_file.print(dt.month());
  log_file.print('/');
  log_file.print(dt.day());
  log_file.print(' ');
  log_file.print(dt.hour());
  log_file.print(':');
  log_file.print(dt.minute());
  log_file.print(':');
  log_file.print(dt.second());
  log_file.print(',');
  log_file.println(value, 2);

  log_file.flush();   // ensure write to card
  log_file.close();
  return true;
}

// ── Setup ────────────────────────────────────────────────────────────────────
void setup() {
  Serial.begin(115200);
  Serial.println(F("\n── Data Logger starting ──"));

  pinMode(SENSOR_PIN, INPUT);

  // Initialise subsystems — halt on critical failures
  if (!initRTC()) { for (;;); }
  sd_ready = initSD();
  if (!sd_ready) {
    Serial.println(F("Logging will continue without SD — data NOT saved!"));
  }
}

// ── Loop ─────────────────────────────────────────────────────────────────────
void loop() {
  if (millis() - last_log_ms < LOG_INTERVAL) return;
  last_log_ms = millis();

  DateTime now  = rtc.now();
  float    raw  = analogRead(SENSOR_PIN);
  float    val  = raw * (3.3f / 4095.0f);   // scale to voltage

  // Serial output (always)
  Serial.print(now.timestamp(DateTime::TIMESTAMP_FULL));
  Serial.print(F(" | "));
  Serial.println(val, 2);

  // SD write (with error handling)
  if (sd_ready) {
    if (!logData(now, val)) {
      Serial.println(F("SD write error — card may be full or removed"));
      sd_ready = false;   // stop attempting further writes
    }
  }
}
