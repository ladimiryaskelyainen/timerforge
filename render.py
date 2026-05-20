"""Render systemd service and timer units from a parsed job spec."""

from __future__ import annotations

from pathlib import Path

from spec import JobSpec


class RenderError(ValueError):
    """Raised when a spec value cannot be written into a unit file."""


def _one_line(value: str) -> str:
    if "\n" in value or "\r" in value:
        raise RenderError("unit values must be a single line")
    cleaned = value.strip()
    if not cleaned:
        raise RenderError("unit values must not be empty")
    return cleaned


def render_service(spec: JobSpec) -> str:
    lines = [
        "[Unit]",
        f"Description={_one_line(spec.description)}",
        "After=network-online.target",
        "Wants=network-online.target",
        "",
        "[Service]",
        "Type=oneshot",
        f"ExecStart={_one_line(spec.command)}",
        f"TimeoutStartSec={_one_line(spec.timeout)}",
    ]
    if spec.user:
        lines.append(f"User={_one_line(spec.user)}")
    if spec.working_directory:
        lines.append(f"WorkingDirectory={_one_line(spec.working_directory)}")
    return "\n".join(lines) + "\n"


def render_timer(spec: JobSpec) -> str:
    lines = [
        "[Unit]",
        f"Description=Timer for {_one_line(spec.description)}",
        "",
        "[Timer]",
        f"OnCalendar={_one_line(spec.schedule)}",
        f"Unit={spec.service_name}",
        f"Persistent={'true' if spec.persistent else 'false'}",
        "",
        "[Install]",
        "WantedBy=timers.target",
    ]
    return "\n".join(lines) + "\n"


def render_units(spec: JobSpec) -> dict[str, str]:
    return {
        spec.service_name: render_service(spec),
        spec.timer_name: render_timer(spec),
    }


def write_units(spec: JobSpec, out_dir: str | Path) -> list[Path]:
    target_dir = Path(out_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for name, text in render_units(spec).items():
        target = target_dir / name
        target.write_text(text, encoding="utf-8")
        written.append(target)
    return written
