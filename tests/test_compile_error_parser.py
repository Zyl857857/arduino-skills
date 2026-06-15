"""Tests for compile_error_parser.py"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "arduino-skills" / "scripts"))
from compile_error_parser import parse_output


class TestCompileErrorParser:
    """Compile/upload error parsing tests."""

    def test_missing_library_error(self):
        """E4: fatal error — missing header."""
        text = "sketch.ino:5:23: fatal error: Adafruit_BME280.h: No such file or directory"
        result = parse_output(text)
        assert result["type"] in ("compile", "mixed")
        assert any("E4" in i["id"] for i in result["issues"])

    def test_not_declared_error(self):
        """E3: variable not declared in scope."""
        text = "sketch.ino:73:7: error: 'mqtt' was not declared in this scope"
        result = parse_output(text)
        assert any("E3" in i["id"] for i in result["issues"])

    def test_no_member_error(self):
        """E6: class has no member."""
        text = "error: 'class Adafruit_BME280' has no member named 'readTemperature'"
        result = parse_output(text)
        assert any("E6" in i["id"] for i in result["issues"])

    def test_stk500_upload_error(self):
        """U1: avrdude sync error."""
        text = "avrdude: stk500_getsync(): not in sync: resp=0x00"
        result = parse_output(text)
        assert any("U1" in i["id"] for i in result["issues"])

    def test_esp32_connect_error(self):
        """U6: ESP32 connection timeout."""
        text = "A fatal error occurred: Failed to connect to ESP32: Timed out waiting for packet header"
        result = parse_output(text)
        assert any("U6" in i["id"] for i in result["issues"])

    def test_empty_input(self):
        """Empty input should produce no issues."""
        result = parse_output("")
        assert result["issues"] == []

    def test_mixed_compile_and_upload(self):
        """A log with both compile and upload errors."""
        text = (
            "error: 'mqtt' was not declared in this scope\n"
            "avrdude: stk500_getsync(): not in sync: resp=0x00"
        )
        result = parse_output(text)
        assert len(result["issues"]) >= 2

    def test_low_memory_warning(self):
        """E8: low memory stability warning."""
        text = "Low memory available, stability problems may occur."
        result = parse_output(text)
        assert any("E8" in i["id"] for i in result["issues"])
