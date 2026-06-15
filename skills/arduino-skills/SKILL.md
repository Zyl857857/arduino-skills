---
name: arduino-skills
description: Full-lifecycle Arduino development assistant. Covers intent-to-prototype hardware design, code-to-circuit reverse engineering, smart serial monitor analysis, predictive error diagnosis, and prototype-to-production evolution. Use when the user asks about Arduino, ESP32, embedded systems, IoT devices, sensors, microcontrollers, or any hardware prototyping task.
---

# Arduino Assistant — Full-Lifecycle Embedded Development Skill

## Overview

This skill provides intelligent, AI-driven assistance for the complete Arduino/embedded development lifecycle.
It combines five innovative modules to transform how users design, build, debug, and productize embedded systems.

**Supported architectures:** AVR (Uno/Nano/Mega), ARM (SAMD/MKR/Teensy), ESP32/ESP8266, RP2040 (Pico), nRF52.

---

## Module Selection Guide

When a user makes a request, classify it into one of these trigger patterns and follow the corresponding workflow:

| Trigger | User says... | Primary Module | Key Scripts |
|---------|-------------|----------------|-------------|
| 🚀 New Project | "I want to build...", "Design a...", "Recommend hardware for..." | Module 1: Intent→Prototype | sketch_analyzer.py, pin_checker.py |
| 🔍 Analyze Code | "Analyze this code", "What hardware does this use?", "Generate BOM", "Reverse engineer" | Module 2: Code→Circuit | sketch_analyzer.py, circuit_reverse.py, bom_generator.py |
| 📊 Serial Data | "Monitor serial", "Analyze serial output", "What's wrong with my sensor data?" | Module 3: Smart Serial | serial_smart_parser.py |
| 🐛 Debug Errors | "Compile error", "Upload failed", "Why doesn't this work?", "What does this error mean?" | Module 4: Knowledge Graph | compile_error_parser.py, pin_checker.py |
| 🏭 Productionize | "Prepare for PCB", "Productize", "Optimize memory", "Reduce power", "Refactor" | Module 5: Proto→Production | memory_estimator.py, sketch_analyzer.py |
| 🔄 Daily Workflow | "Compile and upload", "Install library X", "Switch to board Y" | CLI Ops + Module 4 | board_autodetect.py |

---

## Module 1: Intent-to-Prototype (🚀 New Project)

When a user describes a project idea in natural language, follow this workflow:

### Step 1: Intent Extraction
Parse the user's description to identify:
- **Sensing needs**: temperature, humidity, motion, distance, light, gas, etc.
- **Communication**: WiFi, BLE, LoRa, nRF24, Ethernet, none
- **Control targets**: motors, servos, relays, displays, LEDs
- **Constraints**: battery-powered, low-cost, size-limited, industrial
- **Budget range**: low (<$20), medium ($20-$50), high ($50+)

### Step 2: Hardware Recommendation
Consult `references/board-database.md` and `references/sensor-actuator-db.md` to:
1. Recommend the best MCU board for the requirements (with alternatives)
2. Select sensors/actuators with pros/cons for each option
3. Output a comparison table: Option | Cost | Power | Accuracy | Difficulty

### Step 3: Pin Planning
Run `scripts/pin_checker.py <arch> <pin_json>` to validate the pin assignment.
Check for:
- I2C/SPI bus conflicts
- Boot strapping pin restrictions (ESP32/ESP8266)
- ADC availability (ESP32 ADC2 vs WiFi)
- Voltage compatibility (3.3V vs 5V devices)

### Step 4: Code Generation
1. Select the best-matching template from `assets/templates/`
2. Fill in the user's hardware parameters
3. Generate the complete .ino file with proper error handling
4. If multiple board options are viable, generate alternative versions

### Step 5: Wiring Guidance
Output an ASCII wiring diagram based on `references/sensor-actuator-db.md` wiring patterns.
Include critical warnings (voltage dividers, pull-up resistors, external power requirements).

---

## Module 2: Code-to-Circuit Reverse Engineering (🔍 Analyze Code)

Given an Arduino sketch, reconstruct the physical circuit.

### Step 1: Code Analysis
Run: `python scripts/sketch_analyzer.py <sketch.ino>`
This extracts: included libraries, pin usage, communication protocols, control patterns, device instances.

### Step 2: Circuit Inference
Pipe the analyzer output into the circuit reverse engine. This infers:
- Device-to-pin mappings
- I2C/SPI bus topology
- Power requirements (servo current, WiFi draw, NeoPixel load)
- Required pull-up/pull-down resistors
- Voltage compatibility warnings

### Step 3: BOM Generation
Pipe through the BOM generator:
`python scripts/sketch_analyzer.py sketch.ino | python scripts/circuit_reverse.py | python scripts/bom_generator.py`
Outputs a Markdown-format Bill of Materials with component model numbers, estimated prices, suppliers, and common extras.

### Step 4: Wiring Diagram
Based on the inferred connections, generate an ASCII wiring diagram. Example format:
```
[ESP32]                    [BME280]              [SSD1306 OLED]
  PIN 21 (SDA) ──────────── SDA ──────────────── SDA
  PIN 22 (SCL) ──────────── SCL ──────────────── SCL
  3.3V         ──────────── VIN ──────────────── VCC
  GND          ──────────── GND ──────────────── GND
                          (0x76)                (0x3C)
```

---

## Module 3: Smart Serial Monitor (📊 Serial Data)

For analyzing Arduino serial output with intelligence.

### Workflow:
1. Collect serial output from `arduino-cli monitor` or user-provided log files
2. Run: `python scripts/serial_smart_parser.py <serial_log.txt>`
3. The parser auto-detects format: key=value, CSV, JSON, NMEA GPS
4. Anomaly detection flags: SPIKE (>3× deviation), STUCK (frozen value), SILENCE (connection loss)
5. Based on data patterns, suggest time-series plots, correlation analysis, or format improvements

---

## Module 4: Predictive Knowledge Graph (🐛 Debug)

Proactive error diagnosis before and after compilation.

### Pre-Compilation Check:
Extract the project's board FQBN, library list, and pin assignments. Before compilation, surface known conflicts:
- "DHT22 + ESP32 + DeepSleep = known timing issue (DHT needs 2s warm-up after wake)"
- "HC-SR04 ECHO pin is 5V — ESP32 is 3.3V. Add voltage divider."
- "You're using Servo.h on ESP32 — use ESP32Servo.h instead."
- "Pins 34-39 on ESP32 are INPUT ONLY."
- "SD.h buffer is 512B by default — this uses half of Uno's RAM"

### Compile Error Diagnosis:
Pipe error output to: `python scripts/compile_error_parser.py`
Matches against 15+ compile error patterns and 7 upload error patterns with human-readable fixes.

---

## Module 5: Prototype-to-Production (🏭 Productionize)

Evolving a breadboard prototype toward a production-ready design.

### Workflow:
1. **Audit prototype debt**: hardcoded values, blocking delays, missing watchdog, no error recovery
2. **Memory budget**: `python scripts/sketch_analyzer.py sketch.ino | python scripts/memory_estimator.py <arch>`
3. **Refactor**: split monolithic .ino → config.h + modules, replace delay() with state machines, add watchdog
4. **Production checklist**: watchdog, brownout detection, error recovery, power budget, flash wear leveling
5. **PCB handoff**: pin mapping table, power domains, critical layout constraints, connector types

**Consult:** `references/optimization-patterns.md` and `references/production-checklist.md` for detailed guidance.

---

## Reference Knowledge Base

| File | Coverage | When to Load |
|------|----------|-------------|
| `references/board-database.md` | 30 boards with full specs | Hardware recommendation |
| `references/sensor-actuator-db.md` | 50 sensors/actuators with wiring | Hardware selection |
| `references/error-patterns.md` | 15 compile + 7 upload + 10 runtime errors | Error diagnosis |
| `references/pin-conflict-matrix.md` | Pin rules for all architectures | Pin assignment |
| `references/library-compatibility.md` | Cross-library conflicts | Pre-compile warnings |
| `references/optimization-patterns.md` | Memory/power/performance | Production optimization |
| `references/production-checklist.md` | Prototype→production items | Production audits |

## Script Reference

| Script | Purpose | Pipe Chain |
|--------|---------|------------|
| `scripts/sketch_analyzer.py` | Parse .ino → JSON | Entry point for Modules 1-2-5 |
| `scripts/pin_checker.py` | Validate pin assignments | After sketch_analyzer |
| `scripts/circuit_reverse.py` | Infer circuit from code | After sketch_analyzer |
| `scripts/bom_generator.py` | Generate BOM | After circuit_reverse |
| `scripts/compile_error_parser.py` | Structure compile errors | Piped from arduino-cli stderr |
| `scripts/serial_smart_parser.py` | Parse & analyze serial data | Piped from arduino-cli monitor |
| `scripts/memory_estimator.py` | Estimate flash/RAM | After sketch_analyzer |
| `scripts/board_autodetect.py` | Detect connected boards | Standalone |

---

## CLI Quick Reference

```bash
# Board detection
arduino-cli board list

# Install a board platform
arduino-cli core update-index && arduino-cli core install <vendor:arch>

# Library management
arduino-cli lib update-index && arduino-cli lib search "<name>" && arduino-cli lib install "<name>"

# Compile + Upload
arduino-cli compile --fqbn <fqbn> -p <port> -u <sketch_path>

# Monitor
arduino-cli monitor -p <port> --config baudrate=115200

# Additional Board URLs
# ESP32: https://espressif.github.io/arduino-esp32/package_esp32_index.json
# ESP8266: https://arduino.esp8266.com/stable/package_esp8266com_index.json
# RP2040: https://github.com/earlephilhower/arduino-pico/releases/download/global/package_rp2040_index.json
```

## Best Practices

1. **Always check for arduino-cli first.** If not installed, guide the user to install it.
2. **Run pre-compile checks** before compilation when hardware context is known.
3. **Match error patterns in order** — most common errors first (E1-E4 cover 80% of cases).
4. **Use JSON output** from scripts for machine processing; Markdown for user display.
5. **Voltage warnings are critical** — 5V into a 3.3V board causes permanent damage.
6. **Quote library names exactly** when suggesting `arduino-cli lib install`.
7. **Prefer templates over from-scratch code** — they include best practices.
