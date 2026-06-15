#!/usr/bin/env python3
"""
Bill of Materials (BOM) Generator
Takes circuit_reverse.py output → generates structured BOM with purchase guidance.

Input:  JSON from circuit_reverse.py (stdin or file)
Output: Markdown-formatted BOM or JSON
"""

import json
import sys

# ─── Device → typical price, supplier, and purchase links ────────────────────

PRICE_DB = {
    "DHT11/DHT22 Temperature & Humidity Sensor": {
        "model": "DHT22 / AM2302",
        "qty_per": "1 module",
        "est_price": "$2-4",
        "supplier": "Amazon/AliExpress/Adafruit",
        "note": "Get the 3-pin module with built-in pull-up resistor",
    },
    "SSD1306 OLED 128x64/128x32": {
        "model": "SSD1306 128x64 I2C OLED",
        "qty_per": "1 module",
        "est_price": "$3-5",
        "supplier": "Amazon/AliExpress",
        "note": "Blue+yellow or white. I2C version preferred (4 pins).",
    },
    "BME280 Temp/Humidity/Pressure": {
        "model": "BME280 Sensor Module",
        "qty_per": "1 module",
        "est_price": "$3-8",
        "supplier": "Amazon/AliExpress/Adafruit",
        "note": "Verify it's BME280 (not BMP280 which lacks humidity). I2C version.",
    },
    "BH1750 Light Sensor": {
        "model": "BH1750FVI / GY-302",
        "qty_per": "1 module",
        "est_price": "$2-3",
        "supplier": "AliExpress/Amazon",
        "note": "GY-302 breakout is the most common form factor.",
    },
    "HC-SR04 / Ultrasonic Sensor": {
        "model": "HC-SR04",
        "qty_per": "1 module",
        "est_price": "$1-2",
        "supplier": "Amazon/AliExpress",
        "note": "⚠️ For 3.3V boards: need 1k+2k voltage divider. Consider JSN-SR04T for outdoor/waterproof.",
    },
    "DS18B20 Temperature Sensor": {
        "model": "DS18B20",
        "qty_per": "1 sensor",
        "est_price": "$2-5",
        "supplier": "Amazon/AliExpress",
        "note": "Waterproof probe version recommended. Need 4.7k pull-up resistor.",
    },
    "RC Servo Motor": {
        "model": "SG90 (9g) or MG996R (55g)",
        "qty_per": "1 motor",
        "est_price": "$2-5 (SG90) / $5-8 (MG996R)",
        "supplier": "Amazon/AliExpress",
        "note": "MG996R has metal gears (stronger). External PSU required.",
    },
    "WS2812/NeoPixel LED Strip": {
        "model": "WS2812B LED Strip",
        "qty_per": "1 strip (30/60/144 LEDs/m)",
        "est_price": "$5-20 (depends on length)",
        "supplier": "Amazon/AliExpress/Adafruit",
        "note": "Each LED draws 60mA max at full white. Plan power accordingly.",
    },
    "SD Card Module": {
        "model": "MicroSD SPI Module",
        "qty_per": "1 module",
        "est_price": "$2-4",
        "supplier": "Amazon/AliExpress",
        "note": "Includes 3.3V regulator. Use name-brand microSD cards.",
    },
    "GPS Module (NMEA)": {
        "model": "NEO-6M / NEO-7M / NEO-8M",
        "qty_per": "1 module",
        "est_price": "$8-15",
        "supplier": "Amazon/AliExpress",
        "note": "Comes with ceramic antenna. First fix: 1-2 min outdoors.",
    },
    "nRF24L01 Radio Transceiver": {
        "model": "nRF24L01+ PA+LNA",
        "qty_per": "1 module",
        "est_price": "$1-3 (bare) / $3-6 (PA+LNA)",
        "supplier": "AliExpress/Amazon",
        "note": "⚠️ 3.3V ONLY. PA+LNA version draws 115mA during TX — needs dedicated 3.3V regulator.",
    },
    "MFRC522 RFID Reader": {
        "model": "MFRC522 + S50 card + key fob kit",
        "qty_per": "1 kit",
        "est_price": "$4-7",
        "supplier": "Amazon/AliExpress",
        "note": "Kit usually includes reader, 1 card, 1 key fob. ⚠️ 3.3V only.",
    },
    "LCD 16x2/20x4 (HD44780)": {
        "model": "1602 LCD + I2C backpack (PCF8574)",
        "qty_per": "1 set",
        "est_price": "$3-6",
        "supplier": "Amazon/AliExpress",
        "note": "Get with I2C backpack — uses only 2 pins instead of 6-10.",
    },
    "WiFiNINA Module": {
        "model": "WiFiNINA (u-blox NINA-W102)",
        "qty_per": "1 module (built-in on MKR WiFi 1010)",
        "est_price": "N/A (built-in)",
        "supplier": "N/A",
        "note": "Built into MKR WiFi 1010 and Nano 33 IoT.",
    },
    "WiFi": {
        "model": "ESP32 Built-in WiFi",
        "qty_per": "built-in",
        "est_price": "N/A (built-in)",
        "supplier": "N/A",
        "note": "Built into ESP32/ESP8266.",
    },
    "MQTT Client": {
        "model": "Software only",
        "qty_per": "N/A",
        "est_price": "$0",
        "supplier": "N/A",
        "note": "Uses PubSubClient library. No additional hardware needed.",
    },
    "I2C Device (generic)": {
        "model": "Various",
        "qty_per": "varies",
        "est_price": "varies",
        "supplier": "Various",
        "note": "Generic I2C device — check specific device for details.",
    },
}

# Common extras for any project
COMMON_EXTRAS = [
    {"item": "Breadboard (830-point)", "qty": 1, "price": "$3-5", "note": "For prototyping"},
    {"item": "Jumper wires (M-M / M-F / F-F)", "qty": "1 set", "price": "$3-5", "note": "Dupont ribbon cable set"},
    {"item": "USB cable", "qty": 1, "price": "$2-5", "note": "Match your board's USB connector type"},
    {"item": "4.7kΩ resistors (×10)", "qty": "1 pack", "price": "$1", "note": "For I2C pull-ups and one-wire sensors"},
    {"item": "10kΩ resistors (×10)", "qty": "1 pack", "price": "$1", "note": "For button pull-ups/downs"},
    {"item": "100nF ceramic capacitors (×10)", "qty": "1 pack", "price": "$2", "note": "Decoupling capacitors for sensor VCC"},
    {"item": "100μF electrolytic capacitor", "qty": 2, "price": "$1", "note": "For power rail filtering"},
]


def generate_bom(circuit_data: dict, fmt: str = "markdown") -> str:
    """Generate BOM from circuit inference data."""
    candidates = circuit_data.get("bom_candidates", [])
    power_reqs = circuit_data.get("power_requirements", [])
    warnings = circuit_data.get("warnings", [])

    items = []
    seen = set()

    for c in candidates:
        dev_name = c.get("device", "Unknown")
        if dev_name in seen:
            continue
        seen.add(dev_name)

        pricing = PRICE_DB.get(dev_name, {
            "model": dev_name,
            "qty_per": "1",
            "est_price": "TBD",
            "supplier": "Various",
            "note": "",
        })

        items.append({
            "device": dev_name,
            "model": pricing["model"],
            "quantity": c.get("quantity", 1),
            "unit": pricing["qty_per"],
            "est_price": pricing["est_price"],
            "supplier": pricing["supplier"],
            "note": pricing["note"],
        })

    if fmt == "markdown":
        return _format_markdown(items, power_reqs, warnings, circuit_data)
    return json.dumps({
        "items": items,
        "power_requirements": power_reqs,
        "warnings": warnings,
        "common_extras": COMMON_EXTRAS,
    }, indent=2, ensure_ascii=False)


def _format_markdown(items, power_reqs, warnings, circuit_data) -> str:
    lines = ["# Bill of Materials\n"]
    lines.append(f"**Auto-generated from code analysis**\n")

    # Bus summary
    buses = circuit_data.get("buses", {})
    if buses.get("i2c"):
        lines.append(f"I2C Devices: {', '.join(buses['i2c'])}")
    if buses.get("spi"):
        lines.append(f"SPI Devices: {', '.join(buses['spi'])}")
    if buses.get("protocols_detected"):
        lines.append(f"Protocols: {', '.join(buses['protocols_detected'])}")
    lines.append("")

    # Main items
    lines.append("## Core Components\n")
    lines.append("| # | Component | Model | Qty | Est. Price | Supplier | Notes |")
    lines.append("|---|-----------|-------|-----|------------|----------|-------|")
    total = 0
    for i, item in enumerate(items, 1):
        supplier = item["supplier"]
        note = item.get("note", "")
        lines.append(f"| {i} | {item['device']} | {item['model']} | {item['quantity']} | {item['est_price']} | {supplier} | {note} |")

    lines.append("")

    # Common extras
    lines.append("## Common Extras (for any project)\n")
    lines.append("| # | Item | Qty | Price | Note |")
    lines.append("|---|------|-----|-------|------|")
    for i, extra in enumerate(COMMON_EXTRAS, 1):
        lines.append(f"| {i} | {extra['item']} | {extra['qty']} | {extra['price']} | {extra['note']} |")

    # Warnings
    if warnings:
        lines.append("\n## ⚠️ Warnings\n")
        for w in warnings:
            lines.append(f"- {w}")

    # Power notes
    if power_reqs:
        lines.append("\n## ⚡ Power Requirements\n")
        for p in power_reqs:
            lines.append(f"- {p}")

    lines.append(f"\n---\n*BOM generated from {circuit_data.get('pin_summary', {}).get('pin_defines', [])} pin definitions*")
    return "\n".join(lines)


def main():
    if len(sys.argv) > 1:
        if sys.argv[1] == "--json":
            if len(sys.argv) > 2:
                with open(sys.argv[2], "r", encoding="utf-8") as f:
                    data = json.load(f)
            else:
                data = json.loads(sys.stdin.read())
            print(generate_bom(data, "json"))
        else:
            with open(sys.argv[1], "r", encoding="utf-8") as f:
                data = json.load(f)
            print(generate_bom(data, "markdown"))
    else:
        data = json.loads(sys.stdin.read())
        print(generate_bom(data, "markdown"))


if __name__ == "__main__":
    main()
