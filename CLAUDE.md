# CLAUDE.md — Development Guide for Claude Code

This file provides guidance to Claude Code when working with this repository.

## Project Overview

Arduino Assistant is a **Claude Code skill** + **standalone CLI tool** for full-lifecycle Arduino/embedded development. It combines:
- A Claude Code skill (`skills/arduino-skills/SKILL.md`) with structured knowledge bases
- A Python CLI (`src/arduino_skills/`) wrapping 8 analysis scripts

## Repository Structure

```
arduino-skills/
├── src/arduino_skills/     # Python package (CLI)
│   └── cli.py                 # Typer CLI entry point (_build_app pattern)
├── skills/arduino-skills/  # Claude Code skill
│   ├── SKILL.md               # Skill instructions (AI-facing)
│   ├── scripts/               # 8 analysis scripts
│   ├── references/            # 7 knowledge bases
│   └── assets/                # Templates + diagrams
├── tests/                     # pytest suite
├── .github/workflows/         # CI/CD
├── pyproject.toml             # Build config
└── README.md                  # Human documentation
```

## Development Commands

```bash
pip install -e ".[dev]"       # Install in dev mode
pytest -v                     # Run tests
ruff check .                  # Lint
ruff format --check .         # Format check
python -c "from arduino_skills.cli import _build_app; _build_app()()" --help
```

## Key Design Principles

1. **Deterministic tools verify AI recommendations.** Every AI suggestion can be independently verified by running a script.
2. **Knowledge lives in references/, not in SKILL.md.** SKILL.md contains workflows; references/ contains the database.
3. **Architecture-aware everything.** Costs, conflicts, and tips differ by MCU family.
4. **Plain Python scripts, no dependencies beyond stdlib.** Scripts in `skills/arduino-skills/scripts/` must run without `pip install`.

## When Editing

- **Adding a reference entry**: Edit the .md file in `references/`. Follow the existing format.
- **Adding a script**: Create standalone Python file in `scripts/`. Must have a `main()` function and accept JSON I/O.
- **Modifying the CLI**: Edit `src/arduino_skills/cli.py`. The CLI wraps scripts via subprocess.
- **Adding tests**: Add to `tests/`. Use the fixtures in `tests/fixtures/`.
- **SKILL.md changes**: Keep under 500 lines. Detailed knowledge goes in `references/`.

## Testing

Tests import script functions directly via `sys.path` manipulation (see `tests/conftest.py`). This avoids subprocess overhead during testing while still testing the actual script logic.
