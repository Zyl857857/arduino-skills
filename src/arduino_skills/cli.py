#!/usr/bin/env python3
"""
Arduino Assistant — Unified CLI entry point.

Usage:
    arduino-skills analyze sketch.ino
    arduino-skills hardware bom sketch.ino
    arduino-skills serial parse log.txt
    arduino-skills debug compile build.log
    arduino-skills optimize memory sketch.ino --arch esp32:esp32:esp32
"""

import json
import sys
from pathlib import Path


def _get_scripts_dir() -> Path:
    """Resolve the skills/arduino-skills/scripts/ directory."""
    # When installed via pip: look relative to this file
    candidates = [
        Path(__file__).resolve().parent.parent.parent / "skills" / "arduino-skills" / "scripts",
        Path.cwd() / "skills" / "arduino-skills" / "scripts",
        Path.home() / ".claude" / "skills" / "arduino-skills" / "scripts",
    ]
    for cand in candidates:
        if cand.is_dir():
            return cand
    # Fallback: assume scripts are on sys.path
    return Path(".")


def _run_script(script_name: str, *args, stdin_data: str | None = None) -> str:
    """Run a script from the skills scripts directory and return stdout."""
    import subprocess

    scripts_dir = _get_scripts_dir()
    script_path = scripts_dir / script_name

    if not script_path.exists():
        return json.dumps({
            "error": f"Script not found: {script_name}",
            "searched": str(script_path),
            "hint": "Ensure skills/arduino-skills/scripts/ exists relative to the CLI.",
        })

    cmd = [sys.executable, str(script_path), *args]
    env = {"PYTHONIOENCODING": "utf-8", **__import__("os").environ}

    result = subprocess.run(
        cmd, capture_output=True, text=True, timeout=30, env=env,
        input=stdin_data,
    )

    if result.returncode != 0:
        return json.dumps({
            "error": f"Script failed: {script_name}",
            "stderr": result.stderr.strip()[-500:],
            "stdout": result.stdout.strip()[-500:],
        })

    return result.stdout


def _read_input(filepath: str | None = None) -> str:
    """Read from file or stdin."""
    if filepath:
        return Path(filepath).read_text(encoding="utf-8", errors="replace")
    return sys.stdin.read()


def _to_json(text: str) -> dict:
    """Try to parse as JSON, return raw text dict on failure."""
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"raw_output": text}


def _build_app():
    """Build the Typer CLI application. Lazy-imported for fast startup."""
    import typer
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.markdown import Markdown

    console = Console()
    app = typer.Typer(
        name="arduino-skills",
        help="AI-powered full-lifecycle Arduino development toolkit.",
        no_args_is_help=True,
        rich_markup_mode="rich",
    )

    # ── Subcommand groups ──────────────────────────────────────────────────
    hardware_app = typer.Typer(help="Hardware design & reverse engineering", no_args_is_help=True)
    serial_app = typer.Typer(help="Smart serial monitor analysis", no_args_is_help=True)
    debug_app = typer.Typer(help="Error diagnosis & debugging", no_args_is_help=True)
    optimize_app = typer.Typer(help="Production optimization", no_args_is_help=True)

    # ══════════════════════════════════════════════════════════════════════════
    # analyze — Module 2 entry point
    # ══════════════════════════════════════════════════════════════════════════
    @app.command()
    def analyze(
        sketch: str = typer.Argument(..., help="Path to .ino Arduino sketch"),
        output: str = typer.Option(None, "--output", "-o", help="Save JSON to file"),
        json_only: bool = typer.Option(False, "--json", "-j", help="Output raw JSON only"),
    ):
        """Analyze an Arduino sketch: libraries, pins, protocols, devices."""
        result = _run_script("sketch_analyzer.py", sketch)
        data = _to_json(result)

        if output:
            Path(output).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
            console.print(f"[green]Saved to {output}[/green]")
            return

        if json_only:
            console.print(result)
            return

        _display_analysis(data, console)

    # ══════════════════════════════════════════════════════════════════════════
    # hardware subcommands — Module 1 & 2
    # ══════════════════════════════════════════════════════════════════════════
    @hardware_app.command()
    def check_pins(
        arch: str = typer.Argument(..., help="Architecture FQBN: esp32:esp32:esp32, arduino:avr:uno, rp2040:rp2040:rpipico"),
        pins_json: str = typer.Argument(..., help="JSON list of {pin, function, device}"),
    ):
        """Validate pin assignments for conflicts and risks."""
        result = _run_script("pin_checker.py", arch, pins_json)
        data = _to_json(result)

        arch_name = data.get("architecture", arch)
        voltage = data.get("voltage", "?")
        console.print(f"\n[bold]Architecture:[/bold] {arch_name} ({voltage})")

        errors = data.get("errors", [])
        warnings = data.get("warnings", [])
        infos = data.get("info", [])

        if errors:
            console.print("\n[bold red]🔴 ERRORS:[/bold red]")
            for e in errors:
                pin = e.get("pin", "?")
                console.print(f"  [red]Pin {pin}:[/red] {e.get('message', str(e))}")

        if warnings:
            console.print("\n[bold yellow]🟡 WARNINGS:[/bold yellow]")
            for w in warnings:
                pin = w.get("pin", "?")
                console.print(f"  [yellow]Pin {pin}:[/yellow] {w.get('message', str(w))}")

        if not errors and not warnings:
            console.print("\n[bold green]✅ All pins validated — no conflicts found.[/bold green]")

        if infos:
            console.print("\n[dim]ℹ️  Info:[/dim]")
            for i in infos[:3]:
                console.print(f"  [dim]{i.get('message', str(i))}[/dim]")

    @hardware_app.command()
    def circuit(
        sketch: str = typer.Argument(..., help="Path to .ino sketch"),
        json_only: bool = typer.Option(False, "--json", "-j", help="Raw JSON output"),
    ):
        """Reverse-engineer physical circuit connections from code."""
        analysis = _run_script("sketch_analyzer.py", sketch)
        result = _run_script("circuit_reverse.py", stdin_data=analysis)
        data = _to_json(result)

        if json_only:
            console.print(json.dumps(data, indent=2, ensure_ascii=False))
            return

        console.print("\n[bold]🔍 Circuit Inference[/bold]\n")

        # Buses
        buses = data.get("buses", {})
        if buses.get("i2c"):
            console.print(f"[cyan]I2C Bus:[/cyan] {', '.join(buses['i2c'])}")
        if buses.get("spi"):
            console.print(f"[cyan]SPI Bus:[/cyan] {', '.join(buses['spi'])}")
        if buses.get("protocols_detected"):
            console.print(f"[cyan]Protocols:[/cyan] {', '.join(buses['protocols_detected'])}")
        console.print()

        # Connections
        for conn in data.get("connections", []):
            ctype = conn.get("type", "device")
            if ctype == "pull_resistor":
                console.print(f"  [dim]Pull-up: {conn.get('signal')} → {conn.get('value')} ({conn.get('device')})[/dim]")
            elif ctype == "bus":
                pass  # Already shown above
            else:
                console.print(f"  [bold]{conn.get('device', '?')}[/bold] ({conn.get('protocol', '?')})")
                for pin in conn.get("wiring", [])[:4]:
                    console.print(f"    {pin}")
                for note in conn.get("notes", [])[:2]:
                    console.print(f"    [dim]{note}[/dim]")

        # Warnings
        for w in data.get("warnings", []):
            console.print(f"\n[yellow]⚠️  {w}[/yellow]")

        # Power
        for p in data.get("power_requirements", []):
            console.print(f"[yellow]⚡ {p}[/yellow]")

    @hardware_app.command()
    def bom(
        sketch: str = typer.Argument(..., help="Path to .ino sketch"),
    ):
        """Generate Bill of Materials from code analysis."""
        analysis = _run_script("sketch_analyzer.py", sketch)
        circuit_data = _run_script("circuit_reverse.py", stdin_data=analysis)
        result = _run_script("bom_generator.py", stdin_data=circuit_data)

        # The BOM generator outputs Markdown directly
        console.print(Markdown(result))

    # ══════════════════════════════════════════════════════════════════════════
    # serial subcommands — Module 3
    # ══════════════════════════════════════════════════════════════════════════
    @serial_app.command()
    def parse(
        logfile: str = typer.Argument(..., help="Path to serial log file"),
        json_only: bool = typer.Option(False, "--json", "-j", help="Raw JSON output"),
    ):
        """Parse and analyze Arduino serial output with anomaly detection."""
        result = _run_script("serial_smart_parser.py", logfile)
        data = _to_json(result)

        if json_only:
            console.print(json.dumps(data, indent=2, ensure_ascii=False))
            return

        console.print(f"\n[bold]📊 Serial Analysis[/bold]")
        console.print(f"  Lines: {data.get('total_lines', 0)}  |  "
                      f"Data lines: {data.get('data_lines', 0)}")

        fmt_dist = data.get("format_distribution", {})
        if fmt_dist:
            fmts = ", ".join(f"{k}:{v}" for k, v in fmt_dist.items() if v > 0)
            console.print(f"  Formats: {fmts}")

        anomalies = data.get("anomalies", [])
        if anomalies:
            console.print(f"\n[bold red]🔴 Anomalies ({len(anomalies)}):[/bold red]")
            for a in anomalies:
                line = a.get("line", "?")
                console.print(f"  [red]Line {line}:[/red] {a.get('message', str(a))}")
        else:
            console.print("\n[green]✅ No anomalies detected.[/green]")

        recs = data.get("recommendations", [])
        if recs:
            console.print("\n[bold]💡 Suggestions:[/bold]")
            for r in recs:
                console.print(f"  • {r}")

    # ══════════════════════════════════════════════════════════════════════════
    # debug subcommands — Module 4
    # ══════════════════════════════════════════════════════════════════════════
    @debug_app.command()
    def compile(
        logfile: str = typer.Argument(..., help="Path to build error log (or '-' for stdin)"),
        json_only: bool = typer.Option(False, "--json", "-j", help="Raw JSON output"),
    ):
        """Parse Arduino compile/upload errors into human-readable fixes."""
        if logfile == "-":
            text = sys.stdin.read()
            import tempfile, os
            with tempfile.NamedTemporaryFile(mode="w", suffix=".log", delete=False, encoding="utf-8") as f:
                f.write(text)
                tmp = f.name
            result = _run_script("compile_error_parser.py", tmp)
            os.unlink(tmp)
        else:
            result = _run_script("compile_error_parser.py", logfile)

        data = _to_json(result)

        if json_only:
            console.print(json.dumps(data, indent=2, ensure_ascii=False))
            return

        etype = data.get("type", "unknown")
        issues = data.get("issues", [])
        summary = data.get("summary", {})

        console.print(f"\n[bold]🐛 Error Diagnosis[/bold]  ({etype})")
        console.print(f"  Found: {summary.get('errors', 0)} errors, "
                      f"{summary.get('warnings', 0)} warnings")

        if not issues:
            console.print("\n[green]No known error patterns matched. Check the raw output.[/green]")
            return

        for issue in issues:
            icon = "🔴" if issue.get("severity") == "error" else "🟡"
            console.print(f"\n  {icon} [bold]{issue.get('id')}: {issue.get('name')}[/bold]")
            console.print(f"  [dim]Fix:[/dim] {issue.get('fix', '')}")

    # ══════════════════════════════════════════════════════════════════════════
    # optimize subcommands — Module 5
    # ══════════════════════════════════════════════════════════════════════════
    @optimize_app.command()
    def memory(
        sketch: str = typer.Argument(..., help="Path to .ino sketch"),
        arch: str = typer.Option("arduino:avr:uno", "--arch", "-a", help="Target board FQBN"),
        json_only: bool = typer.Option(False, "--json", "-j", help="Raw JSON output"),
    ):
        """Estimate flash/RAM memory usage for a sketch on a target board."""
        analysis = _run_script("sketch_analyzer.py", sketch)
        result = _run_script("memory_estimator.py", "-", arch, stdin_data=analysis)
        data = _to_json(result)

        if json_only:
            console.print(json.dumps(data, indent=2, ensure_ascii=False))
            return

        arch_name = data.get("architecture", arch)
        family = data.get("arch_family", "?")

        console.print(f"\n[bold]📐 Memory Budget[/bold] — {arch_name} ({family})")
        console.print(f"  Flash: {data['estimated_flash']:,} / {data['flash_capacity']:,} bytes "
                      f"({data['flash_pct']}%)")
        console.print(f"  RAM:   {data['estimated_ram']:,} / {data['ram_capacity']:,} bytes "
                      f"({data['ram_pct']}%)")

        # Visual bar
        flash_bar = _bar(data["flash_pct"])
        ram_bar = _bar(data["ram_pct"])
        console.print(f"  Flash [{flash_bar}] {data['flash_pct']}%")
        console.print(f"  RAM   [{ram_bar}] {data['ram_pct']}%")

        warnings = data.get("warnings", [])
        if warnings:
            console.print(f"\n[bold yellow]⚠️  Warnings:[/bold yellow]")
            for w in warnings:
                console.print(f"  [yellow]• {w}[/yellow]")

        tips = data.get("optimization_tips", [])
        if tips:
            console.print(f"\n[bold]💡 Optimization Tips:[/bold]")
            for t in tips:
                console.print(f"  • {t}")

        # Library breakdown
        breakdown = data.get("breakdown", [])
        if breakdown:
            console.print(f"\n[dim]Library Breakdown:[/dim]")
            for b in breakdown:
                note = f" — {b['note']}" if b.get("note") else ""
                console.print(f"  [dim]{b['library']}: flash={b['flash_cost']}B ram={b['ram_cost']}B{note}[/dim]")

    # ══════════════════════════════════════════════════════════════════════════
    # Mount subcommand groups
    # ══════════════════════════════════════════════════════════════════════════
    app.add_typer(hardware_app, name="hardware")
    app.add_typer(serial_app, name="serial")
    app.add_typer(debug_app, name="debug")
    app.add_typer(optimize_app, name="optimize")

    return app


def _bar(pct: float, width: int = 20) -> str:
    """Generate a unicode bar chart string."""
    if pct <= 0:
        return "▱" * width
    filled = max(1, int(pct / 100 * width))
    if pct > 100:
        return "🟥" * min(width, 10) + f" {pct}%"

    if pct > 90:
        color = "🟥"
    elif pct > 70:
        color = "🟨"
    else:
        color = "🟩"

    if filled >= width:
        return color * width
    return color * filled + "▱" * (width - filled)


def _display_analysis(data: dict, console) -> None:
    """Rich display of sketch analysis results."""
    console.print(f"\n[bold]📄 {Path(data.get('file', '')).name}[/bold] "
                  f"({data.get('size_bytes', 0):,} bytes)")

    # Libraries & Devices
    devices = data.get("inferred_devices", [])
    if devices:
        console.print("\n[bold]🔌 Libraries & Inferred Devices:[/bold]")
        for d in devices:
            proto = d.get("protocol", "?")
            console.print(f"  • {d['library']} → [cyan]{d['device']}[/cyan] ({proto})")

    # Pin defines
    pin_defs = data.get("pin_defines", [])
    if pin_defs:
        console.print(f"\n[bold]📌 Pin Defines ({len(pin_defs)}):[/bold]")
        for pd in pin_defs:
            console.print(f"  • {pd['name']} = {pd['value']}")

    # Pin usage
    pin_usage = data.get("pin_usage", [])
    if pin_usage:
        console.print(f"\n[bold]⚡ Pin Usage:[/bold]")
        for pu in pin_usage:
            funcs = [u["function"] for u in pu.get("usages", [])]
            console.print(f"  • Pin {pu['pin']}: {', '.join(funcs)}")

    # Communication protocols
    protos = data.get("communication_protocols", [])
    if protos:
        console.print(f"\n[bold]📡 Protocols:[/bold] {', '.join(protos)}")

    # Control patterns
    patterns = data.get("control_patterns", [])
    if patterns:
        console.print(f"\n[bold]🔄 Patterns:[/bold] {', '.join(patterns)}")


def main():
    """Entry point. Builds and runs the Typer app."""
    app = _build_app()
    app()


if __name__ == "__main__":
    main()
