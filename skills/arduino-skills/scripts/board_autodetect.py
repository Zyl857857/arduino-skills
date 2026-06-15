#!/usr/bin/env python3
"""
Arduino Board Auto-Detect
Wraps arduino-cli board list and provides structured output.
Usage:
  python board_autodetect.py              # Detect connected boards via arduino-cli
  python board_autodetect.py --json       # JSON output
"""

import json
import sys
import subprocess


def run_arduino_cli_list():
    """Run arduino-cli board list --json and parse output."""
    try:
        result = subprocess.run(
            ["arduino-cli", "board", "list", "--format", "json"],
            capture_output=True, text=True, timeout=30,
        )
        if result.returncode != 0:
            return []
        return json.loads(result.stdout)
    except (FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError):
        return []


def detect_boards():
    """Detect connected Arduino-compatible boards."""
    boards_raw = run_arduino_cli_list()
    result = []

    for entry in boards_raw:
        port = entry.get("port", {}).get("address", entry.get("address", "unknown"))
        protocol = entry.get("port", {}).get("protocol", entry.get("protocol", "unknown"))

        for board in entry.get("boards", []):
            result.append({
                "port": port,
                "protocol": protocol,
                "name": board.get("name", "Unknown"),
                "fqbn": board.get("fqbn", ""),
                "serial_number": board.get("serial_number", ""),
            })

    if not result:
        result.append({
            "note": "No boards detected or arduino-cli not available.",
            "help": "Run 'arduino-cli board list' manually to verify.",
        })

    return result


def main():
    if "--json" in sys.argv:
        print(json.dumps(detect_boards(), indent=2, ensure_ascii=False))
    else:
        boards = detect_boards()
        if boards and "note" in boards[0]:
            print(boards[0]["note"])
            print(boards[0]["help"])
        else:
            for i, b in enumerate(boards, 1):
                print(f"{i}. {b['name']} ({b['fqbn']})")
                print(f"   Port: {b['port']} ({b['protocol']})")


if __name__ == "__main__":
    main()
