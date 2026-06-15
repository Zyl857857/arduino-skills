#!/usr/bin/env python3
"""
Arduino Compile Error Parser
Parses arduino-cli / Arduino IDE compilation output and structures errors.
Matches error patterns from references/error-patterns.md for human-readable diagnosis.

Input: Raw compile output (stdin or file)
Output: JSON structured error list with explanations and suggested fixes
"""

import re
import json
import sys


# ─── Error Pattern Database ──────────────────────────────────────────────────

ERROR_PATTERNS = [
    {
        "id": "E1",
        "name": "Undefined setup/loop",
        "pattern": re.compile(r"undefined reference to [`'](setup|loop)'", re.IGNORECASE),
        "severity": "error",
        "fix": "Ensure both void setup() and void loop() are defined (even if empty). Check for typos in function names.",
    },
    {
        "id": "E2",
        "name": "Syntax error — missing character",
        "pattern": re.compile(r"expected ['`]([;,\}\{])['`] before", re.IGNORECASE),
        "severity": "error",
        "fix": "Check the line before the reported error. Usually a missing semicolon, comma, or brace.",
    },
    {
        "id": "E3",
        "name": "Not declared in scope",
        "pattern": re.compile(r"['`]([^'`]+)['`]\s+was not declared in this scope", re.IGNORECASE),
        "severity": "error",
        "fix": "1) Check for typos in variable/function name. 2) Did you #include the library? 3) Variable declared in setup() not accessible in loop() — move to global scope.",
    },
    {
        "id": "E4",
        "name": "Missing library",
        "pattern": re.compile(r"fatal error:\s*([^:\n]+):\s*No such file or directory", re.IGNORECASE),
        "severity": "error",
        "fix": 'Install the library: arduino-cli lib install "<lib-name>". Check that the #include name matches the installed library name.',
    },
    {
        "id": "E5",
        "name": "Multiple definition",
        "pattern": re.compile(r"multiple definition of [`']([^'`]+)'", re.IGNORECASE),
        "severity": "error",
        "fix": "Same function/variable defined in multiple places. Use 'inline' for functions in .h files, or rename conflicting globals.",
    },
    {
        "id": "E6",
        "name": "No member named",
        "pattern": re.compile(r"['`](?:class\s+)?([^'`]+)['`]\s+has no member named\s+['`]([^'`]+)['`]", re.IGNORECASE),
        "severity": "error",
        "fix": "Method doesn't exist on that object. Check: 1) Library version (API may have changed). 2) Correct object type. 3) Typo in method name.",
    },
    {
        "id": "E7",
        "name": "No matching function",
        "pattern": re.compile(r"no matching function for call to\s+['`]([^'`]+)['`]", re.IGNORECASE),
        "severity": "error",
        "fix": "Wrong number or type of arguments. Check the library examples for the correct API call signature.",
    },
    {
        "id": "E8",
        "name": "Low memory warning",
        "pattern": re.compile(r"Low memory available.*stability problems", re.IGNORECASE),
        "severity": "warning",
        "fix": "Global RAM usage too high (>75%). Use F() macro for Serial strings. Reduce library buffer sizes. Move large arrays to stack (local). Switch to smaller data types (int8_t, int16_t).",
    },
    {
        "id": "E9",
        "name": "Flash overflow",
        "pattern": re.compile(r"(?:text section exceeds|Sketch uses \d+ bytes.*Maximum is \d+ bytes|does not fit in)", re.IGNORECASE),
        "severity": "error",
        "fix": "Compiled binary exceeds flash. Remove unused #includes (they still compile!). Disable debug Serial.print calls. Remove unused functions. Upgrade to a board with more flash.",
    },
    {
        "id": "E10",
        "name": "Brownout / power issue",
        "pattern": re.compile(r"(?:brownout|BODS|BOD)", re.IGNORECASE),
        "severity": "error",
        "fix": "Power supply can't deliver enough current during WiFi TX (ESP: 300-500mA peak). Use better USB cable or 1A+ PSU. Add 100-470μF cap across VCC/GND.",
    },
    {
        "id": "E11",
        "name": "String literal too long",
        "pattern": re.compile(r"(?:string literal too long|exceeds maximum)", re.IGNORECASE),
        "severity": "error",
        "fix": "Long string literals overflow AVR SRAM. Use F() macro: Serial.println(F(\"long text here\")). Or store in PROGMEM.",
    },
    {
        "id": "E12",
        "name": "Constant too large for type",
        "pattern": re.compile(r"(?:overflow in implicit constant|integer constant.*too large|truncation from)", re.IGNORECASE),
        "severity": "warning",
        "fix": "Integer constant exceeds the range of the target type. Use UL suffix for unsigned long: 100000UL. Or use int32_t/uint32_t explicitly.",
    },
    {
        "id": "E13",
        "name": "Narrowing conversion",
        "pattern": re.compile(r"(?:narrowing conversion|conversion from.*to.*changes value)", re.IGNORECASE),
        "severity": "warning",
        "fix": "Implicit narrowing conversion loses precision. Use explicit cast or larger target type.",
    },
    {
        "id": "E14",
        "name": "Deprecated API warning",
        "pattern": re.compile(r"(?:deprecated|'([^']+)' is deprecated)", re.IGNORECASE),
        "severity": "warning",
        "fix": "Library API has changed. Check library release notes and examples for the new API. Update your code to use the current methods.",
    },
    {
        "id": "E15",
        "name": "VLA (Variable Length Array) on stack",
        "pattern": re.compile(r"(?:variable length array|VLA)", re.IGNORECASE),
        "severity": "warning",
        "fix": "Dynamic array sizing on stack can cause stack overflow. Use malloc/free (heap) or fixed-size array instead.",
    },
]


# ─── Upload Error Patterns ───────────────────────────────────────────────────

UPLOAD_PATTERNS = [
    {
        "id": "U1",
        "name": "stk500_getsync — Board not responding",
        "pattern": re.compile(r"stk500_getsync.*not in sync", re.IGNORECASE),
        "severity": "error",
        "fix": "Board not responding. 1) Correct board/port selected? 2) Close Serial Monitor. 3) Press reset button just before upload. 4) Check bootloader (old bootloader vs new). 5) Clone boards need CH340 driver.",
    },
    {
        "id": "U2",
        "name": "Serial port access denied",
        "pattern": re.compile(r"(?:can't open device|Access is denied|Permission denied)", re.IGNORECASE),
        "severity": "error",
        "fix": "Serial port is in use. Close Serial Monitor, Serial Plotter, and any other terminal programs. On Windows: check Device Manager.",
    },
    {
        "id": "U5",
        "name": "USB device not found (Leonardo/Micro)",
        "pattern": re.compile(r"(?:did not find any USB|usbdev_open.*failed)", re.IGNORECASE),
        "severity": "error",
        "fix": "Leonardo/Micro (ATmega32U4) reset sequence: 1) Hold Reset button. 2) Click Upload in IDE. 3) Release Reset when 'Uploading...' appears.",
    },
    {
        "id": "U6",
        "name": "ESP32 connect failed",
        "pattern": re.compile(r"(?:Failed to connect to ESP32|Timed out waiting for packet)", re.IGNORECASE),
        "severity": "error",
        "fix": "ESP32 not in download mode. 1) Hold BOOT button. 2) Press EN (reset). 3) Release EN. 4) Release BOOT. Or try lower upload speed (115200).",
    },
    {
        "id": "U7",
        "name": "ESP32 wrong boot mode",
        "pattern": re.compile(r"(?:Wrong boot mode|GPIO0 is HIGH)", re.IGNORECASE),
        "severity": "error",
        "fix": "GPIO0 must be LOW for download mode. Hold BOOT button during entire upload. Check for external pull-up on GPIO0.",
    },
    {
        "id": "U4",
        "name": "Verification error",
        "pattern": re.compile(r"(?:verification error|first mismatch at byte)", re.IGNORECASE),
        "severity": "error",
        "fix": "Flash write verification failed. Try again. If persistent: bad USB cable, flash wear, or wrong voltage.",
    },
    {
        "id": "U8",
        "name": "RP2040 not in BOOTSEL mode",
        "pattern": re.compile(r"(?:No drive to deploy|Cannot find drive|BOOTSEL)", re.IGNORECASE),
        "severity": "error",
        "fix": "Pico not in bootloader mode. 1) Hold BOOTSEL button. 2) Plug in USB. 3) Release BOOTSEL. A drive (RPI-RP2) should appear. Then upload.",
    },
]


def parse_compile_output(text: str) -> dict:
    """Parse compilation output and return structured errors."""
    lines = text.split("\n")
    issues = []
    seen_patterns = set()

    for pattern_group in ERROR_PATTERNS:
        for match in pattern_group["pattern"].finditer(text):
            if pattern_group["id"] not in seen_patterns:
                seen_patterns.add(pattern_group["id"])
                issue = {
                    "id": pattern_group["id"],
                    "name": pattern_group["name"],
                    "severity": pattern_group["severity"],
                    "fix": pattern_group["fix"],
                }
                # Extract matched text for context
                try:
                    start = max(0, match.start() - 50)
                    end = min(len(text), match.end() + 50)
                    issue["context"] = "..." + text[start:end].strip() + "..."
                except Exception:
                    issue["context"] = match.group(0)[:100]
                issues.append(issue)

    return issues


def parse_upload_output(text: str) -> dict:
    """Parse upload output and return structured errors."""
    issues = []
    seen = set()

    for pattern_group in UPLOAD_PATTERNS:
        for match in pattern_group["pattern"].finditer(text):
            if pattern_group["id"] not in seen:
                seen.add(pattern_group["id"])
                issue = {
                    "id": pattern_group["id"],
                    "name": pattern_group["name"],
                    "severity": pattern_group["severity"],
                    "fix": pattern_group["fix"],
                    "context": match.group(0)[:120],
                }
                issues.append(issue)

    return issues


def parse_output(text: str) -> dict:
    """Parse either compile or upload output, auto-detecting type."""
    is_upload = any(kw in text.lower() for kw in ["avrdude", "upload", "esptool", "bootloader", "flashing"])
    is_compile = any(kw in text.lower() for kw in ["error:", "warning:", "undefined", "fatal error", "compilation"])

    result = {
        "type": "unknown",
        "issues": [],
        "summary": {"errors": 0, "warnings": 0, "infos": 0},
    }

    if is_upload and is_compile:
        result["type"] = "mixed"
        result["issues"] = parse_compile_output(text) + parse_upload_output(text)
    elif is_upload:
        result["type"] = "upload"
        result["issues"] = parse_upload_output(text)
    elif is_compile:
        result["type"] = "compile"
        result["issues"] = parse_compile_output(text)

    if not result["issues"] and text.strip():
        # Fallback: try both
        compile_issues = parse_compile_output(text)
        upload_issues = parse_upload_output(text)
        if compile_issues:
            result["type"] = "compile"
            result["issues"] = compile_issues
        elif upload_issues:
            result["type"] = "upload"
            result["issues"] = upload_issues

    # Count by severity
    for issue in result["issues"]:
        key = issue["severity"] + "s"
        result["summary"][key] = result["summary"].get(key, 0) + 1

    return result


def main():
    if len(sys.argv) > 1:
        # Read from file
        with open(sys.argv[1], "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
    else:
        # Read from stdin
        text = sys.stdin.read()

    result = parse_output(text)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
