#!/usr/bin/env python3
"""
Arduino Memory Estimator (Heuristic)
Estimates flash/RAM usage from code analysis without compiling.
Supports architecture-aware cost estimation for AVR, ESP32, SAMD, RP2040, nRF52.

Input:  JSON from sketch_analyzer.py or raw .ino file
Output: Estimated memory usage with architecture-appropriate optimization tips
"""

import json
import sys
import re


# ═══════════════════════════════════════════════════════════════════════════════
# Architecture family detection & capacities
# ═══════════════════════════════════════════════════════════════════════════════

ARCH_CAPACITIES = {
    # AVR family (8-bit Harvard architecture)
    "avr": {
        "uno":     {"flash": 32256,  "ram": 2048,  "eeprom": 1024},
        "nano":    {"flash": 30720,  "ram": 2048,  "eeprom": 1024},
        "mega":    {"flash": 253952, "ram": 8192,  "eeprom": 4096},
        "leonardo":{"flash": 28672,  "ram": 2560,  "eeprom": 1024},
        "micro":   {"flash": 28672,  "ram": 2560,  "eeprom": 1024},
    },
    # SAMD family (ARM Cortex-M0+)
    "samd": {
        "mkrwifi1010": {"flash": 262144, "ram": 32768},
        "mkrzero":     {"flash": 262144, "ram": 32768},
        "nano_33_iot": {"flash": 262144, "ram": 32768},
        "zero":        {"flash": 262144, "ram": 32768},
    },
    # ESP32 family (Xtensa / RISC-V)
    "esp32": {
        "esp32":   {"flash": 4194304, "ram": 327680, "psram": 4194304},
        "esp32s3": {"flash": 8388608, "ram": 524288, "psram": 8388608},
        "esp32c3": {"flash": 4194304, "ram": 409600},
        "esp32c6": {"flash": 4194304, "ram": 524288},
        "esp32s2": {"flash": 4194304, "ram": 327680},
    },
    # ESP8266
    "esp8266": {
        "generic":  {"flash": 1048576, "ram": 81920},
        "nodemcuv2": {"flash": 4194304, "ram": 81920},
        "d1_mini":   {"flash": 4194304, "ram": 81920},
    },
    # RP2040 / RP2350
    "rp2040": {
        "rpipico":   {"flash": 2097152, "ram": 270336},
        "rpipicow":  {"flash": 2097152, "ram": 270336},
        "rpipico2":  {"flash": 4194304, "ram": 532480},
    },
    # nRF52 family (ARM Cortex-M4F)
    "nrf52": {
        "nano33ble":   {"flash": 1048576, "ram": 262144},
        "feather52840":{"flash": 1048576, "ram": 262144},
    },
    # MegaAVR (ATmega4809 — Nano Every, Uno WiFi R2)
    "megaavr": {
        "nanoevery": {"flash": 49152, "ram": 6144, "eeprom": 256},
    },
    # Teensy (NXP i.MX RT1062)
    "teensy": {
        "teensy40": {"flash": 2031616, "ram": 1048576},
        "teensy41": {"flash": 8126464, "ram": 1048576},
    },
    # Renesas (Uno R4)
    "renesas_uno": {
        "unor4wifi":   {"flash": 262144, "ram": 32768},
        "unor4minima": {"flash": 262144, "ram": 32768},
    },
}

# Base overhead: Arduino core + bootloader
ARCH_BASE = {
    "avr":        {"flash": 450,   "ram": 10},
    "samd":       {"flash": 8000,  "ram": 2000},
    "esp32":      {"flash": 15000, "ram": 5000},   # FreeRTOS + WiFi stack included
    "esp8266":    {"flash": 35000, "ram": 30000},   # WiFi stack is heavy
    "rp2040":     {"flash": 12000, "ram": 4000},
    "nrf52":      {"flash": 8000,  "ram": 3000},
    "megaavr":    {"flash": 450,   "ram": 15},
    "teensy":     {"flash": 15000, "ram": 5000},
    "renesas_uno":{"flash": 10000, "ram": 4000},
}


# ═══════════════════════════════════════════════════════════════════════════════
# Library cost database — split by architecture family
# ═══════════════════════════════════════════════════════════════════════════════

# Default costs (used when no arch-specific entry exists)
LIB_COST_DEFAULT = {"flash": 500, "ram": 20}

# Costs are { "library_name.h": {"flash": N, "ram": N, "note": "..."} }
# AVR costs — small MCU, each byte counts
LIB_COSTS_AVR = {
    "Wire.h":                {"flash": 1800, "ram": 40},
    "SPI.h":                 {"flash": 800,  "ram": 32},
    "SoftwareSerial.h":      {"flash": 1200, "ram": 80},
    "Servo.h":               {"flash": 900,  "ram": 10,  "note": "+10B RAM per attached servo"},
    "SD.h":                  {"flash": 8000, "ram": 512, "note": "512B default buffer = 25% of Uno RAM"},
    "Adafruit_SSD1306.h":    {"flash": 4000, "ram": 1024,"note": "Framebuffer: 128×64=1024B (50% of Uno RAM!)"},
    "Adafruit_GFX.h":        {"flash": 3000, "ram": 0},
    "Adafruit_BME280.h":     {"flash": 2500, "ram": 40},
    "Adafruit_BMP280.h":     {"flash": 2000, "ram": 30},
    "DHT.h":                 {"flash": 600,  "ram": 10},
    "LiquidCrystal.h":       {"flash": 1500, "ram": 20},
    "LiquidCrystal_I2C.h":   {"flash": 2000, "ram": 30},
    "NewPing.h":             {"flash": 500,  "ram": 10},
    "Adafruit_NeoPixel.h":   {"flash": 1500, "ram": 40,  "note": "+3B RAM per pixel"},
    "FastLED.h":             {"flash": 5000, "ram": 100, "note": "+3B RAM per LED"},
    "WiFi.h":                {"flash": 20000,"ram": 3000,"note": "⚠️ WiFi stack — likely exceeds Uno flash"},
    "WiFiNINA.h":            {"flash": 20000,"ram": 3000},
    "PubSubClient.h":        {"flash": 2500, "ram": 600, "note": "MQTT: 128B+ pub buffer, 128B+ sub buffer"},
    "ArduinoJson.h":         {"flash": 3000, "ram": 300, "note": "Varies with document size"},
    "RF24.h":                {"flash": 4000, "ram": 100},
    "MFRC522.h":             {"flash": 3000, "ram": 100},
    "OneWire.h":             {"flash": 500,  "ram": 20},
    "DallasTemperature.h":   {"flash": 1200, "ram": 150},
    "RTClib.h":              {"flash": 1000, "ram": 50},
    "EEPROM.h":              {"flash": 200,  "ram": 0},
    "TFT_eSPI.h":            {"flash": 15000,"ram": 2000,"note": "Depends on display size"},
    "U8g2lib.h":             {"flash": 4000, "ram": 800, "note": "Depends on display"},
    "Adafruit_INA219.h":     {"flash": 800,  "ram": 20},
    "BH1750.h":              {"flash": 600,  "ram": 10},
    "Adafruit_TCS34725.h":   {"flash": 1500, "ram": 30},
    "VL53L0X.h":             {"flash": 1500, "ram": 30},
    "Adafruit_Sensor.h":     {"flash": 200,  "ram": 0,  "note": "Thin abstract base class"},
    "Ethernet.h":            {"flash": 8000, "ram": 512},
}

# ESP32 costs — WiFi/BT/FreeRTOS in base; libraries use IDF underneath
LIB_COSTS_ESP32 = {
    "Wire.h":                {"flash": 600,  "ram": 40},
    "SPI.h":                 {"flash": 400,  "ram": 32},
    "Adafruit_SSD1306.h":    {"flash": 3000, "ram": 1024,"note": "128×64 framebuffer"},
    "Adafruit_GFX.h":        {"flash": 2500, "ram": 0},
    "Adafruit_BME280.h":     {"flash": 2000, "ram": 40},
    "Adafruit_BMP280.h":     {"flash": 1500, "ram": 30},
    "DHT.h":                 {"flash": 500,  "ram": 10},
    "WiFi.h":                {"flash": 0,    "ram": 0,   "note": "Included in ESP32 base SDK"},
    "PubSubClient.h":        {"flash": 2000, "ram": 600, "note": "MQTT client buffers"},
    "ArduinoJson.h":         {"flash": 3000, "ram": 400, "note": "Varies with document size"},
    "Adafruit_NeoPixel.h":   {"flash": 1200, "ram": 50,  "note": "+3B per pixel"},
    "FastLED.h":             {"flash": 4000, "ram": 120, "note": "+3B per LED; uses RMT peripheral"},
    "SD.h":                  {"flash": 6000, "ram": 512},
    "SD_MMC.h":              {"flash": 4000, "ram": 512, "note": "Uses native SDMMC (no SPI)"},
    "TFT_eSPI.h":            {"flash": 10000,"ram": 5000,"note": "Depends on display resolution"},
    "U8g2lib.h":             {"flash": 3500, "ram": 800},
    "Adafruit_Sensor.h":     {"flash": 200,  "ram": 0},
    "Preferences.h":         {"flash": 2000, "ram": 100, "note": "NVS-backed key-value storage"},
    "LittleFS.h":            {"flash": 3000, "ram": 500, "note": "Flash filesystem"},
    "SPIFFS.h":              {"flash": 2000, "ram": 300, "note": "Deprecated; prefer LittleFS"},
    "WiFiManager.h":         {"flash": 5000, "ram": 2000,"note": "Captive portal + config storage"},
    "ESPAsyncWebServer.h":   {"flash": 8000, "ram": 4000,"note": "Async TCP + HTTP"},
    "ArduinoOTA.h":          {"flash": 3000, "ram": 1000},
    "ESPmDNS.h":             {"flash": 1500, "ram": 300},
    "AsyncTCP.h":            {"flash": 4000, "ram": 2000},
    "BLEDevice.h":           {"flash": 30000,"ram": 8000,"note": "BLE stack (~30KB flash)"},
    "OneWire.h":             {"flash": 400,  "ram": 20},
    "DallasTemperature.h":   {"flash": 1000, "ram": 150},
    "RF24.h":                {"flash": 3500, "ram": 100},
}

# RP2040 costs
LIB_COSTS_RP2040 = {
    "Wire.h":                {"flash": 500,  "ram": 40},
    "SPI.h":                 {"flash": 400,  "ram": 32},
    "Adafruit_SSD1306.h":    {"flash": 3000, "ram": 1024},
    "DHT.h":                 {"flash": 500,  "ram": 10},
    "Adafruit_NeoPixel.h":   {"flash": 1000, "ram": 50,  "note": "Uses PIO — efficient"},
    "WiFi.h":                {"flash": 0,    "ram": 0,   "note": "WiFi uses CYW43439 firmware; not a library cost"},
    "LittleFS.h":            {"flash": 3000, "ram": 400},
    "SD.h":                  {"flash": 5000, "ram": 400},
}

# SAMD costs (similar profile to RP2040 in many ways)
LIB_COSTS_SAMD = {
    "Wire.h":                {"flash": 600,  "ram": 40},
    "SPI.h":                 {"flash": 500,  "ram": 32},
    "Adafruit_SSD1306.h":    {"flash": 3000, "ram": 1024},
    "DHT.h":                 {"flash": 500,  "ram": 10},
    "WiFiNINA.h":            {"flash": 15000,"ram": 3000,"note": "External WiFi coprocessor firmware"},
    "SD.h":                  {"flash": 5000, "ram": 400},
}

# Map arch family → cost table
ARCH_COST_TABLE = {
    "avr":        LIB_COSTS_AVR,
    "megaavr":    LIB_COSTS_AVR,
    "esp32":      LIB_COSTS_ESP32,
    "esp8266":    LIB_COSTS_ESP32,     # Similar profile to ESP32
    "rp2040":     LIB_COSTS_RP2040,
    "samd":       LIB_COSTS_SAMD,
    "nrf52":      LIB_COSTS_SAMD,      # Similar ARM profile
    "renesas_uno": LIB_COSTS_SAMD,
    "teensy":     LIB_COSTS_ESP32,     # Teensy is powerful, ESP32-like overhead
}

# AVR-only runtime patterns (irrelevant for other architectures)
AVR_PATTERN_COSTS = {
    "Serial.begin":            {"flash": 1000, "ram": 64,  "note": "Hardware UART buffer"},
    "String class":            {"flash": 3000, "ram": 200, "note": "String = heap fragmentation risk on AVR"},
    "F() macro":               {"flash": 0,    "ram": -80, "note": "Saves ~80B RAM per 10 F() strings on AVR"},
}


# ═══════════════════════════════════════════════════════════════════════════════
# Architecture resolution
# ═══════════════════════════════════════════════════════════════════════════════

def resolve_arch(arch_fqbn: str) -> dict:
    """
    Resolve a board FQBN like 'esp32:esp32:esp32' into:
      { 'family': 'esp32', 'board': 'esp32', 'friendly': 'ESP32-DevKitC',
        'capacity': {flash, ram}, 'base': {flash, ram}, 'cost_table': dict }
    """
    parts = arch_fqbn.split(":") if ":" in arch_fqbn else [arch_fqbn]

    # Detect architecture family.
    # Priority: vendor (parts[0]) exact match first, then any part match.
    family = "avr"  # default fallback

    # Pass 1: check vendor (first part) against ARCH_CAPACITIES keys
    vendor = parts[0].lower()
    if vendor in ARCH_CAPACITIES:
        family = vendor

    # Pass 2: if vendor didn't match, check all parts for exact match
    if family == "avr":
        for cand in ARCH_CAPACITIES:
            for p in parts:
                if cand.lower() == p.lower():
                    family = cand
                    break
            if family == cand:
                break

    # Pass 3: substring match as last resort
    if family == "avr" and ":" in arch_fqbn:
        for cand in ARCH_CAPACITIES:
            if cand in arch_fqbn.lower():
                family = cand
                break

    # Resolve board variant within family. Pick the longest (most specific) match.
    family_boards = ARCH_CAPACITIES.get(family, ARCH_CAPACITIES["avr"])
    best_match = None
    best_score = -1  # 3=exact, 2=prefix, 1=substring
    best_len = 0
    for p in parts:
        p_lower = p.lower()
        for bk in family_boards:
            score = 0
            if p_lower == bk:
                score = 3  # Exact match
            elif p_lower.startswith(bk) or bk.startswith(p_lower):
                score = 2  # Prefix match
            elif bk in p_lower or p_lower in bk:
                score = 1  # Substring match

            if score > best_score or (score == best_score and len(bk) > best_len):
                best_score = score
                best_match = bk
                best_len = len(bk)

    # Fallback: use the first board in the family
    board_key = best_match if best_match else list(family_boards.keys())[0]

    capacity = family_boards.get(board_key, list(family_boards.values())[0])
    base = ARCH_BASE.get(family, ARCH_BASE["avr"])
    cost_table = ARCH_COST_TABLE.get(family, LIB_COSTS_AVR)

    # Build friendly name
    friendly_parts = [p.upper() for p in parts if p]
    friendly = "-".join(friendly_parts) if friendly_parts else arch_fqbn.upper()

    return {
        "family": family,
        "board_key": board_key,
        "friendly": friendly,
        "capacity": capacity,
        "base": base,
        "cost_table": cost_table,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# Estimation engine
# ═══════════════════════════════════════════════════════════════════════════════

def estimate_memory(includes: list, arch_fqbn: str = "arduino:avr:uno",
                    code_size: int = 0) -> dict:
    """Estimate flash and RAM based on included libraries and architecture."""
    arch = resolve_arch(arch_fqbn)
    family = arch["family"]
    cost_table = arch["cost_table"]

    flash = arch["base"]["flash"]
    ram = arch["base"]["ram"]
    capacity = arch["capacity"]
    breakdown = []

    for inc in includes:
        cost = cost_table.get(inc)
        if cost is None:
            cost = LIB_COST_DEFAULT
            note = "Unknown library — rough 500B flash + 20B RAM estimate"
        else:
            note = cost.get("note", "")

        f_cost = cost.get("flash", 0)
        r_cost = cost.get("ram", 0)
        flash += f_cost
        ram += r_cost

        breakdown.append({
            "library": inc,
            "flash_cost": f_cost,
            "ram_cost": r_cost,
            "note": note,
        })

    flash_pct = round(flash / capacity["flash"] * 100, 1)
    ram_pct  = round(ram / capacity["ram"] * 100, 1)

    return {
        "architecture": arch["friendly"],
        "arch_family": family,
        "estimated_flash": flash,
        "flash_capacity": capacity["flash"],
        "flash_pct": flash_pct,
        "estimated_ram": ram,
        "ram_capacity": capacity["ram"],
        "ram_pct": ram_pct,
        "breakdown": breakdown,
        "warnings": _generate_warnings(flash, ram, flash_pct, ram_pct, family),
        "optimization_tips": _generate_tips(includes, flash_pct, ram_pct, family, capacity),
    }


def _generate_warnings(flash, ram, flash_pct, ram_pct, family) -> list[str]:
    """Generate architecture-aware warnings."""
    warnings = []

    if flash_pct > 95:
        warnings.append(f"CRITICAL: Flash {flash_pct}% — upload WILL fail. Remove libraries or features.")
    elif flash_pct > 85:
        warnings.append(f"WARNING: Flash {flash_pct}% — near capacity. Future additions may not fit.")

    if family == "avr":
        if ram_pct > 75:
            warnings.append(f"CRITICAL: RAM {ram_pct}% — stack/heap collision risk on AVR. Use F() macros, PROGMEM.")
        elif ram_pct > 50:
            warnings.append(f"WARNING: RAM {ram_pct}% — monitor for heap fragmentation.")
        if ram > 1500:
            warnings.append("String-heavy AVR code → heap fragmentation → random crashes.")
    elif family in ("esp32", "esp8266", "rp2040", "teensy"):
        if ram_pct > 90:
            warnings.append(f"WARNING: RAM {ram_pct}% — near limit. Check for large allocations (display buffers, JSON docs).")
        if flash_pct > 90:
            warnings.append(f"WARNING: Flash {flash_pct}% — consider a board with larger flash.")
    elif ram_pct > 80:
        warnings.append(f"WARNING: RAM {ram_pct}% — approaching limit on {family}.")

    return warnings


def _generate_tips(includes, flash_pct, ram_pct, family, capacity) -> list[str]:
    """Generate architecture-appropriate optimization tips."""
    tips = []

    # ─── Universal tips ───
    if flash_pct > 75:
        tips.append("Remove unused #include lines — they still contribute to binary size.")

    # ─── AVR-specific tips ───
    if family == "avr":
        if ram_pct > 40:
            tips.append("Use F(\"...\") macro for ALL Serial.print string literals (saves ~80B RAM per 10 strings)")
            tips.append("Replace String class with fixed char[] buffers")
            tips.append("Move constant lookup tables to PROGMEM: const PROGMEM int table[] = {...}")
        if any("Adafruit_SSD1306" in inc for inc in includes):
            tips.append("128×32 OLED uses 512B framebuffer vs 1024B for 128×64 — halve your RAM usage")
        if "SD.h" in includes:
            tips.append("#define SD_BUFFER_SIZE 256 before #include <SD.h> to halve the 512B default buffer")

    # ─── ESP32-specific tips ───
    elif family == "esp32":
        if ram_pct > 60:
            tips.append("Use JsonDocument (stack) instead of DynamicJsonDocument (heap) for small JSON payloads")
            tips.append("Reduce display framebuffer: consider sprite-based partial updates instead of full buffer")
        if "BLEDevice.h" in includes:
            tips.append("BLE stack uses ~30KB flash + ~8KB RAM. Consider ESP-NOW for simpler P2P communication.")
        if any("Adafruit_SSD1306" in inc for inc in includes) and ram_pct > 50:
            tips.append("ESP32 has enough RAM; full-frame OLED buffer is fine. Consider TFT_eSPI for color displays.")

    # ─── ESP8266-specific tips ───
    elif family == "esp8266":
        tips.append("ESP8266 has limited free heap (~50KB). Minimize String class and dynamic allocation.")
        tips.append("Use WiFi.setSleepMode(WIFI_LIGHT_SLEEP) to reduce power without losing connectivity.")

    # ─── RP2040 tips ───
    elif family == "rp2040":
        if ram_pct > 50:
            tips.append("RP2040 SRAM is shared between cores. Keep per-core allocations lean.")
        tips.append("Use PIO for NeoPixel/WS2812 instead of bit-banging — zero CPU overhead, deterministic timing.")

    # ─── Flash-saving (all architectures) ───
    if any(inc in includes for inc in ["WiFi.h", "WiFiNINA.h"]):
        tips.append("Disable Serial debug prints in production: #define DEBUG 0 to guard Serial.print blocks")

    if any("PubSubClient" in inc for inc in includes):
        tips.append("Reduce MQTT buffer: #define MQTT_MAX_PACKET_SIZE 128 (default 256)")

    # ─── Remove tips that are already addressed in the code ───
    return tips[:8]  # Cap at 8 tips to avoid overwhelming


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    # Parse arguments: [json_file|-] [arch_fqbn]
    args = [a for a in sys.argv[1:] if not a.startswith("--")]

    if len(args) >= 1 and args[0] != "-":
        # Read from file
        with open(args[0], "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        # Read from stdin (piped input)
        data = json.loads(sys.stdin.read())

    includes = data.get("includes", [])
    arch_fqbn = args[1] if len(args) > 1 else "arduino:avr:uno"
    code_size = data.get("size_bytes", 0)

    result = estimate_memory(includes, arch_fqbn, code_size)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
