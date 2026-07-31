#!/usr/bin/env python3
"""Run the PaperHarness version bundled with phd-skills-codex."""

from __future__ import annotations

import sys
from pathlib import Path


sys.dont_write_bytecode = True
SKILL_ROOT = Path(__file__).resolve().parents[1]
VENDOR_SRC = SKILL_ROOT / "vendor" / "src"
sys.path.insert(0, str(VENDOR_SRC))


def missing_dependency_message(exc: ModuleNotFoundError) -> str:
    requirements = SKILL_ROOT / "vendor" / "requirements.txt"
    return (
        f"Missing Python dependency: {exc.name}\n"
        "Install the bundled PaperHarness runtime dependencies once with:\n"
        f'  "{sys.executable}" -m pip install -r "{requirements}"\n'
        "The PaperHarness source itself is already bundled; no separate clone "
        "or paperharness package installation is required."
    )


def main() -> int:
    try:
        from paperharness.cli import app
    except ModuleNotFoundError as exc:
        print(missing_dependency_message(exc), file=sys.stderr)
        return 3
    app()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
