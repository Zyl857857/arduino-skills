#!/usr/bin/env python3
"""
Smart Serial Data Parser
Parses Arduino serial output, auto-detects format, and provides structured analysis.

Input:  Raw serial text (stdin or file)
Output: JSON with parsed data, format detection, anomaly flags

Supports: JSON, CSV, key=value pairs, printf patterns, NMEA GPS sentences
"""

import json
import re
import sys
from collections import defaultdict


# ─── Format Detectors ────────────────────────────────────────────────────────

def detect_format(line: str) -> str:
    """Detect the serial data format of a single line."""
    line = line.strip()
    if not line:
        return "empty"

    # JSON
    if line.startswith("{") and line.endswith("}"):
        return "json"
    if line.startswith("[") and line.endswith("]"):
        return "json_array"

    # NMEA GPS
    if re.match(r"^\$GP[A-Z]{3},", line):
        return "nmea_gps"

    # CSV with header-like content
    if "," in line and not line.startswith("AT"):
        parts = [p.strip() for p in line.split(",")]
        if len(parts) >= 2:
            # Check if looks like data (has numbers)
            if any(re.match(r"^-?\d+\.?\d*$", p) for p in parts):
                return "csv_numeric"

    # Key=Value pairs
    kv_pattern = re.findall(r"(\w+)\s*[:=]\s*(-?\d+\.?\d*)", line)
    if len(kv_pattern) >= 1:
        return "key_value"

    # Printf-style: "Label: value Label2: value2"
    printf_pattern = re.findall(r"(\w+)\s*:\s*(-?\d+\.?\d*)", line)
    if len(printf_pattern) >= 1:
        return "printf_style"

    # Just a number
    if re.match(r"^-?\d+\.?\d*$", line):
        return "numeric"

    return "text"


# ─── Parsers ─────────────────────────────────────────────────────────────────

def parse_key_value(line: str) -> dict:
    """Parse key=value or key:value pairs."""
    pairs = re.findall(r"(\w+)\s*[:=]\s*(-?\d+\.?\d*)", line)
    return {k.lower(): float(v) if "." in v else int(v) for k, v in pairs}


def parse_csv_numeric(line: str, headers: list = None) -> dict:
    """Parse numeric CSV line."""
    parts = [p.strip() for p in line.split(",")]
    numeric = []
    for p in parts:
        try:
            numeric.append(float(p) if "." in p else int(p))
        except ValueError:
            numeric.append(p)
    if headers and len(headers) == len(numeric):
        return dict(zip(headers, numeric))
    return {"values": numeric}


def parse_nmea(line: str) -> dict:
    """Parse NMEA GPS sentences."""
    # $GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,*47
    parts = line.strip().split(",")
    sentence_type = parts[0] if parts else ""
    return {
        "type": "nmea",
        "sentence": sentence_type,
        "fields": parts[1:],
    }


# ─── Anomaly Detection ───────────────────────────────────────────────────────

class AnomalyDetector:
    """Detects anomalies in time-series sensor data."""

    def __init__(self, window_size=20, spike_threshold=3.0):
        self.history = defaultdict(list)
        self.window_size = window_size
        self.spike_threshold = spike_threshold
        self.total_lines = 0
        self.empty_lines = 0

    def feed(self, key: str, value: float) -> str or None:
        """Feed a value and return anomaly message if detected."""
        hist = self.history[key]
        hist.append(value)
        if len(hist) > self.window_size:
            hist.pop(0)

        if len(hist) < 5:
            return None

        avg = sum(hist[:-1]) / (len(hist) - 1) if len(hist) > 1 else hist[0]
        if avg == 0:
            return None

        deviation = abs(value - avg) / abs(avg)
        if deviation > self.spike_threshold:
            return f"SPIKE: {key} = {value} (deviation: {deviation:.1f}x from avg {avg:.2f})"

        # Check for stuck values
        if len(hist) >= 5 and len(set(hist[-5:])) == 1:
            return f"STUCK: {key} = {value} (unchanged for 5 readings)"

        return None

    def feed_empty(self):
        self.empty_lines += 1

    def check_silence(self, line_count_since_last_data: int) -> str or None:
        if line_count_since_last_data > 50:
            return "SILENCE: No data for 50+ lines — check sensor connection"


# ─── Main Parser ─────────────────────────────────────────────────────────────

def parse_serial_stream(text: str) -> dict:
    """Main entry: parse a serial output text blob."""
    lines = text.strip().split("\n")
    formats = defaultdict(int)
    parsed_data = []
    anomalies = []
    detector = AnomalyDetector()
    silence_counter = 0

    # Try to detect headers from the first non-empty line
    inferred_headers = None

    for line_num, line in enumerate(lines, 1):
        fmt = detect_format(line)
        formats[fmt] += 1
        entry = {"line": line_num, "raw": line.strip(), "format": fmt}
        silence_counter = 0 if fmt != "empty" else silence_counter + 1

        try:
            if fmt == "key_value":
                kv = parse_key_value(line)
                entry["parsed"] = kv
                for k, v in kv.items():
                    if isinstance(v, (int, float)):
                        anomaly = detector.feed(k, v)
                        if anomaly:
                            anomalies.append({"line": line_num, "message": anomaly})

            elif fmt == "printf_style":
                kv = parse_key_value(line)
                entry["parsed"] = kv
                for k, v in kv.items():
                    if isinstance(v, (int, float)):
                        anomaly = detector.feed(k, v)
                        if anomaly:
                            anomalies.append({"line": line_num, "message": anomaly})

            elif fmt == "csv_numeric":
                data = parse_csv_numeric(line, inferred_headers)
                entry["parsed"] = data
                for k, v in data.items():
                    if isinstance(v, (int, float)):
                        anomaly = detector.feed(k, v)
                        if anomaly:
                            anomalies.append({"line": line_num, "message": anomaly})

                # Infer headers: if first CSV line has all-numeric values, treat as data
                # If it has text values, treat as header row
                if not inferred_headers and "values" in data:
                    if all(isinstance(v, str) for v in data["values"]):
                        inferred_headers = [v.lower() for v in data["values"]]

            elif fmt == "json":
                try:
                    entry["parsed"] = json.loads(line.strip())
                except json.JSONDecodeError:
                    pass

            elif fmt == "nmea_gps":
                entry["parsed"] = parse_nmea(line)

            elif fmt == "numeric":
                try:
                    val = float(line.strip())
                    entry["parsed"] = {"value": val}
                except ValueError:
                    pass

            elif fmt == "empty":
                detector.feed_empty()

        except Exception:
            entry["parsed"] = None

        parsed_data.append(entry)

    # Summary statistics
    total = len(lines)
    data_lines = total - formats.get("empty", 0) - formats.get("text", 0)

    return {
        "total_lines": total,
        "data_lines": data_lines,
        "format_distribution": dict(formats),
        "anomalies": anomalies,
        "data": parsed_data,
        "summary": "Serial data analysis complete.",
        "recommendations": _generate_recommendations(formats, anomalies),
    }


def _generate_recommendations(formats: dict, anomalies: list) -> list[str]:
    """Generate actionable recommendations."""
    recs = []
    if formats.get("text", 0) > formats.get("key_value", 0) + formats.get("csv_numeric", 0):
        recs.append("Tip: Use structured output (key=value or CSV) for easier data analysis")
    if formats.get("csv_numeric", 0) > 0:
        recs.append("CSV format detected — consider adding headers on the first line")
    for a in anomalies:
        if "SPIKE" in a.get("message", ""):
            recs.append("Spike detected. Check sensor wiring and power stability.")
            break
    return recs


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    else:
        text = sys.stdin.read()

    result = parse_serial_stream(text)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
