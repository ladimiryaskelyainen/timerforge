"""Parse timerforge job spec files."""

from __future__ import annotations

import configparser
import re
from dataclasses import dataclass
from pathlib import Path

NAME_RE = re.compile(r"^[a-z][a-z0-9-]{1,40}$")
TRUE_VALUES = {"true", "yes", "1"}
FALSE_VALUES = {"false", "no", "0"}


class SpecError(ValueError):
    """Raised when a job spec is missing a section or a required key."""


@dataclass(frozen=True)
class JobSpec:
    name: str
    description: str
    command: str
    schedule: str
    user: str = ""
    working_directory: str = ""
    timeout: str = "300"
    persistent: bool = True

    @property
    def service_name(self) -> str:
        return f"{self.name}.service"

    @property
    def timer_name(self) -> str:
        return f"{self.name}.timer"


def _required(section: configparser.SectionProxy, key: str) -> str:
    value = section.get(key, "").strip()
    if not value:
        raise SpecError(f"missing required key: {key}")
    return value


def parse_spec(text: str, source: str = "<string>") -> JobSpec:
    parser = configparser.ConfigParser(interpolation=None)
    parser.optionxform = str
    try:
        parser.read_string(text, source=source)
    except configparser.Error as exc:
        raise SpecError(str(exc)) from exc

    if not parser.has_section("job"):
        raise SpecError("spec needs a [job] section")
    section = parser["job"]

    name = _required(section, "name")
    if not NAME_RE.match(name):
        raise SpecError(f"invalid job name: {name!r}")

    persistent = section.get("persistent", "true").strip().lower()
    if persistent not in TRUE_VALUES | FALSE_VALUES:
        raise SpecError(f"invalid persistent value: {persistent!r}")

    return JobSpec(
        name=name,
        description=section.get("description", "").strip() or f"{name} job",
        command=_required(section, "command"),
        schedule=_required(section, "schedule"),
        user=section.get("user", "").strip(),
        working_directory=section.get("working_directory", "").strip(),
        timeout=section.get("timeout", "300").strip() or "300",
        persistent=persistent in TRUE_VALUES,
    )


def load_spec(path: str | Path) -> JobSpec:
    source = Path(path)
    return parse_spec(source.read_text(encoding="utf-8"), source=str(source))
