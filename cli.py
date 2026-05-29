"""Command line entry point for timerforge."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from render import RenderError, render_units, write_units
from spec import SpecError, load_spec


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="timerforge",
        description="Render systemd service and timer units from a job spec file.",
    )
    parser.add_argument("spec", help="path to the job spec file")
    parser.add_argument(
        "--out",
        default="units",
        help="directory for generated units (default: units)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print the units instead of writing them",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        spec = load_spec(args.spec)
        units = render_units(spec)
    except (OSError, SpecError, RenderError) as exc:
        print(f"timerforge: {exc}", file=sys.stderr)
        return 2

    if args.dry_run:
        for name in sorted(units):
            print(f"# {name}")
            print(units[name], end="")
        return 0

    for path in write_units(spec, Path(args.out)):
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
