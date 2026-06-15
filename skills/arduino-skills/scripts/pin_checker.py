#!/usr/bin/env python3
"""
Arduino Pin Conflict Checker
Detects pin conflicts based on board architecture rules from pin-conflict-matrix.md
Input: JSON from sketch_analyzer.py + architecture
Output: List of warnings and errors
"""

import json
import sys


# ─── Architecture definitions ────────────────────────────────────────────────

ARCH_RULES = {
    "avr:uno": {
        "name": "Arduino Uno / Nano (ATmega328P)",
        "voltage": "5V",
        "max_pins": {"digital": 14, "analog": 6},
        "reserved_pins": {
            0: {"reason": "UART RX — used by USB-Serial", "severity": "warning"},
            1: {"reason": "UART TX — used by USB-Serial", "severity": "warning"},
        },
        "spi_pins": [10, 11, 12, 13],
        "i2c_pins": ["A4", "A5"],
        "servo_timer_pins": [9, 10],
        "servo_timer_note": "Servo library disables PWM on pins 9 & 10 (Timer1)",
        "builtin_led": 13,
        "led_note": "Pin 13 has 1kΩ pull-up resistor for built-in LED",
        "adc_bits": 10,
    },
    "avr:mega": {
        "name": "Arduino Mega 2560 (ATmega2560)",
        "voltage": "5V",
        "max_pins": {"digital": 54, "analog": 16},
        "reserved_pins": {
            0: {"reason": "Serial0 RX", "severity": "warning"},
            1: {"reason": "Serial0 TX", "severity": "warning"},
        },
        "spi_pins": [50, 51, 52, 53],
        "i2c_pins": [20, 21],
        "servo_timer_note": "Servo works on most pins (many timers available)",
        "builtin_led": 13,
        "adc_bits": 10,
    },
    "esp32:standard": {
        "name": "ESP32",
        "voltage": "3.3V",
        "max_pins": {"digital": 34},
        "reserved_pins": {
            6: {"reason": "Internal SPI flash — DO NOT USE", "severity": "error"},
            7: {"reason": "Internal SPI flash — DO NOT USE", "severity": "error"},
            8: {"reason": "Internal SPI flash — DO NOT USE", "severity": "error"},
            9: {"reason": "Internal SPI flash — DO NOT USE", "severity": "error"},
            10: {"reason": "Internal SPI flash — DO NOT USE", "severity": "error"},
            11: {"reason": "Internal SPI flash — DO NOT USE", "severity": "error"},
        },
        "input_only_pins": [34, 35, 36, 39],
        "adc2_pins": [0, 2, 4, 12, 13, 14, 15, 25, 26, 27],
        "adc1_pins": [32, 33, 34, 35, 36, 37, 38, 39],
        "boot_strapping": {
            0:  {"state": "HIGH", "reason": "LOW = download mode"},
            2:  {"state": "LOW/FLOAT", "reason": "HIGH may affect boot"},
            5:  {"state": "HIGH", "reason": "SPI flash voltage config"},
            12: {"state": "LOW", "reason": "MTDI — HIGH may fail boot"},
            15: {"state": "HIGH", "reason": "MTDO — LOW may affect boot"},
        },
        "spi_pins": {"MOSI": 23, "MISO": 19, "SCK": 18, "SS": 5},
        "i2c_pins": {"SDA": 21, "SCL": 22},
        "adc_bits": 12,
        "dac_pins": [25, 26],
    },
    "esp8266:nodemcu": {
        "name": "ESP8266 (NodeMCU / Wemos D1 Mini)",
        "voltage": "3.3V",
        "max_pins": {"digital": 11},
        "reserved_pins": {
            1: {"reason": "TX0 — debug output at boot. Use with caution.", "severity": "warning"},
            3: {"reason": "RX0 — USB-Serial. Use with caution.", "severity": "warning"},
        },
        "adc_voltage_max": 1.0,
        "adc_note": "ADC is 0-1V only! Use voltage divider for 3.3V signals.",
        "boot_strapping": {
            0:  {"state": "HIGH", "reason": "LOW = flash mode"},
            2:  {"state": "HIGH", "reason": "LOW = boot failure"},
            15: {"state": "LOW",  "reason": "HIGH = boot failure (has internal pulldown)"},
        },
        "spi_pins": {"MOSI": 13, "MISO": 12, "SCK": 14, "SS": 15},
        "i2c_pins": {"SDA": 4, "SCL": 5},
        "adc_bits": 10,
    },
    "samd21:mkr": {
        "name": "Arduino MKR / SAMD21",
        "voltage": "3.3V",
        "voltage_note": "WARNING: ALL GPIO is 3.3V. 5V input WILL DAMAGE the board.",
        "max_pins": {"digital": 22},
        "spi_pins": {"MOSI": 8, "MISO": 10, "SCK": 9},
        "i2c_pins": {"SDA": 11, "SCL": 12},
        "adc_bits": 12,
        "dac_pins": [15],
    },
    "rp2040:pico": {
        "name": "Raspberry Pi Pico (RP2040)",
        "voltage": "3.3V",
        "voltage_note": "WARNING: NOT 5V tolerant. All GPIO is 3.3V.",
        "max_pins": {"digital": 26},
        "adc_pins": [26, 27, 28, 29],
        "adc_note": "Only GP26-GP29 have ADC. No built-in voltage reference.",
        "adc_bits": 12,
        "spi_pins": {"default": [16, 17, 18, 19]},
        "i2c_pins": {"default": [4, 5]},
        "pio_note": "All GPIO can be remapped via PIO. No fixed pin assignments.",
    },
}


# ─── Conflict categories that span architectures ──────────────────────────────

CROSS_ARCH_RULES = [
    {
        "name": "5V sensor on 3.3V board",
        "check": lambda board, pins: (
            board["voltage"] == "3.3V" and
            any(p.get("function") in ["digital_input"] and
                any(s.get("device", "").upper() in ["HC-SR04", "JSN-SR04T"] for s in pins)
                for p in pins)
        ),
        "severity": "error",
        "message": "5V sensor (like HC-SR04 ECHO) connected to 3.3V board — WILL CAUSE DAMAGE. Use 1k+2k voltage divider.",
    },
    {
        "name": "Servo Timer1 conflict (AVR)",
        "check": lambda board, pins: (
            "servo_timer_pins" in board and
            any(p.get("pin") in board.get("servo_timer_pins", []) for p in pins)
        ),
        "severity": "warning",
        "message": "Servo library will disable PWM on Timer1 pins.",
    },
    {
        "name": "Built-in LED conflict",
        "check": lambda board, pins: (
            "builtin_led" in board and
            any(str(p.get("pin")) == str(board["builtin_led"]) and
                p.get("function") == "digital_input" for p in pins)
        ),
        "severity": "info",
        "message": "Pin has built-in LED with series resistor — may affect input readings.",
    },
    {
        "name": "Sleep + DHT22 timing conflict",
        "check": lambda board, pins: False,  # Needs additional context
        "severity": "warning",
        "message": "ESP32 + deep sleep + DHT22: DHT22 needs 2-second warm-up after wake.",
    },
]


def resolve_arch(arch: str) -> dict:
    """Resolve architecture name to rule set."""
    # Try exact match first
    if arch in ARCH_RULES:
        return ARCH_RULES[arch]
    # Try partial match
    for key in ARCH_RULES:
        if key in arch or arch in key:
            return ARCH_RULES[key]
    # Fallback
    return {"name": arch, "voltage": "unknown", "note": "No specific pin rules available for this architecture."}


def check_pins(arch_name: str, pin_assignments: list[dict], extra_context: dict = None) -> dict:
    """
    Main entry point. Checks a list of pin assignments for conflicts.

    pin_assignments: list of {"pin": int/str, "function": str, "device": str (optional)}
    extra_context: {"wifi_used": bool, "servo_used": bool, "spi_used": bool, "i2c_used": bool, ...}

    Returns: {"errors": [...], "warnings": [...], "info": [...]}
    """
    if extra_context is None:
        extra_context = {}

    board = resolve_arch(arch_name)
    errors = []
    warnings = []
    info = []

    for pin_entry in pin_assignments:
        pin = pin_entry.get("pin")
        pin_str = str(pin)
        pin_int = None
        try:
            pin_int = int(pin)
        except (ValueError, TypeError):
            # Named pins like "A4", "BUZZER_PIN" — try to resolve
            pass

        func = pin_entry.get("function", "unknown")
        device = pin_entry.get("device", "")

        # ── Check reserved pins ──
        if pin_int is not None and pin_int in board.get("reserved_pins", {}):
            r = board["reserved_pins"][pin_int]
            entry = {
                "pin": pin,
                "function": func,
                "device": device,
                "message": r["reason"],
            }
            if r["severity"] == "error":
                errors.append(entry)
            else:
                warnings.append(entry)

        # ── Check input-only pins (ESP32) ──
        if pin_int is not None and pin_int in board.get("input_only_pins", []):
            if func in ["digital_output", "digital_write"]:
                errors.append({
                    "pin": pin,
                    "function": func,
                    "device": device,
                    "message": "Pin is INPUT ONLY on ESP32 — cannot use as digital output.",
                })
            elif func == "input_pullup":
                warnings.append({
                    "pin": pin,
                    "function": func,
                    "device": device,
                    "message": "Pin has no internal pull-up/pull-down on ESP32.",
                })

        # ── Check boot strapping pins ──
        if pin_int is not None and pin_int in board.get("boot_strapping", {}):
            bs = board["boot_strapping"][pin_int]
            if func in ["digital_output", "digital_write"]:
                warnings.append({
                    "pin": pin,
                    "function": func,
                    "device": device,
                    "message": f"Boot strapping pin: must be {bs['state']} at boot. {bs['reason']}.",
                })

        # ── Check ADC pins ──
        if func == "analog_input":
            if pin_int is not None and pin_int in board.get("adc2_pins", []):
                if extra_context.get("wifi_used", False):
                    warnings.append({
                        "pin": pin,
                        "function": func,
                        "message": "ADC2 pin — unavailable when WiFi is active. Use ADC1 pin (32-39) instead.",
                    })
            if "adc_note" in board:
                info.append({
                    "pin": pin,
                    "function": func,
                    "message": board["adc_note"],
                })

        # ── Check voltage-specific issues ──
        if "voltage_note" in board:
            info.append({"message": board["voltage_note"]})

        # ── Check DAC availability ──
        if func == "analog_write" and board.get("dac_pins"):
            if pin_int is not None and pin_int in board["dac_pins"]:
                info.append({
                    "pin": pin,
                    "function": func,
                    "message": f"Pin is a true {board.get('adc_bits', '?')}-bit DAC output (better than PWM for analog).",
                })

    # ── Cross-architecture warnings ──
    for rule in CROSS_ARCH_RULES:
        try:
            if rule["check"](board, pin_assignments):
                entry = {"message": rule["message"]}
                if rule["severity"] == "error":
                    errors.append(entry)
                elif rule["severity"] == "warning":
                    warnings.append(entry)
                else:
                    info.append(entry)
        except Exception:
            pass

    # Deduplicate info messages
    seen_info = set()
    unique_info = []
    for i in info:
        key = i.get("message", "")
        if key not in seen_info:
            seen_info.add(key)
            unique_info.append(i)

    return {
        "architecture": board["name"],
        "voltage": board["voltage"],
        "errors": errors,
        "warnings": warnings,
        "info": unique_info[:10],  # Cap info messages
    }


def main():
    if len(sys.argv) < 2:
        print("Usage: python pin_checker.py <arch> [json_pin_data]", file=sys.stderr)
        print("  arch: avr:uno | esp32:standard | esp8266:nodemcu | samd21:mkr | rp2040:pico", file=sys.stderr)
        print("  json_pin_data: Optional JSON list of {pin, function, device}", file=sys.stderr)
        sys.exit(1)

    arch = sys.argv[1]
    pins = []
    if len(sys.argv) > 2:
        try:
            pins = json.loads(sys.argv[2])
        except json.JSONDecodeError:
            print("Error: Invalid JSON for pin data", file=sys.stderr)
            sys.exit(1)

    result = check_pins(arch, pins)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
