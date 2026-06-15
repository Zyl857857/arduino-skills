# Optimization Patterns — Memory, Power, Performance

> Reference for Module 5 (Prototype→Production).

## Memory Optimization (AVR Focus)

### 1. F() Macro for String Literals
```cpp
// ❌ RAM-heavy (string copied to RAM at boot)
Serial.println("Temperature reading complete.");

// ✅ RAM-efficient (string stays in flash)
Serial.println(F("Temperature reading complete."));
```
**Saves**: ~100 bytes RAM per 10 Serial.print strings on AVR.

### 2. PROGMEM for Lookup Tables
```cpp
// ❌ 100-entry lookup in RAM
const int sine_table[100] = {...};

// ✅ Stored in flash
const PROGMEM int sine_table[100] = {...};
int val = pgm_read_word(&sine_table[i]);
```

### 3. Replace String with char[]
```cpp
// ❌ String causes heap fragmentation
String message = "Sensor: " + String(value);

// ✅ Fixed buffer
char message[32];
snprintf(message, sizeof(message), "Sensor: %d", value);
```

### 4. Reduce Library Buffer Sizes (before #include)
```cpp
#define SD_BUFFER_SIZE 256   // Default is 512
#include <SD.h>
```

---

## Non-Blocking Patterns (Replace delay())

### Millis-Based Timing
```cpp
// ❌ Blocks everything for 5 seconds
delay(5000);

// ✅ Non-blocking equivalent
static unsigned long lastTime = 0;
if (millis() - lastTime >= 5000) {
    lastTime = millis();
    doSomething();
}
```

### State Machine Pattern
```cpp
enum State { IDLE, READING, PUBLISHING, SLEEPING };
State state = IDLE;

void loop() {
    switch(state) {
        case IDLE:
            if (millis() - lastTime >= INTERVAL) state = READING;
            break;
        case READING:
            readSensor();
            state = PUBLISHING;
            break;
        case PUBLISHING:
            if (mqtt.connected()) { publish(); state = SLEEPING; }
            break;
        case SLEEPING:
            enterDeepSleep();
            break;
    }
}
```

---

## Power Optimization

### Deep Sleep (ESP32)
```cpp
#define SLEEP_DURATION_SEC 300  // 5 minutes

void enterDeepSleep() {
    WiFi.disconnect(true);
    esp_sleep_enable_timer_wakeup(SLEEP_DURATION_SEC * 1000000ULL);
    esp_deep_sleep_start();
}
```

### Power Saving Checklist
- WiFi: disconnect and power down modem before sleep
- Sensors: power via GPIO pin (switch off during sleep) or use enable pin
- BLE: stop advertising before sleep
- Serial: flush before sleep to avoid garbled output on wake

---

## Robustness Patterns

### Sensor Init with Timeout
```cpp
bool initSensor() {
    unsigned long start = millis();
    while (!sensor.begin()) {
        if (millis() - start > 5000) {
            Serial.println(F("Sensor init timeout"));
            return false;
        }
        delay(100);
    }
    return true;
}
```

### WiFi Connection with Timeout
```cpp
WiFi.begin(ssid, password);
unsigned long start = millis();
while (WiFi.status() != WL_CONNECTED && millis() - start < 15000) {
    delay(500);
}
if (WiFi.status() != WL_CONNECTED) {
    // Fallback: use last known data, restart, etc.
}
```

### MQTT Reconnect with Backoff
```cpp
void reconnectMQTT() {
    static unsigned long lastAttempt = 0;
    static int attempt = 0;
    if (mqtt.connected()) { attempt = 0; return; }
    unsigned long delay_ms = min(1000UL << min(attempt, 6), 60000UL);
    if (millis() - lastAttempt >= delay_ms) {
        lastAttempt = millis();
        attempt++;
        if (mqtt.connect(clientId)) { attempt = 0; }
    }
}
```
