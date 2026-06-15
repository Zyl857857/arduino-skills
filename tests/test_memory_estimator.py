"""Tests for memory_estimator.py"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "arduino-skills" / "scripts"))
from memory_estimator import estimate_memory, resolve_arch


class TestArchResolution:
    """Architecture FQBN resolution tests."""

    def test_esp32_standard(self):
        arch = resolve_arch("esp32:esp32:esp32")
        assert arch["family"] == "esp32"
        assert arch["capacity"]["flash"] == 4194304

    def test_esp32s3(self):
        arch = resolve_arch("esp32:esp32:esp32s3")
        assert arch["family"] == "esp32"
        assert arch["capacity"]["flash"] == 8388608

    def test_avr_uno(self):
        arch = resolve_arch("arduino:avr:uno")
        assert arch["family"] == "avr"
        assert arch["capacity"]["ram"] == 2048

    def test_rp2040_pico(self):
        arch = resolve_arch("rp2040:rp2040:rpipico")
        assert arch["family"] == "rp2040"
        assert arch["capacity"]["flash"] == 2097152

    def test_teensy41(self):
        arch = resolve_arch("teensy:avr:teensy41")
        assert arch["family"] == "teensy"
        assert arch["capacity"]["ram"] == 1048576

    def test_nrf52_nano33ble(self):
        arch = resolve_arch("arduino:nrf52:nano33ble")
        assert arch["family"] == "nrf52"

    def test_samd_mkr(self):
        arch = resolve_arch("arduino:samd:mkrwifi1010")
        assert arch["family"] == "samd"
        assert arch["capacity"]["ram"] == 32768

    def test_unknown_fallback(self):
        arch = resolve_arch("unknown:chip:board")
        assert "capacity" in arch


class TestMemoryEstimator:
    """Memory estimation tests."""

    def test_esp32_ample_memory(self):
        """ESP32 should handle typical IoT libraries easily."""
        includes = ["Wire.h", "DHT.h", "WiFi.h", "PubSubClient.h"]
        result = estimate_memory(includes, "esp32:esp32:esp32")
        assert result["flash_pct"] < 10
        assert result["ram_pct"] < 10
        assert result["arch_family"] == "esp32"

    def test_avr_uno_tight_memory(self):
        """AVR Uno with WiFi + display should show warnings."""
        includes = ["Wire.h", "Adafruit_SSD1306.h", "WiFi.h", "PubSubClient.h"]
        result = estimate_memory(includes, "arduino:avr:uno")
        assert result["flash_pct"] > 70
        assert len(result["warnings"]) >= 1

    def test_wifi_cost_zero_on_esp32(self):
        """WiFi.h should cost 0 on ESP32 (included in base SDK)."""
        includes = ["WiFi.h"]
        result = estimate_memory(includes, "esp32:esp32:esp32")
        wifi_cost = next(
            (b["flash_cost"] for b in result["breakdown"] if b["library"] == "WiFi.h"), -1
        )
        assert wifi_cost == 0

    def test_wifi_cost_high_on_avr(self):
        """WiFi.h should be expensive on AVR (not natively supported)."""
        includes = ["WiFi.h"]
        result = estimate_memory(includes, "arduino:avr:uno")
        wifi_cost = next(
            (b["flash_cost"] for b in result["breakdown"] if b["library"] == "WiFi.h"), -1
        )
        assert wifi_cost > 10000

    def test_empty_includes(self):
        """No includes = base overhead only."""
        result = estimate_memory([], "arduino:avr:uno")
        assert result["flash_pct"] < 5
        assert result["ram_pct"] < 5

    def test_optimization_tips_avr(self):
        """AVR should get PROGMEM/F() tips."""
        includes = ["Adafruit_SSD1306.h"]
        result = estimate_memory(includes, "arduino:avr:uno")
        assert any("PROGMEM" in t or "F(" in t for t in result["optimization_tips"])

    def test_optimization_tips_rp2040(self):
        """RP2040 should get PIO tips."""
        includes = ["Adafruit_NeoPixel.h"]
        result = estimate_memory(includes, "rp2040:rp2040:rpipico")
        assert any("PIO" in t for t in result["optimization_tips"])
