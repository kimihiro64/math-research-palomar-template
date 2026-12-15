"""Audit the boundary between template files and a generated project."""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import shutil
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Final, cast

CONFIG_NAME: Final[str] = "distribution.json"


class DistributionFailure(RuntimeError):  # noqa: N818
    """Raised when private material could enter a public child."""


def template_root() -> Path:
    """Return the research template root."""
    return Path(__file__).resolve().parent.parent


def load_config(root: Path) -> dict[str, Any]:
    """Load and minimally validate the distribution configuration."""
    path = root / CONFIG_NAME
    data = cast(dict[str, Any], json.loads(path.read_text(encoding="utf-8")))
    if data.get("schema_version") != 1:
        raise DistributionFailure("unsupported distribution schema")
    for key in (
        "public_source",
        "public_allowlist",
        "public_export_exclude",
        "private_seed_paths",
        "child_private_denylist",
        "child_required_ignore_patterns",
    ):
        if key not in data:
            raise DistributionFailure(f"missing distribution key: {key}")
    return data


def public_files(public_root: Path, exclude_patterns: Sequence[str] = ()) -> list[str]:
    """Return all regular public skeleton files as normalized relative paths."""
    result: list[str] = []
    for current, directories, filenames in os.walk(public_root, topdown=True):
        current_path = Path(current)
        parent = current_path.relative_to(public_root).as_posix()
        prefix = "" if parent == "." else f"{parent}/"

        directories[:] = sorted(
            directory
            for directory in directories
            if directory != ".git"
            and not matches_export_exclude(f"{prefix}{directory}/__probe__", exclude_patterns)
        )
        for filename in sorted(filenames):
            path = current_path / filename
            normalized = f"{prefix}{filename}"
            if path.is_file() and not matches_export_exclude(normalized, exclude_patterns):
                result.append(normalized)
    return sorted(result)


def matches_allowlist(path: str, patterns: Sequence[str]) -> bool:
    """Return whether a normalized path matches an allowlist pattern."""
    return any(fnmatch.fnmatchcase(path, pattern) for pattern in patterns)


def matches_export_exclude(path: str, patterns: Sequence[str]) -> bool:
    """Return whether a path matches an export exclusion at any depth."""
    return matches_allowlist(path, patterns) or matches_allowlist(f"**/{path}", patterns)


def is_denied(path: str, denied: Sequence[str]) -> bool:
    """Return whether a normalized path is at or below a denied path."""
    normalized = path.strip("/").replace("\\", "/")
    return any(normalized == item or normalized.startswith(f"{item}/") for item in denied)


def audit_parent(root: Path) -> None:
    """Verify that the public skeleton is allowlisted and private seeds exist."""
    config = load_config(root)
    public_root = root / str(config["public_source"])
    if not public_root.is_dir():
        raise DistributionFailure(f"public source is missing: {public_root}")
    allowlist = cast(list[str], config["public_allowlist"])
    excludes = cast(list[str], config["public_export_exclude"])
    unexpected = [
        path
        for path in public_files(public_root, excludes)
        if not matches_allowlist(path, allowlist)
    ]
    if unexpected:
        raise DistributionFailure(
            "public skeleton has non-allowlisted files:\n" + "\n".join(unexpected)
        )
    denied = cast(list[str], config["child_private_denylist"])
    leaked = [path for path in public_files(public_root, excludes) if is_denied(path, denied)]
    if leaked:
        raise DistributionFailure("public skeleton contains private paths:\n" + "\n".join(leaked))
    seeds = cast(list[dict[str, str]], config["private_seed_paths"])
    missing = [entry["source"] for entry in seeds if not (root / entry["source"]).exists()]
    if missing:
        raise DistributionFailure("private seed paths are missing:\n" + "\n".join(missing))
    ignore_text = (public_root / ".gitignore").read_text(encoding="utf-8")
    required = cast(list[str], config["child_required_ignore_patterns"])
    absent = [pattern for pattern in required if pattern not in ignore_text.splitlines()]
    if absent:
        raise DistributionFailure("public .gitignore lacks private patterns:\n" + "\n".join(absent))
    print(f"parent distribution: clean ({len(public_files(public_root, excludes))} public files)")


def git_paths(child: Path, arguments: Sequence[str]) -> list[str]:
    """Return NUL-delimited paths from one Git command."""
    git = shutil.which("git")
    if git is None:
        raise DistributionFailure("Git was not found on PATH")
    result = subprocess.run(
        [git, "-C", str(child), *arguments],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise DistributionFailure(result.stderr.strip() or "Git path query failed")
    return [path.replace("\\", "/") for path in result.stdout.split("\0") if path]


def audit_child(root: Path, child: Path) -> None:
    """Verify the actual child index and staged paths contain no private files."""
    config = load_config(root)
    denied = cast(list[str], config["child_private_denylist"])
    tracked = git_paths(child, ("ls-files", "-z"))
    staged = git_paths(child, ("diff", "--cached", "--name-only", "-z"))
    leaked = sorted({path for path in [*tracked, *staged] if is_denied(path, denied)})
    if leaked:
        raise DistributionFailure("child Git index contains private paths:\n" + "\n".join(leaked))
    for entry in cast(list[dict[str, str]], config["private_seed_paths"]):
        destination = entry["destination"]
        local_path = child / destination
        if not local_path.exists():
            raise DistributionFailure(f"child private seed is missing: {destination}")
        git = shutil.which("git")
        if git is None:
            raise DistributionFailure("Git was not found on PATH")
        ignored = subprocess.run(
            [git, "-C", str(child), "check-ignore", "--quiet", "--", destination],
            check=False,
        )
        if ignored.returncode != 0:
            raise DistributionFailure(f"child private seed is not ignored: {destination}")
    print(f"child distribution: clean ({len(tracked)} tracked paths)")


def parse_arguments(arguments: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--child", type=Path)
    return parser.parse_args(arguments)


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the parent and optional child audit."""
    options = parse_arguments(arguments)
    root = template_root()
    try:
        audit_parent(root)
        if options.child is not None:
            audit_child(root, options.child.resolve())
    except DistributionFailure as error:
        print(f"distribution audit failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
