#!/usr/bin/env python3
"""
Circuit Reverse Engineering Engine
Takes sketch_analyzer.py JSON output → infers physical circuit connections.

Input:  JSON from sketch_analyzer.py (stdin or file)
Output: JSON with inferred connections, power requirements, pull-resistor hints
"""

import json
import sys
from collections import defaultdict


# ─── Device → default wiring patterns ───────────────────────────────────────

DEVICE_WIRING = {
    "DHT11/DHT22": {
        "pins": ["VCC → 5V/3.3V", "DATA → MCU GPIO (with 4.7k–10kΩ pull-up)", "GND → GND"],
        "pull_resistors": {"DATA": "4.7k–10kΩ to VCC"},
        "notes": ["Place 100nF capacitor near sensor VCC for stable readings"],
    },
    "DS18B20 Temperature Sensor": {
        "pins": ["VCC(red) → 3.3V/5V", "DATA(yellow) → MCU GPIO (4.7k pull-up to VCC)", "GND(black) → GND"],
        "pull_resistors": {"DATA": "4.7kΩ to VCC"},
        "notes": ["Multiple sensors share same DATA line (1-Wire bus)"],
    },
    "SSD1306 OLED 128x64/128x32": {
        "pins": ["VCC → 3.3V/5V", "GND → GND", "SDA → MCU SDA", "SCL → MCU SCL"],
        "notes": ["Default I2C address: 0x3C (0x3D on some modules)", "Check module for address jumper"],
    },
    "BME280 Temp/Humidity/Pressure": {
        "pins": ["VIN → 3.3V", "GND → GND", "SDA → MCU SDA", "SCL → MCU SCL"],
        "notes": ["I2C: 0x76 (SDO→GND) or 0x77 (SDO→VCC)", "SPI mode also available (CS, MOSI, MISO, SCK)"],
    },
    "BH1750 Light Sensor": {
        "pins": ["VCC → 3.3V", "GND → GND", "SDA → MCU SDA", "SCL → MCU SCL"],
        "notes": ["I2C: 0x23 (ADDR→LOW) or 0x5C (ADDR→HIGH)"],
    },
    "HC-SR04 / Ultrasonic Sensor": {
        "pins": ["VCC → 5V", "TRIG → MCU GPIO (OUTPUT)", "ECHO → MCU GPIO (INPUT)", "GND → GND"],
        "notes": [
            "⚠️ ECHO is 5V output — use 1kΩ+2kΩ voltage divider for 3.3V boards",
            "Min range: 2cm. Max reliable: ~3m indoor.",
        ],
    },
    "RC Servo Motor": {
        "pins": ["Signal → MCU GPIO (PWM)", "VCC(red) → External 5-6V PSU", "GND(brown) → Common GND"],
        "notes": [
            "⚠️ NEVER power servo from Arduino 5V pin — use external supply",
            "Add 470–1000μF capacitor across servo power rails",
            "Stall current can exceed 750mA per servo",
        ],
    },
    "Stepper Motor (4-wire)": {
        "pins": ["IN1 → MCU GPIO", "IN2 → MCU GPIO", "IN3 → MCU GPIO", "IN4 → MCU GPIO"],
        "notes": ["Driven via ULN2003/A4988/DRV8825", "Motor requires separate power supply"],
    },
    "SD Card Module": {
        "pins": ["VCC → 5V/3.3V", "GND → GND", "CS → MCU GPIO", "MOSI → MCU MOSI", "MISO → MCU MISO", "SCK → MCU SCK"],
        "notes": ["Format: FAT16 or FAT32. Max 32GB.", "file.close() REQUIRED after write."],
    },
    "WS2812/NeoPixel LED Strip": {
        "pins": ["VCC → External 5V (1 LED=60mA max)", "GND → Common GND", "DIN → MCU GPIO"],
        "notes": [
            "Add 300–500Ω resistor on DATA line (between MCU and first LED)",
            "Add 1000μF capacitor across strip power",
        ],
    },
    "GPS Module (NMEA)": {
        "pins": ["VCC → 3.3V/5V", "GND → GND", "TX → MCU RX (SoftwareSerial)", "RX → MCU TX (optional)"],
        "notes": ["9600 baud default", "Needs clear sky view", "First fix may take 1-2 minutes"],
    },
    "MQTT Client": {
        "pins": [],
        "notes": ["Software-only. Needs WiFi/Ethernet.", "Keepalive: 15-60s", "Call mqtt.loop() regularly."],
    },
    "WiFi": {
        "pins": [],
        "notes": ["Built-in on ESP32/ESP8266.", "External module (WiFiNINA/WiFi101) uses SPI."],
    },
    "nRF24L01 Radio Transceiver": {
        "pins": ["VCC → 3.3V (⚠️ NOT 5V!)", "GND → GND", "CE → MCU GPIO", "CSN → MCU GPIO",
                 "MOSI → MCU MOSI", "MISO → MCU MISO", "SCK → MCU SCK"],
        "notes": [
            "⚠️ 3.3V ONLY — 5V kills the chip",
            "Add 100μF capacitor across VCC/GND for stable operation",
        ],
    },
    "MFRC522 RFID Reader": {
        "pins": ["VCC → 3.3V", "GND → GND", "SDA(SS) → MCU GPIO", "MOSI → MCU MOSI",
                 "MISO → MCU MISO", "SCK → MCU SCK", "RST → MCU GPIO"],
        "notes": ["⚠️ 3.3V logic — 5V will damage it"],
    },
    "LCD 16x2/20x4 (HD44780)": {
        "pins": ["VSS → GND", "VDD → 5V", "VO → Potentiometer (contrast)", "RS → MCU GPIO",
                 "RW → GND", "EN → MCU GPIO", "D4 → MCU GPIO", "D5 → MCU GPIO",
                 "D6 → MCU GPIO", "D7 → MCU GPIO", "A → 5V (backlight)", "K → GND (backlight)"],
        "notes": ["I2C backpack (PCF8574) uses only 2 pins: SDA+SCL"],
    },
}


def infer_circuit(analysis: dict) -> dict:
    """Main inference engine: code analysis → circuit connections."""
    devices = analysis.get("inferred_devices", [])
    pin_usage = analysis.get("pin_usage", [])
    pin_defines = analysis.get("pin_defines", [])
    protocols = analysis.get("communication_protocols", [])
    includes = analysis.get("includes", [])

    connections = []
    power_notes = []
    warnings = []
    bom_items = []

    # ── Map each device to its pins ──
    for device in devices:
        lib = device.get("library", "")
        dev_name = device.get("device", "unknown")
        proto = device.get("protocol", "unknown")

        # Find device in wiring database
        wiring = DEVICE_WIRING.get(dev_name)
        if not wiring:
            # Try partial match
            for key in DEVICE_WIRING:
                if key.split("(")[0].strip().lower() in dev_name.lower():
                    wiring = DEVICE_WIRING[key]
                    dev_name = key
                    break

        if wiring:
            connections.append({
                "device": dev_name,
                "library": lib,
                "protocol": proto,
                "wiring": wiring.get("pins", []),
                "notes": wiring.get("notes", []),
            })
            bom_items.append({"device": dev_name, "quantity": 1, "notes": wiring.get("notes", [])})

            if "pull_resistors" in wiring:
                for signal, value in wiring["pull_resistors"].items():
                    connections.append({
                        "type": "pull_resistor",
                        "signal": signal,
                        "device": dev_name,
                        "value": value,
                    })

        # ── Voltage conflict detection ──
        if dev_name == "HC-SR04 / Ultrasonic Sensor" and "esp32" in analysis.get("file", "").lower():
            warnings.append("HC-SR04 ECHO is 5V → ESP32 is 3.3V. Add 1k+2k voltage divider on ECHO line.")

    # ── Infer power requirements ──
    servo_count = sum(1 for d in devices if "Servo" in d.get("device", ""))
    if servo_count > 0:
        power_notes.append(f"⚠️ {servo_count} servo(s) detected — use external 5-6V PSU (NOT Arduino 5V pin)")
        power_notes.append("Each servo can draw 750mA+ during stall. Add 1000μF cap across servo power.")

    if any("WS2812" in d.get("device", "") for d in devices):
        power_notes.append("NeoPixel strip needs external 5V supply (60mA/LED max)")

    if any("WiFi" in d.get("protocol", "") for d in devices):
        power_notes.append("WiFi TX current: 300-500mA peak. Use USB cable capable of 1A+.")

    # ── I2C bus analysis ──
    i2c_devices = [d for d in devices if d.get("protocol") in ["i2c", "i2c/spi"]]
    if len(i2c_devices) > 0:
        connections.append({
            "type": "bus",
            "bus": "I2C",
            "devices": [d["device"] for d in i2c_devices],
            "notes": [
                "Ensure all devices have different I2C addresses",
                "Add 4.7kΩ pull-up resistors on SDA and SCL if not present on modules",
            ],
        })

    # ── SPI bus analysis ──
    spi_devices_list = []
    for d in devices:
        dev = d.get("device", "")
        proto = d.get("protocol", "")
        if proto == "spi" or any(k in dev.lower() for k in ["sd card", "tft", "rfid", "nrf24", "rf24", "ethernet"]):
            spi_devices_list.append(d["device"])

    if spi_devices_list:
        connections.append({
            "type": "bus",
            "bus": "SPI",
            "devices": spi_devices_list,
            "notes": [
                "Each device needs its own CS (chip select) pin",
                f"Devices on SPI: {', '.join(spi_devices_list)}",
            ],
        })

    # ── Pin usage map ──
    pin_map = {}
    for usage in pin_usage:
        pin = usage.get("pin", "")
        for u in usage.get("usages", []):
            func = u.get("function", "")
            if func not in pin_map:
                pin_map[func] = []
            pin_map[func].append(pin)

    return {
        "connections": connections,
        "power_requirements": list(set(power_notes)),
        "warnings": warnings,
        "bom_candidates": bom_items,
        "buses": {
            "i2c": [d["device"] for d in i2c_devices],
            "spi": spi_devices_list,
            "protocols_detected": protocols,
        },
        "pin_summary": {
            "total_pins_used": len(pin_usage),
            "pins_by_function": pin_map,
            "pin_defines": pin_defines,
        },
    }


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            analysis = json.load(f)
    else:
        analysis = json.loads(sys.stdin.read())

    result = infer_circuit(analysis)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
