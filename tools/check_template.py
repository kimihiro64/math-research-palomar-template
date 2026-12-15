"""Run research template verification gates with strict fail-fast semantics."""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path


class VerificationError(RuntimeError):
    """Raised immediately when one verification gate fails."""


def run(command: Sequence[str], cwd: Path) -> None:
    """Run one gate and hard-stop on a nonzero exit."""
    print(f"==> {' '.join(command)}", flush=True)
    result = subprocess.run(list(command), cwd=cwd, check=False)
    if result.returncode != 0:
        raise VerificationError(
            f"verification gate failed ({result.returncode}): {' '.join(command)}"
        )


def parse_arguments(arguments: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true", help="include the public Lean build")
    parser.add_argument("--mcp", action="store_true", help="also test the optional stdio server")
    return parser.parse_args(arguments)


def main(arguments: Sequence[str] | None = None) -> int:
    """Run all configured gates in a fixed fail-fast order."""
    options = parse_arguments(arguments)
    root = Path(__file__).resolve().parent.parent
    python = sys.executable
    gates: list[tuple[Sequence[str], Path]] = [
        ((python, "tools/validate_toml.py"), root),
        ((python, "tools/audit_distribution.py"), root),
        ((python, "tools/validate_skills.py"), root),
        (
            (
                python,
                "-m",
                "ruff",
                "format",
                "--no-cache",
                "--check",
                "tools",
                "test",
                ".research/tools",
                "public/scripts",
                "public/test/python",
            ),
            root,
        ),
        (
            (
                python,
                "-m",
                "ruff",
                "check",
                "--no-cache",
                "tools",
                "test",
                ".research/tools",
                "public/scripts",
                "public/test/python",
            ),
            root,
        ),
        ((python, "-m", "mypy"), root),
        ((python, "-m", "pytest"), root),
        ((python, "-m", "pytest", "test/python"), root / "public"),
        (
            (python, "scripts/check.py", "--profile", "research" if options.full else "fast"),
            root / "public",
        ),
    ]
    if options.mcp:
        paths = (".research/research_mcp", "mcp_tests")
        os.environ["MYPYPATH"] = str(root / ".research")
        gates.extend(
            [
                ((python, "-m", "ruff", "format", "--check", *paths), root),
                ((python, "-m", "ruff", "check", *paths), root),
                ((python, "-m", "mypy", "--platform", "linux", "--strict", *paths), root),
                ((python, "-m", "pytest", "mcp_tests"), root),
            ]
        )
    try:
        for command, cwd in gates:
            run(command, cwd)
    except VerificationError as error:
        print(error, file=sys.stderr)
        return 1
    print("research template verification passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
