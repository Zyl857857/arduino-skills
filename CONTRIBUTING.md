# Contributing to Arduino Assistant

Thank you for helping improve Arduino Assistant! This guide covers how to set up your development environment, run tests, and submit contributions.

## Quick Start

```bash
# 1. Clone and set up
git clone https://github.com/YOUR_USERNAME/arduino-skills.git
cd arduino-skills
pip install -e ".[dev]"

# 2. Run tests to verify everything works
pytest

# 3. Run linting
ruff check .
```

## Ways to Contribute

### Add a Board Definition
Edit `skills/arduino-skills/references/board-database.md` and add your board following the existing YAML format. Include: MCU, flash/RAM, pin counts, interfaces, voltage, cost, and known limitations.

### Add a Sensor or Actuator
Edit `skills/arduino-skills/references/sensor-actuator-db.md` and add your sensor. Include: protocol, voltage, default pins, library name, accuracy specs, and known issues. The wiring field is used for generating wiring diagrams.

### Add an Error Pattern
Edit `skills/arduino-skills/references/error-patterns.md` and add your error. Each pattern needs: a unique ID (e.g., E16), descriptive name, regex pattern, severity, and a clear fix description.

Add the corresponding pattern to `scripts/compile_error_parser.py` in the `ERROR_PATTERNS` list.

### Add a Library Compatibility Entry
Edit `skills/arduino-skills/references/library-compatibility.md` with the conflict you've discovered. Include: Library A, Library B, architecture, issue description, and workaround.

### Add a Project Template
Create a new directory under `assets/templates/<template-name>/` with a `<template-name>.ino` file. Use `{{UPPER_CASE}}` markers for template parameters. The template should include:
- Clear header comments describing target board and dependencies
- Error handling for sensor initialization
- Non-blocking patterns where appropriate
- Template markers for user-customizable values

### Improve a Script
Scripts are in `skills/arduino-skills/scripts/`. Each is a standalone Python file with:
- A main function that handles CLI arguments
- Clean function interfaces for reuse
- JSON output format
- UTF-8 encoding support

When modifying a script, add corresponding tests in `tests/`.

## Development Workflow

```bash
# Lint before committing
ruff check . && ruff format --check .

# Run tests
pytest -v

# Run with coverage
pytest --cov=src --cov=skills/arduino-skills/scripts --cov-report=term

# Run a single test file
pytest tests/test_sketch_analyzer.py -v

# Run a single test
pytest tests/test_sketch_analyzer.py::TestSketchAnalyzer::test_inferred_devices -v
```

## Code Style

- **Python**: Follow PEP 8. Line length ≤100. Double quotes. Type hints encouraged.
- **Markdown**: Use GitHub Flavored Markdown. Knowledge base files use YAML code blocks for structured data.
- **Arduino**: Templates use Arduino style (camelCase for functions, 2-space indent).

## Project Architecture

```
User-Facing Documentation (README.md)
         │
         ├── Claude Code Skill (skills/arduino-skills/SKILL.md)
         │       ├── references/     ← Knowledge base (loaded on-demand by Claude)
         │       ├── scripts/        ← Deterministic analysis tools
         │       └── assets/         ← Templates and diagrams
         │
         └── Python CLI (src/arduino_skills/cli.py)
                 └── Wraps skills/arduino-skills/scripts/
```

**Key principle**: Knowledge lives in `references/` (deterministic, auditable, contributable). Claude's role is to reason over this knowledge and orchestrate the scripts. This separation ensures correctness — every hardware recommendation traces back to a concrete database entry.

## PR Guidelines

1. Create a feature branch from `main`
2. Make your changes
3. Add tests if modifying scripts
4. Run `pytest` and `ruff check .`
5. Update `CHANGELOG.md` under `[Unreleased]`
6. Submit a PR with a clear description

## License

By contributing, you agree that your contributions will be licensed under the Apache 2.0 license.
