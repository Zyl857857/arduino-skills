# Changelog

All notable changes to Arduino Assistant will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [0.1.0] — 2025-06-15

### Added — Initial Release 🎉

**Five Innovation Modules:**
- 🚀 **Module 1: Intent → Prototype** — Natural language to hardware design + code generation
- 🔍 **Module 2: Code → Circuit** — Reverse-engineer physical circuits from Arduino source code
- 📊 **Module 3: Smart Serial Monitor** — Auto-format detection with anomaly flagging (SPIKE/STUCK/SILENCE)
- 🧠 **Module 4: Predictive Knowledge Graph** — Pre-compilation conflict detection and error diagnosis
- 🏭 **Module 5: Prototype → Production** — Memory estimation, optimization tips, PCB handoff

**Scripts (8 tools):**
- `sketch_analyzer.py` — Static analysis: libraries, pins, protocols, control patterns
- `pin_checker.py` — Architecture-aware pin conflict validation (AVR/ESP32/SAMD/RP2040/nRF52/Teensy)
- `circuit_reverse.py` — Infer physical circuit from code
- `bom_generator.py` — Bill of Materials with prices and suppliers
- `compile_error_parser.py` — 15 compile + 7 upload error patterns with fixes
- `serial_smart_parser.py` — Serial data format detection + anomaly engine
- `memory_estimator.py` — Architecture-aware flash/RAM estimation (30+ boards, 9 families)
- `board_autodetect.py` — arduino-cli wrapper for board detection

**Knowledge Base (7 references, ~70 KB):**
- `board-database.md` — 30 boards with full specs and selection decision tree
- `sensor-actuator-db.md` — 50+ sensors/actuators with wiring and known issues
- `error-patterns.md` — 32 error patterns across compile, upload, and runtime
- `pin-conflict-matrix.md` — Architecture-specific pin rules for all major MCU families
- `library-compatibility.md` — Cross-library and cross-architecture conflict database
- `optimization-patterns.md` — Memory, power, and performance optimization guide
- `production-checklist.md` — 40+ item prototype-to-production audit checklist

**Project Templates (7 templates):**
- `sensor-reader` — Single sensor + display (DHT22 + OLED)
- `wifi-iot-device` — WiFi + MQTT IoT sensor node (ESP32)
- `data-logger` — SD card + RTC data logging
- `motor-controller` — Stepper + servo motor control with safety limits
- `low-power-sensor` — Battery-powered deep sleep sensor
- `multi-sensor-hub` — I2C bus with 3+ sensors
- `bluetooth-peripheral` — BLE peripheral (Nano 33 BLE / ESP32)

**Infrastructure:**
- Unified CLI (`arduino-skills`) with Typer + Rich
- pytest test suite (20+ tests)
- GitHub Actions CI (quality + test matrix + release)
- Dual-language README (English + 中文)
- Apache 2.0 license
