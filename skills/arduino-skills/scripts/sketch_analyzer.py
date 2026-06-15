#!/usr/bin/env python3
"""
Arduino Sketch Analyzer — Proof of Concept
Parses an .ino file and extracts:
  - Included libraries (#include)
  - Pin definitions and usage (pinMode, digitalWrite, analogRead, etc.)
  - Communication protocols in use (Wire/SPI/Serial/SoftwareSerial)
  - Sensor/actuator hints from library names and variable names
  - Control structures (delay, millis-based timing, interrupts)
Output: JSON structured analysis
"""

import re
import json
import sys
from pathlib import Path
from collections import defaultdict


# ─── Known library → device mappings ────────────────────────────────────────
LIBRARY_HINTS = {
    "DHT.h":          {"device": "DHT11/DHT22 Temperature & Humidity Sensor", "protocol": "one-wire"},
    "DHT_U.h":        {"device": "DHT11/DHT22 (Unified Sensor)",         "protocol": "one-wire"},
    "Adafruit_Sensor.h": {"device": "Adafruit Unified Sensor (base class)", "protocol": "varies"},
    "LiquidCrystal.h":   {"device": "LCD 16x2 / 20x4 (HD44780)",           "protocol": "parallel-4bit/8bit"},
    "LiquidCrystal_I2C.h":{"device": "LCD with I2C backpack (PCF8574)",    "protocol": "i2c"},
    "Servo.h":           {"device": "RC Servo Motor",                       "protocol": "pwm"},
    "Stepper.h":         {"device": "Stepper Motor (4-wire)",               "protocol": "gpio-step"},
    "AccelStepper.h":    {"device": "Stepper Motor (advanced driver)",      "protocol": "step/dir"},
    "WiFi.h":            {"device": "ESP8266/ESP32 Built-in WiFi",          "protocol": "wifi"},
    "WiFiNINA.h":        {"device": "WiFiNINA Module (MKR WiFi 1010/etc)",  "protocol": "spi"},
    "WiFi101.h":          {"device": "WiFi101 Module",                       "protocol": "spi"},
    "Ethernet.h":        {"device": "Ethernet Shield (W5100/W5200/W5500)",  "protocol": "spi"},
    "SD.h":              {"device": "SD Card Module",                        "protocol": "spi"},
    "SPI.h":             {"device": "SPI Device (generic)",                  "protocol": "spi"},
    "Wire.h":            {"device": "I2C Device (generic)",                  "protocol": "i2c"},
    "SoftwareSerial.h":  {"device": "Software Serial Device",                "protocol": "uart-sw"},
    "Adafruit_SSD1306.h":{"device": "SSD1306 OLED 128x64/128x32",          "protocol": "i2c"},
    "Adafruit_GFX.h":    {"device": "GFX-compatible Display",               "protocol": "varies"},
    "Adafruit_BME280.h": {"device": "BME280 Temp/Humidity/Pressure",       "protocol": "i2c/spi"},
    "Adafruit_BMP280.h": {"device": "BMP280 Temp/Pressure",                "protocol": "i2c/spi"},
    "Adafruit_MPU6050.h":{"device": "MPU6050 6-axis IMU",                  "protocol": "i2c"},
    "OneWire.h":         {"device": "OneWire Device (DS18B20 etc)",        "protocol": "one-wire"},
    "DallasTemperature.h":{"device": "DS18B20 Temperature Sensor",         "protocol": "one-wire"},
    "IRremote.h":        {"device": "IR Remote Receiver/Emitter",          "protocol": "ir"},
    "TinyGPS++.h":       {"device": "GPS Module (NMEA)",                   "protocol": "uart"},
    "NeoPixel.h":        {"device": "WS2812/NeoPixel LED Strip",           "protocol": "one-wire-timed"},
    "Adafruit_NeoPixel.h":{"device": "WS2812/NeoPixel LED Strip",          "protocol": "one-wire-timed"},
    "FastLED.h":         {"device": "Addressable LED Strip (various)",      "protocol": "spi-like"},
    "RF24.h":            {"device": "nRF24L01 Radio Transceiver",           "protocol": "spi"},
    "MFRC522.h":         {"device": "RC522 RFID Reader",                    "protocol": "spi"},
    "HCSR04.h":          {"device": "HC-SR04 Ultrasonic Distance Sensor",   "protocol": "gpio-trigger-echo"},
    "NewPing.h":         {"device": "HC-SR04 / Ultrasonic Sensor",          "protocol": "gpio-trigger-echo"},
    "ArduinoJson.h":     {"device": "(JSON data processing library)",       "protocol": "none"},
    "PubSubClient.h":    {"device": "MQTT Client",                          "protocol": "wifi/eth"},
    "Blynk.h":           {"device": "Blynk IoT Platform Client",           "protocol": "wifi/eth"},
    "ThingSpeak.h":      {"device": "ThingSpeak IoT Platform Client",      "protocol": "wifi/eth"},
    "WiFiManager.h":     {"device": "WiFiManager (captive portal config)",  "protocol": "wifi"},
    "ESPAsyncWebServer.h":{"device": "Async Web Server (ESP)",              "protocol": "wifi"},
    "ArduinoOTA.h":      {"device": "OTA Update (ESP)",                     "protocol": "wifi"},
    "EEPROM.h":          {"device": "Internal EEPROM Storage",              "protocol": "none"},
    "Preferences.h":     {"device": "ESP32 NVS Preferences Storage",        "protocol": "none"},
    "LittleFS.h":        {"device": "LittleFS Filesystem (ESP)",           "protocol": "spi-flash"},
    "SPIFFS.h":          {"device": "SPIFFS Filesystem (ESP)",             "protocol": "spi-flash"},
    "TFT_eSPI.h":        {"device": "TFT Display (ILI9341/ST7735 etc)",    "protocol": "spi"},
    "U8g2lib.h":         {"device": "OLED/LCD via U8g2 (various)",         "protocol": "i2c/spi"},
    "Adafruit_INA219.h": {"device": "INA219 Current/Power Sensor",         "protocol": "i2c"},
    "Adafruit_ADS1X15.h":{"device": "ADS1015/ADS1115 ADC",                "protocol": "i2c"},
    "Adafruit_PWMServoDriver.h": {"device": "PCA9685 PWM Driver",          "protocol": "i2c"},
    "Adafruit_TCS34725.h":{"device": "TCS34725 Color Sensor",             "protocol": "i2c"},
    "BH1750.h":           {"device": "BH1750 Light Sensor",                "protocol": "i2c"},
    "VL53L0X.h":          {"device": "VL53L0X ToF Distance Sensor",        "protocol": "i2c"},
    "Adafruit_MLX90614.h":{"device": "MLX90614 IR Temperature Sensor",    "protocol": "i2c"},
    "MAX30100_PulseOximeter.h": {"device": "MAX30100 Pulse Oximeter",     "protocol": "i2c"},
}


# ─── Pin function patterns ──────────────────────────────────────────────────
PIN_FUNCTIONS = [
    ("digital_output", re.compile(r"pinMode\s*\(\s*(\w+)\s*,\s*OUTPUT\s*\)")),
    ("digital_input",  re.compile(r"pinMode\s*\(\s*(\w+)\s*,\s*INPUT\s*\)")),
    ("input_pullup",   re.compile(r"pinMode\s*\(\s*(\w+)\s*,\s*INPUT_PULLUP\s*\)")),
    ("analog_input",   re.compile(r"analogRead\s*\(\s*(\w+)\s*\)")),
    ("analog_write",   re.compile(r"analogWrite\s*\(\s*(\w+)\s*,")),
    ("digital_write",  re.compile(r"digitalWrite\s*\(\s*(\w+)\s*,")),
    ("digital_read",   re.compile(r"digitalRead\s*\(\s*(\w+)\s*\)")),
    ("tone",           re.compile(r"tone\s*\(\s*(\w+)\s*,")),
    ("no_tone",        re.compile(r"noTone\s*\(\s*(\w+)\s*\)")),
    ("pulse_in",       re.compile(r"pulseIn\s*\(\s*(\w+)\s*,")),
    ("attach_interrupt", re.compile(r"attachInterrupt\s*\(\s*(?:digitalPinToInterrupt\s*\(\s*)?(\w+)")),
    ("servo_attach",   re.compile(r"(\w+)\.attach\s*\(\s*(\w+)\s*\)")),
]


def extract_pin_usage(code: str) -> list[dict]:
    """Extract all pin usages from the Arduino code."""
    pin_map = defaultdict(list)
    for category, pattern in PIN_FUNCTIONS:
        for match in pattern.finditer(code):
            groups = match.groups()
            if category == "servo_attach":
                servo_name, pin = groups
                pin_map[pin].append({"function": category, "servo": servo_name})
            else:
                pin = groups[0]
                pin_map[pin].append({"function": category})
    return [{"pin": pin, "usages": usages} for pin, usages in pin_map.items()]


def extract_pin_defines(code: str) -> list[dict]:
    """Extract pin constant definitions like #define LED_PIN 13."""
    defines = []
    pattern = re.compile(r"#define\s+(\w+)\s+(\w+|\d+)")
    for match in pattern.finditer(code):
        name = match.group(1)
        value = match.group(2)
        # Only capture pin-like defines
        if any(kw in name.upper() for kw in ["PIN", "LED", "BUTTON", "SENSOR", "RELAY",
                                               "MOTOR", "SERVO", "BUZZER", "SWITCH",
                                               "TRIG", "ECHO", "SDA", "SCL", "MOSI",
                                               "MISO", "SCK", "SS", "CS", "RST", "IRQ",
                                               "RX", "TX", "EN", "PWM", "ADC"]):
            defines.append({"name": name, "value": value})
    return defines


def extract_communication(code: str) -> list[str]:
    """Detect which communication protocols are used."""
    protocols = set()
    checks = [
        ("i2c",      re.compile(r"Wire\.(begin|beginTransmission|requestFrom|write|read|endTransmission)")),
        ("spi",      re.compile(r"SPI\.(begin|transfer|beginTransaction|endTransaction)")),
        ("uart-sw",  re.compile(r"SoftwareSerial\s+(\w+)")),
        ("uart",     re.compile(r"Serial(1|2|3)?\.(begin|print|println|write|read|available|parseInt|parseFloat)")),
        ("uart-hw",  re.compile(r"Serial1\.(begin|print|write|read|available)")),
        ("uart-hw",  re.compile(r"Serial2\.(begin|print|write|read|available)")),
        ("one-wire", re.compile(r"OneWire\s+(\w+)")),
        ("ir",       re.compile(r"Ir(receive|send|Receiver|Sender)")),
        ("can",      re.compile(r"(CAN\.|CAN0\.|CAN1\.|MCP_CAN)")),
    ]
    for proto, pat in checks:
        if pat.search(code):
            protocols.add(proto)
    return sorted(protocols)


def extract_control_patterns(code: str) -> list[str]:
    """Identify timing and control patterns."""
    patterns = []
    if re.search(r"delay\s*\(\s*\d{3,}\s*\)", code):
        patterns.append("blocking_delay (long)")
    if re.search(r"millis\s*\(\s*\)", code):
        patterns.append("millis-based timing")
    if re.search(r"micros\s*\(\s*\)", code):
        patterns.append("micros-based timing")
    if re.search(r"attachInterrupt", code):
        patterns.append("hardware_interrupt")
    if re.search(r"ISR\s*\(|PCINT", code):
        patterns.append("pin_change_interrupt")
    if re.search(r"sleep_mode|set_sleep_mode|LowPower\.", code):
        patterns.append("power_management")
    if re.search(r"watchdog|wdt_enable|WDT", code):
        patterns.append("watchdog")
    if re.search(r"EEPROM\.(read|write|put|get|update)", code):
        patterns.append("eeprom_storage")
    if re.search(r"state\s*=|enum\s+\w+_state|switch\s*\(\s*\w*state\w*\)", code, re.IGNORECASE):
        patterns.append("state_machine")
    return patterns


def extract_variable_hints(code: str) -> list[str]:
    """Infer sensor/actuator hints from variable names."""
    hints = set()
    # Match known library class names followed by a variable name
    # Pattern: ClassName variableName (captures variable name)
    known_classes = [
        r"Adafruit_\w+", r"DHT\w*", r"BH1750", r"Servo", r"LiquidCrystal\w*",
        r"Stepper\w*", r"AccelStepper", r"WiFi\w*", r"Ethernet\w*", r"SD\w*",
        r"OneWire", r"DallasTemperature", r"IRrecv", r"IRsend", r"TinyGPS\w*",
        r"NeoPixel", r"CRGB", r"FastLED", r"RF24", r"MFRC522",
        r"HCSR04", r"NewPing", r"PubSubClient", r"Blynk", r"WiFiManager",
        r"ArduinoOTA", r"ESPAsyncWebServer", r"AsyncWebSocket", r"TFT_eSPI",
        r"U8G2\w*", r"ESP32Time", r"AsyncMqttClient",
    ]
    for cls in known_classes:
        pattern = re.compile(rf"\b{cls}\s+(\w+)")
        for match in pattern.finditer(code):
            hints.add(match.group(1))
    return sorted(hints)


def analyze_sketch(filepath: str) -> dict:
    """Main analysis entry point. Returns structured JSON."""
    path = Path(filepath)
    if not path.exists():
        return {"error": f"File not found: {filepath}"}
    if path.suffix.lower() not in (".ino", ".cpp", ".h"):
        return {"error": f"Not an Arduino source file: {path.suffix}"}

    code = path.read_text(encoding="utf-8", errors="replace")

    # Extract #include directives
    includes = re.findall(r'#include\s+[<"]([^>"]+)[>"]', code)

    # Map libraries to known devices
    devices = []
    for inc in includes:
        if inc in LIBRARY_HINTS:
            devices.append({"library": inc, **LIBRARY_HINTS[inc]})
        else:
            devices.append({"library": inc, "device": "unknown", "protocol": "unknown"})

    result = {
        "file": str(path.absolute()),
        "size_bytes": path.stat().st_size,
        "includes": includes,
        "inferred_devices": devices,
        "pin_defines": extract_pin_defines(code),
        "pin_usage": extract_pin_usage(code),
        "communication_protocols": extract_communication(code),
        "control_patterns": extract_control_patterns(code),
        "device_instances": extract_variable_hints(code),
    }

    return result


def main():
    if len(sys.argv) < 2:
        print("Usage: python sketch_analyzer.py <sketch.ino>", file=sys.stderr)
        print("Outputs JSON analysis of the Arduino sketch.", file=sys.stderr)
        sys.exit(1)

    result = analyze_sketch(sys.argv[1])
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
