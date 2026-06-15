"""Tests for pin_checker.py"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "arduino-skills" / "scripts"))
from pin_checker import check_pins


class TestPinChecker:
    """Pin conflict detection tests."""

    def test_esp32_clean_pins(self):
        """Valid ESP32 pins should produce no errors."""
        pins = [
            {"pin": 21, "function": "i2c", "device": "OLED SDA"},
            {"pin": 22, "function": "i2c", "device": "OLED SCL"},
            {"pin": 32, "function": "analog_input", "device": "Soil Sensor"},
            {"pin": 25, "function": "digital_output", "device": "Relay"},
        ]
        result = check_pins("esp32:standard", pins)
        assert result["architecture"] == "ESP32"
        assert result["errors"] == []

    def test_esp32_flash_pin_error(self):
        """Using internal flash pins should raise errors."""
        pins = [
            {"pin": 7, "function": "digital_output", "device": "LED"},
        ]
        result = check_pins("esp32:standard", pins)
        assert len(result["errors"]) >= 1
        assert any("flash" in e["message"].lower() for e in result["errors"])

    def test_esp32_input_only_error(self):
        """Pins 34-39 are input-only on ESP32."""
        pins = [
            {"pin": 34, "function": "digital_output", "device": "LED"},
        ]
        result = check_pins("esp32:standard", pins)
        assert len(result["errors"]) >= 1
        assert any("input only" in e["message"].lower() for e in result["errors"])

    def test_esp32_boot_strapping_warning(self):
        """Boot strapping pins should produce warnings."""
        pins = [
            {"pin": 12, "function": "digital_output", "device": "LED"},
        ]
        result = check_pins("esp32:standard", pins)
        assert len(result["warnings"]) >= 1

    def test_avr_uno_clean(self):
        """Standard Uno pins should be clean."""
        pins = [
            {"pin": 4, "function": "digital_output", "device": "LED"},
            {"pin": 5, "function": "digital_input", "device": "Button"},
        ]
        result = check_pins("avr:uno", pins)
        assert result["errors"] == []

    def test_unknown_architecture_fallback(self):
        """Unknown architecture should fallback gracefully."""
        pins = [{"pin": 1, "function": "digital_output", "device": "LED"}]
        result = check_pins("unknown:mcu:xyz", pins)
        assert "architecture" in result

    def test_empty_pins(self):
        """Empty pin list should work."""
        result = check_pins("esp32:standard", [])
        assert result["errors"] == []
        assert result["warnings"] == []

    def test_string_pins(self):
        """Named pins (like 'A4') should be handled."""
        pins = [
            {"pin": "A4", "function": "i2c", "device": "SDA"},
        ]
        result = check_pins("avr:uno", pins)
        assert "errors" in result  # A4 shared with I2C — should produce something
