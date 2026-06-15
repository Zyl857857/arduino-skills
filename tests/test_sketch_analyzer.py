"""Tests for sketch_analyzer.py"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "arduino-skills" / "scripts"))
from sketch_analyzer import analyze_sketch


class TestSketchAnalyzer:
    """Core analysis engine tests."""

    def test_analyze_weather_station(self, weather_station_ino):
        """Full analysis of the weather station fixture."""
        result = analyze_sketch(str(weather_station_ino))

        assert result["file"]
        assert result["size_bytes"] > 0
        assert len(result["includes"]) == 8
        assert "Wire.h" in result["includes"]
        assert "WiFi.h" in result["includes"]
        assert "PubSubClient.h" in result["includes"]

    def test_inferred_devices(self, weather_station_ino):
        """Verify device inference from library includes."""
        result = analyze_sketch(str(weather_station_ino))
        devices = result["inferred_devices"]

        # Should detect specific devices, not just "unknown"
        device_names = [d["device"] for d in devices]
        assert any("SSD1306" in n for n in device_names)
        assert any("BME280" in n for n in device_names)
        assert any("BH1750" in n for n in device_names)
        assert any("MQTT" in n for n in device_names)

    def test_pin_defines_extraction(self, weather_station_ino):
        """Verify pin constant definitions are extracted."""
        result = analyze_sketch(str(weather_station_ino))
        defines = result["pin_defines"]

        pin_names = [d["name"] for d in defines]
        assert "I2C_SDA" in pin_names
        assert "I2C_SCL" in pin_names
        assert "WIFI_LED" in pin_names
        assert "BUZZER_PIN" in pin_names

    def test_pin_usage_detection(self, weather_station_ino):
        """Verify pinMode/digitalWrite/analogRead detection."""
        result = analyze_sketch(str(weather_station_ino))
        usage = result["pin_usage"]

        assert len(usage) >= 3  # At least 3 pins are used
        pins_used = [u["pin"] for u in usage]

        # These pins should appear somewhere
        all_functions = []
        for u in usage:
            for fu in u.get("usages", []):
                all_functions.append(fu["function"])

        assert "digital_output" in all_functions
        assert "input_pullup" in all_functions

    def test_communication_protocols(self, weather_station_ino):
        """Verify protocol detection."""
        result = analyze_sketch(str(weather_station_ino))
        protos = result["communication_protocols"]

        assert "i2c" in protos
        assert "uart" in protos

    def test_control_patterns_detection(self, weather_station_ino):
        """Verify timing and control pattern detection."""
        result = analyze_sketch(str(weather_station_ino))
        patterns = result["control_patterns"]

        # Weather station has millis-based timing and blocking delays
        assert any("millis" in p for p in patterns)

    def test_distance_sensor_analysis(self, distance_sensor_ino):
        """Analysis of distance sensor fixture (servo + NeoPixel + ultrasonic)."""
        result = analyze_sketch(str(distance_sensor_ino))

        includes = result["includes"]
        assert "NewPing.h" in includes
        assert "Servo.h" in includes
        assert "Adafruit_NeoPixel.h" in includes

        device_names = [d["device"] for d in result["inferred_devices"]]
        assert any("Servo" in n for n in device_names)
        assert any("Ultrasonic" in n or "HC-SR04" in n for n in device_names)

    def test_nonexistent_file(self):
        """Graceful handling of missing files."""
        result = analyze_sketch("/nonexistent/path/sketch.ino")
        assert "error" in result

    def test_non_arduino_file(self, tmp_path):
        """Graceful handling of non-Arduino files."""
        txt = tmp_path / "notes.txt"
        txt.write_text("hello world")
        result = analyze_sketch(str(txt))
        assert "error" in result

    def test_empty_sketch(self, tmp_path):
        """Analysis of an empty/minimal sketch."""
        minimal = tmp_path / "minimal.ino"
        minimal.write_text("void setup() {}\nvoid loop() {}")
        result = analyze_sketch(str(minimal))

        assert result["includes"] == []
        assert result["pin_usage"] == []
        assert result["communication_protocols"] == []
