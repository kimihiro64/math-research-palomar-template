"""Parse every maintained TOML file before downstream tools consume it."""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path


def main() -> int:
    """Parse maintained TOML files and report failures."""
    root = Path(__file__).resolve().parent.parent
    paths = sorted(
        path
        for path in root.rglob("*.toml")
        if not {".git", ".venv", ".lake", "work"}.intersection(path.relative_to(root).parts)
    )
    failures: list[str] = []
    for path in paths:
        try:
            with path.open("rb") as stream:
                tomllib.load(stream)
        except (OSError, tomllib.TOMLDecodeError) as error:
            failures.append(f"{path.relative_to(root).as_posix()}: {error}")
    if failures:
        print("TOML validation failed:\n" + "\n".join(failures), file=sys.stderr)
        return 1
    print(f"TOML validation: clean ({len(paths)} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
