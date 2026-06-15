/*
 * Bluetooth Low Energy (BLE) Peripheral Template
 * ===============================================
 * Target boards:  Nano 33 BLE / Nano 33 BLE Sense / ESP32
 * Dependencies:   ArduinoBLE.h (Nano 33 boards) or
 *                 BLEDevice.h + BLE2902.h (ESP32 — NimBLE / Arduino BLE)
 *
 * Template placeholders are marked with {{UPPER_CASE}} markers.
 *
 * BLE Profile:
 *   Service UUID:   {{SERVICE_UUID}}
 *   Characteristic:  {{CHARACTERISTIC_UUID}}  (notify + read)
 */

#if defined(ARDUINO_ARCH_MBED)  // ── Nano 33 BLE path ─────────────────────────
  #include <ArduinoBLE.h>

  #define DEVICE_NAME        "{{DEVICE_NAME}}"        // e.g. "EnvSensor-01"
  #define SERVICE_UUID       "{{SERVICE_UUID}}"       // e.g. "181A" (Environmental Sensing)
  #define CHARACTERISTIC_UUID "{{CHARACTERISTIC_UUID}}" // e.g. "2A6E" (Temperature)

  BLEService        envService(SERVICE_UUID);
  BLEFloatCharacteristic tempChar(CHARACTERISTIC_UUID,
                                   BLERead | BLENotify);   // °C

  #define NOTIFY_INTERVAL  {{NOTIFY_INTERVAL}}  // ms between notifications

// ─────────────────────────────────────────────────────────────────────────────
#elif defined(ESP32)  // ── ESP32 path (Arduino BLE library) ──────────────────

  #include <BLEDevice.h>
  #include <BLEServer.h>
  #include <BLEUtils.h>
  #include <BLE2902.h>

  #define DEVICE_NAME          "{{DEVICE_NAME}}"
  #define SERVICE_UUID         "{{SERVICE_UUID}}"
  #define CHARACTERISTIC_UUID  "{{CHARACTERISTIC_UUID}}"
  #define NOTIFY_INTERVAL      {{NOTIFY_INTERVAL}}

  BLEServer*         pServer   = nullptr;
  BLECharacteristic* pCharTemp = nullptr;
  bool               deviceConnected = false;

  // ── Server callbacks (track connection state for low-power) ─────────────
  class ServerCallbacks : public BLEServerCallbacks {
    void onConnect(BLEServer* s) {
      deviceConnected = true;
      Serial.println(F("BLE client connected"));
    }
    void onDisconnect(BLEServer* s) {
      deviceConnected = false;
      Serial.println(F("BLE client disconnected — restarting advertising"));
      BLEDevice::startAdvertising();   // allow reconnection
    }
  };

// ─────────────────────────────────────────────────────────────────────────────
#else
  #error "Unsupported board — use Nano 33 BLE / Nano 33 BLE Sense / ESP32"
#endif

// ── Template Parameters ─────────────────────────────────────────────────────
#define SENSOR_PIN   {{SENSOR_PIN}}    // analog sensor input

// ── Sensor read (stub — replace with your sensor) ────────────────────────────
float readSensor() {
  // Replace with DHT, BME280, analog, etc.
  int raw = analogRead(SENSOR_PIN);
  // Map to a plausible temperature range (example)
  return raw * (50.0f / 1023.0f);   // 0–50 °C on 10-bit ADC
}

// ── Setup ────────────────────────────────────────────────────────────────────
void setup() {
  Serial.begin(115200);
  // delay(100);  // un-comment if using Nano 33 BLE (native USB needs time)

  Serial.println(F("\n── BLE Peripheral starting ──"));

  pinMode(SENSOR_PIN, INPUT);

#if defined(ARDUINO_ARCH_MBED)
  // ── Nano 33 BLE setup ─────────────────────────────────────────────────
  if (!BLE.begin()) {
    Serial.println(F("BLE init failed"));
    for (;;);
  }
  BLE.setLocalName(DEVICE_NAME);
  BLE.setAdvertisedService(envService);
  envService.addCharacteristic(tempChar);
  BLE.addService(envService);

  // Initial sensor value
  tempChar.writeValue(readSensor());

  BLE.advertise();
  Serial.println(F("BLE advertising…"));

#elif defined(ESP32)
  // ── ESP32 setup ──────────────────────────────────────────────────────
  BLEDevice::init(DEVICE_NAME);
  pServer = BLEDevice::createServer();
  pServer->setCallbacks(new ServerCallbacks());

  BLEService* pService = pServer->createService(SERVICE_UUID);
  pCharTemp = pService->createCharacteristic(
      CHARACTERISTIC_UUID,
      BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_NOTIFY
  );
  pCharTemp->addDescriptor(new BLE2902());    // enable notifications

  pService->start();
  BLEAdvertising* pAdv = BLEDevice::getAdvertising();
  pAdv->addServiceUUID(SERVICE_UUID);
  pAdv->setScanResponse(true);
  BLEDevice::startAdvertising();
  Serial.println(F("BLE advertising…"));
#endif
}

// ── Loop ─────────────────────────────────────────────────────────────────────
void loop() {
  static unsigned long last_notify_ms = 0;

#if defined(ARDUINO_ARCH_MBED)
  // Nano 33 BLE — BLE.poll() handles events
  BLE.poll();

  if (BLE.connected() && millis() - last_notify_ms >= NOTIFY_INTERVAL) {
    last_notify_ms = millis();
    float val = readSensor();
    tempChar.writeValue(val);
    Serial.print(F("Notified: ")); Serial.println(val);
  }

#elif defined(ESP32)
  // ESP32 — only notify when a client is connected (saves processing)
  if (deviceConnected && millis() - last_notify_ms >= NOTIFY_INTERVAL) {
    last_notify_ms = millis();
    float val = readSensor();
    pCharTemp->setValue(val);
    pCharTemp->notify();
    Serial.print(F("Notified: ")); Serial.println(val);
  }
#endif

  // Low-power hint: add a short delay to reduce loop spin, or use
  // esp_sleep_enable_timer_wakeup() + esp_light_sleep_start() on ESP32
  delay(10);
}
