<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://img.shields.io/badge/Arduino-00979D?style=for-the-badge&logo=Arduino&logoColor=white">
  <img alt="Arduino" src="https://img.shields.io/badge/Arduino-00979D?style=for-the-badge&logo=Arduino&logoColor=white">
</picture>

# Arduino Assistant

> **从意图到原型，从代码到电路，从原型到产品。**  
> AI-powered full-lifecycle embedded development toolkit. A Claude Code skill.

[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![CI](https://img.shields.io/badge/CI-passing-brightgreen)]()
[![Claude Code Skill](https://img.shields.io/badge/Claude%20Code-Skill-8A2BE2)](https://claude.ai/code)

</div>

---

## What is this?

You describe your idea. Arduino Assistant **designs the hardware**, **generates the code**, **reverse-engineers circuits from code**, **analyzes serial output with anomaly detection**, **diagnoses errors before compilation**, and **evolves prototypes into production-ready designs**.

All through your terminal — with full AI reasoning behind every decision.

```
You:  "I want to build a smart flowerpot that detects soil moisture and auto-waters"
AI:   → Recommends ESP32 + capacitive soil sensor + DHT22 + relay module
      → Plans pins (zero conflicts, all ADC/WiFi-safe)
      → Generates complete .ino with state machine, MQTT, and OLED display
      → Outputs wiring diagram + BOM with prices and suppliers
      → Validates memory budget across 8 architectures
```

---

## 🧩 Architecture

```
User Intent ──→ Hardware Design ──→ Code Generation ──→ Compile/Upload
                    │                      │                   │
                    ▼                      ▼                   ▼
              Board Database          Project Templates    Error Diagnosis
              Sensor Knowledge        Pin Conflict Check   Predictive Warnings
              Wiring Patterns         Memory Estimator     Serial Analysis
                    │                      │                   │
                    └──────────────────────┴───────────────────┘
                                          │
                                          ▼
                              Circuit Reverse Engineering
                              BOM Generation
                              Production Readiness Audit
```

---

## 🎯 Five Innovation Modules

### 🚀 Module 1: Intent → Prototype
**"I want to build..." → Complete hardware design + code**

- Parses natural-language project descriptions
- Recommends optimal hardware (board + sensors) with cost/accuracy/power comparison
- Auto-assigns conflict-free pins (cross-architecture validation for AVR/ESP32/RP2040/nRF52)
- Generates complete .ino from 7 battle-tested project templates
- Outputs ASCII wiring diagrams

### 🔍 Module 2: Code → Circuit (Reverse Engineering)
**Drop an .ino → Get the physical circuit**

- Extracts libraries, pins, protocols, and device references via static analysis
- Infers I2C/SPI bus topology and device-to-pin mappings
- Detects voltage incompatibilities (5V sensor on 3.3V board)
- Generates Bill of Materials with models, prices, and supplier guidance

### 📊 Module 3: Smart Serial Monitor
**Raw serial bytes → Structured data + anomaly detection**

- Auto-detects format (JSON, CSV, printf `key:value`, NMEA GPS)
- Flags anomalies: SPIKE (>3× deviation), STUCK (frozen sensor), SILENCE (connection loss)
- Suggests visualization strategies based on data patterns

### 🧠 Module 4: Predictive Knowledge Graph
**Catches problems before you upload**

- Pre-compilation conflict detection (DHT22+ESP32+DeepSleep, HC-SR04 5V→3.3V, etc.)
- 15 compile error patterns + 7 upload error patterns with human-readable fixes
- Architecture-aware pin validation (boot strapping, ADC2/WiFi conflict, INPUT_ONLY pins)

### 🏭 Module 5: Prototype → Production
**Breadboard → PCB-ready in minutes**

- Audits "prototype debt": blocking delays, missing watchdog, no error recovery
- Memory budget estimation across 9 architecture families, 30+ boards
- Architecture-appropriate optimization tips (PROGMEM for AVR, PIO for RP2040)
- Generates production checklist + PCB handoff specification

---

## ⚡ Quick Start

### Prerequisites
- Python 3.10+
- (Optional) [arduino-cli](https://arduino.github.io/arduino-cli/) for board detection and compilation

### Install as Claude Code Skill (recommended)

```bash
# From GitHub
git clone https://github.com/YOUR_USERNAME/arduino-skills.git ~/.claude/skills/arduino-skills

# Restart Claude Code — the skill auto-loads when you mention Arduino/ESP32/IoT
```

Then in Claude Code:
```
> I want to build a temperature and humidity monitor with WiFi
> Analyze this sketch for me
> What hardware does this code use?
```

### Install CLI Tool (standalone)

```bash
pip install arduino-skills
# or from source:
git clone https://github.com/YOUR_USERNAME/arduino-skills.git
cd arduino-skills
pip install -e .
```

```bash
# Analyze any Arduino sketch
arduino-skills analyze my_project.ino

# Generate a Bill of Materials
arduino-skills hardware bom my_project.ino

# Validate pin assignments
arduino-skills hardware check-pins esp32:esp32:esp32 '[{"pin":7,"function":"digital_output"}]'

# Parse compile errors
arduino-skills debug compile build.log

# Estimate memory usage
arduino-skills optimize memory my_project.ino --arch esp32:esp32:esp32

# Analyze serial output for anomalies
arduino-skills serial parse sensor_log.txt
```

---

## 🗺️ CLI Command Map

```
arduino-skills
├── analyze <sketch>              # Static analysis: libraries, pins, protocols
│
├── hardware                      # Hardware design & reverse engineering
│   ├── recommend "<description>" # Board + sensor recommendation
│   ├── check-pins <arch> <json>  # Pin conflict validation
│   ├── circuit <sketch>          # Reverse-engineer circuit from code
│   └── bom <sketch>              # Generate Bill of Materials
│
├── serial                        # Smart serial monitor
│   └── parse <logfile>           # Parse + anomaly detection
│
├── debug                         # Error diagnosis
│   └── compile <logfile>         # Parse compile/upload errors
│
└── optimize                      # Production readiness
    └── memory <sketch> --arch    # Estimate flash/RAM usage
```

---

## 🧪 Verify Correctness

Every recommendation from the AI can be independently verified:

```bash
# 1. Static code analysis (what does this code actually use?)
arduino-skills analyze sketch.ino

# 2. Pin conflict check (will these pins damage my board?)
arduino-skills hardware check-pins esp32:esp32:esp32 '[...]'

# 3. Memory budget (will this fit on my board?)
arduino-skills optimize memory sketch.ino --arch arduino:avr:uno

# 4. Circuit inference (what hardware does this code assume?)
arduino-skills hardware circuit sketch.ino

# 5. BOM verification (what do I need to buy?)
arduino-skills hardware bom sketch.ino

# 6. Final word: compile it
arduino-cli compile --fqbn esp32:esp32:esp32 sketch.ino
```

**Trust, but verify.** The deterministic tools provide hard evidence for every AI recommendation.

---

## 📚 Knowledge Base

| Reference | Coverage | Size |
|-----------|----------|------|
| `board-database.md` | 30 boards across AVR, ARM, ESP32, RP2040, nRF52, Teensy | ~15 KB |
| `sensor-actuator-db.md` | 50+ sensors/actuators with pinouts and known issues | ~18 KB |
| `error-patterns.md` | 15 compile + 7 upload + 10 runtime error patterns | ~10 KB |
| `pin-conflict-matrix.md` | Pin rules for all 5 architecture families | ~12 KB |
| `library-compatibility.md` | Cross-library conflicts across architectures | ~5 KB |
| `optimization-patterns.md` | Memory, power, and performance optimization | ~5 KB |
| `production-checklist.md` | 40+ item prototype→production audit | ~3 KB |

**Total: ~70 KB of structured embedded systems knowledge** — curated, verifiable, and continuously improvable.

---

## 🏗️ Repository Structure

```
arduino-skills/
├── src/arduino_skills/        # Python package (CLI + core logic)
│   ├── cli.py                    # Unified Typer CLI entry point
│   └── cli_commands/             # Subcommand modules
│       ├── analyze.py
│       ├── hardware.py
│       ├── serial.py
│       ├── debug.py
│       └── optimize.py
├── skills/arduino-skills/     # Claude Code skill package
│   ├── SKILL.md                  # Main skill instructions (AI-facing)
│   ├── scripts/                  # 8 Python analysis scripts
│   ├── references/               # 7 knowledge base files
│   └── assets/templates/         # 7 Arduino project templates
├── tests/                        # pytest test suite
│   ├── fixtures/                 # Test .ino files
│   └── test_*.py                 # 10+ test files
├── .github/workflows/            # CI/CD (quality, test, release)
├── pyproject.toml                # Build config + dependencies
├── README.md                     # You are here
├── README_zh.md                  # 中文文档
├── CONTRIBUTING.md               # How to contribute
└── LICENSE                       # Apache 2.0
```

---

## 🤝 Contributing

Contributions welcome! Here's how you can help:

- **Add a board definition** — Edit `references/board-database.md`
- **Add a sensor** — Edit `references/sensor-actuator-db.md`
- **Add an error pattern** — Edit `references/error-patterns.md`
- **Add a library conflict** — Edit `references/library-compatibility.md`
- **Add a project template** — Add to `assets/templates/`
- **Improve a script** — Find bugs? PRs welcome!

See [CONTRIBUTING.md](CONTRIBUTING.md) for development setup and guidelines.

---

## 📄 License

Apache 2.0 — see [LICENSE](LICENSE).

---

## ⭐ Star History

If this project helps you, please consider giving it a star ⭐ — it helps others discover it!

---

*Built with ❤️ for the Arduino community. From breadboard to production — one tool, end to end.*
