# Library Compatibility Matrix

> Cross-architecture and cross-library conflict database for Module 4 pre-compile warnings.

## ESP32 Specific Conflicts

| Library | Conflict With | Issue | Workaround |
|---------|--------------|-------|------------|
| Servo.h | ESP32 architecture | NOT compatible with ESP32 | Use ESP32Servo library instead |
| Servo.h | AnalogWrite (ESP32) | LEDC timer conflict | Use ESP32Servo's built-in PWM |
| DHT.h | Deep Sleep | DHT22 needs 2s warm-up after wake | Add delay(2000) before first read |
| DHT.h | WiFi (active TX) | Timing-critical one-wire protocol disrupted | Read DHT when WiFi is idle |
| WiFi.h | ADC2 pins (many) | ADC2 unavailable when WiFi active | Use ADC1 pins (GPIO 32-39) |
| WiFi.h + PubSubClient.h | Deep Sleep | MQTT keepalive broken during sleep | Reconnect MQTT after wake |
| SD_MMC.h | SD.h | Two SD libraries conflict | Use only one; SD_MMC for built-in slot |
| BluetoothSerial.h | WiFi | Shared radio — BT reduces WiFi bandwidth | Acceptable for MQTT, avoid large HTTP |
| TFT_eSPI.h | Other SPI devices | TFT_eSPI hogs SPI bus in async mode | Use transaction-based SPI sharing |

## AVR (Uno/Nano/Mega) Specific Conflicts

| Library | Conflict With | Issue | Workaround |
|---------|--------------|-------|------------|
| Servo.h | PWM on pins 9, 10 | Servo uses Timer1 — disables PWM on 9 & 10 | Use pins 3, 5, 6, 11 for PWM |
| Tone.h | Servo.h | Both use Timer2 (on some boards) | Use hardware PWM for tones |
| SoftwareSerial.h | Servo.h | Both use Timer1 | Use hardware Serial (pins 0,1) or AltSoftSerial |
| SD.h | RAM usage | SD.h buffer = 512B (25% of Uno RAM) | #define SD_BUFFER_SIZE 256 |
| Adafruit_SSD1306 | RAM usage | 128x64 buffer = 1024B (50% of Uno RAM!) | Use 128x32 OLED (512B) or SPI version |
| Wire.h | RAM usage | I2C buffer default 32B | Acceptable; increase only if needed |
| Ethernet.h | SD.h (W5100/W5200) | Shared SPI — CS conflict if both use pin 10 | Use pin 4 for SD, pin 10 for Ethernet |

## Library-to-Library Conflicts (All Architectures)

| Library A | Library B | Issue | Resolution |
|-----------|-----------|-------|------------|
| IRremote | NeoPixel / FastLED | Both need precise interrupt timing | Disable IR receive during LED updates |
| RF24 | SPI Ethernet | Both share SPI bus | Use separate CS pins; SPI transactions |
| NewPing | SoftwareSerial | NewPing uses interrupts that disrupt SoftwareSerial timing | Use hardware Serial |
| DallasTemperature | OneWire (bus devices) | Multiple DS18B20 sensors on same bus = OK | OneWire bus can handle many devices |
| Adafruit_BME280 | Adafruit_BMP280 | Different libraries for different sensors | OK — different I2C addresses |
| Adafruit_BME280 | SparkFun_BME280 | Two BME280 libraries conflict | Only install ONE BME280 library |

## Library Version Compatibility

| Library | Breaking Version | What Changed |
|---------|-----------------|--------------|
| Adafruit_BME280 | v2.0+ | Constructor changed; readTemperature() return type changed |
| Adafruit_SSD1306 | v2.0+ | display.begin() now requires different arguments |
| DHT sensor library | v1.4+ | New unified-sensor API requires Adafruit_Sensor.h |
| ArduinoJson | v6 → v7 | StaticJsonDocument → JsonDocument; serializeJson() API changed |
| ESP32Servo | v1.0+ | Different attach() signature from standard Servo.h |
| FastLED | v3.4+ | New color namespace; CRGB::HTMLColorCode added |
| TFT_eSPI | v2.5+ | User_Setup.h location changed; SPIFFS font support |
