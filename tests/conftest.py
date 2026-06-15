"""Shared test fixtures."""
import json
import sys
from pathlib import Path

import pytest

# Add scripts directory to path so tests can import script functions directly
SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "skills" / "arduino-skills" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"


@pytest.fixture
def weather_station_ino() -> Path:
    """Path to the weather station test fixture."""
    return FIXTURES_DIR / "weather_station.ino"


@pytest.fixture
def distance_sensor_ino() -> Path:
    """Path to the distance sensor test fixture."""
    return FIXTURES_DIR / "distance_sensor.ino"


@pytest.fixture
def weather_analysis() -> dict:
    """Pre-computed analysis of weather_station.ino."""
    path = FIXTURES_DIR / "weather_station_analysis.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}
