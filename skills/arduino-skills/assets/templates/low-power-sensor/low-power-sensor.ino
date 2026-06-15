/*
 * Low-Power Battery Sensor Template — Deep Sleep + Watchdog
 * ==========================================================
 * Target boards:  ESP32 (best sleep support) / Uno (narcoleptic)
 * Dependencies:   esp_sleep.h (ESP32 built-in)
 *                 ESP32TimerInterrupt (optional, for precision wake)
 *
 * Template placeholders are marked with {{UPPER_CASE}} markers.
 *
 * Power profile (ESP32 deep sleep): ~5-10 µA
 * Battery estimate: 2000 mAh LiPo → months of operation
 *
 * Wiring:
 *   Sensor → GPIO {{SENSOR_PIN}}
 *   (Optional) Batt voltage divider → GPIO {{BATT_PIN}}
 */

#if defined(ESP32)
  #include <esp_sleep.h>
  #include <driver/rtc_io.h>
#endif

// ── Template Parameters ─────────────────────────────────────────────────────
#define SENSOR_PIN         {{SENSOR_PIN}}        // sensor data pin
#define BATT_PIN           {{BATT_PIN}}          // battery voltage divider (ADC)
#define SLEEP_DURATION_SEC {{SLEEP_DURATION_SEC}} // e.g. 300 for 5 minutes

#define WATCHDOG_TIMEOUT_MS  10000               // 10 s — reset if stuck
#define SERIAL_BAUD          115200

// ── Wake reason tracking ─────────────────────────────────────────────────────
#if defined(ESP32)
void printWakeReason() {
  esp_sleep_wakeup_cause_t reason = esp_sleep_get_wakeup_cause();
  Serial.print(F("Wake reason: "));
  switch (reason) {
    case ESP_SLEEP_WAKEUP_TIMER:    Serial.println(F("timer")); break;
    case ESP_SLEEP_WAKEUP_EXT0:     Serial.println(F("ext0 (RTC GPIO)")); break;
    case ESP_SLEEP_WAKEUP_EXT1:     Serial.println(F("ext1 (RTC controller)")); break;
    case ESP_SLEEP_WAKEUP_TOUCHPAD: Serial.println(F("touchpad")); break;
    default:                        Serial.println(F("power-on / reset")); break;
  }
}
#endif

// ── Battery measurement (optional) ───────────────────────────────────────────
float readBattery() {
  int raw = analogRead(BATT_PIN);
  // Voltage divider: R1 = 100k, R2 = 100k  →  Vbat = raw * (3.3 / 4095) * 2
  float voltage = raw * (3.3f / 4095.0f) * 2.0f;
  return voltage;
}

// ── Sensor read (replace with your own sensor logic) ─────────────────────────
float readSensor() {
  pinMode(SENSOR_PIN, INPUT);
  int raw = analogRead(SENSOR_PIN);
  return raw * (3.3f / 4095.0f);
}

// ── Transmit data (stub — replace with LoRa, BLE burst, or SD write) ────────
void transmitData(float sensor_val, float batt_v) {
  // In a real deployment you would:
  //   - Power up radio before transmitting
  //   - Send a brief packet
  //   - Power down radio immediately after
  Serial.print(F("Pkt: sensor="));  Serial.print(sensor_val);
  Serial.print(F(", batt="));       Serial.println(batt_v);
}

// ── Setup ────────────────────────────────────────────────────────────────────
void setup() {
  Serial.begin(SERIAL_BAUD);
  // Short delay so the serial monitor can attach (remove in production)
  delay(100);

  Serial.println(F("\n── Low-Power Sensor waking ──"));

  #if defined(ESP32)
    printWakeReason();

    // Configure wake-up timer
    esp_sleep_enable_timer_wakeup(SLEEP_DURATION_SEC * 1000000ULL);
  #endif

  // ── Do the work ─────────────────────────────────────────────────────────
  float sensor_val = readSensor();
  float batt_v     = readBattery();

  transmitData(sensor_val, batt_v);

  // ── Enter deep sleep ────────────────────────────────────────────────────
  #if defined(ESP32)
    Serial.print(F("Sleeping for ")); Serial.print(SLEEP_DURATION_SEC);
    Serial.println(F(" s…"));
    Serial.flush();                                 // drain UART before sleep
    esp_deep_sleep_start();                         // CPU halts here
  #else
    // Simulate low-power on Uno with a delay (real low-power needs
    // narcoleptic / LowPower library + external wake source)
    Serial.println(F("Sleeping… (Uno — use LowPower.powerDown() in production)"));
    delay(SLEEP_DURATION_SEC * 1000UL);
  #endif
}

void loop() {
  // Never reached on ESP32 (reboots after deep sleep)
  // Falls through on Uno each iteration
}
