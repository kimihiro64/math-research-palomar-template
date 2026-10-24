"""Freeze and verify the public repository boundary for an autonomous session."""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import shutil
import subprocess
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Final, cast

from research_state import StateFailure, repository_root, validate_state

PROTECTED_PUBLIC: Final[tuple[str, ...]] = (
    "Challenge.lean",
    "Solution.lean",
    "comparator.json",
    "formalization.yaml",
    "lean-toolchain",
    "lakefile.toml",
    "lake-manifest.json",
)
PROTECTED_PRIVATE: Final[tuple[str, ...]] = (
    ".research/GOAL.json",
    ".research/LIVE_OBLIGATION.json",
)


class GuardFailure(RuntimeError):  # noqa: N818
    """Raised when repository state drifts outside the active work item."""


def git(root: Path, *arguments: str) -> str:
    """Run a read-only Git query with a resolved executable."""
    executable = shutil.which("git")
    if executable is None:
        raise GuardFailure("Git was not found on PATH")
    result = subprocess.run(
        [executable, *arguments],
        cwd=root,
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise GuardFailure(result.stderr.strip() or f"Git failed: {' '.join(arguments)}")
    return result.stdout


def file_hash(path: Path) -> str | None:
    """Return a SHA-256 hash for a file, or None when absent."""
    if not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def head_revision(root: Path) -> str | None:
    """Return HEAD, or None for a valid repository with no first commit."""
    executable = shutil.which("git")
    if executable is None:
        raise GuardFailure("Git was not found on PATH")
    result = subprocess.run(
        [executable, "rev-parse", "--verify", "HEAD"],
        cwd=root,
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode == 0:
        return result.stdout.strip()
    if git(root, "rev-parse", "--is-inside-work-tree").strip() == "true":
        return None
    raise GuardFailure(result.stderr.strip() or "cannot resolve repository HEAD")


def index_fingerprint(root: Path) -> str:
    """Return a stable fingerprint of the staged bootstrap baseline."""
    listing = git(root, "ls-files", "--stage", "-z")
    return hashlib.sha256(listing.encode("utf-8")).hexdigest()


def public_changes(root: Path) -> list[str]:
    """Return modified and untracked nonignored public paths."""
    if head_revision(root) is None:
        changed = git(root, "diff", "--name-only", "-z").split("\0")
    else:
        changed = git(root, "diff", "--name-only", "-z", "HEAD").split("\0")
    untracked = git(root, "ls-files", "--others", "--exclude-standard", "-z").split("\0")
    return sorted({path.replace("\\", "/") for path in [*changed, *untracked] if path})


def runtime_path(root: Path) -> Path:
    """Return the ignored active-session record path."""
    return root / ".research" / "runtime" / "session.json"


def load_session(root: Path) -> dict[str, Any]:
    """Load the active session record."""
    path = runtime_path(root)
    if not path.is_file():
        raise GuardFailure("no active session; run session_guard.py start")
    return cast(dict[str, Any], json.loads(path.read_text(encoding="utf-8")))


def path_allowed(path: str, patterns: Sequence[str]) -> bool:
    """Return whether a changed public path matches an authorized glob."""
    return any(fnmatch.fnmatchcase(path, pattern) for pattern in patterns)


def start(root: Path) -> dict[str, Any]:
    """Start a session from a clean public Git worktree."""
    state = validate_state(root)
    path = runtime_path(root)
    if path.exists():
        raise GuardFailure("an active session already exists")
    changes = public_changes(root)
    if changes:
        raise GuardFailure("session start requires a clean public worktree:\n" + "\n".join(changes))
    work = state["CURRENT_WORK.json"]
    goal = state["GOAL.json"]
    live = state["LIVE_OBLIGATION.json"]
    hashes = {
        relative: file_hash(root / relative) for relative in (*PROTECTED_PUBLIC, *PROTECTED_PRIVATE)
    }
    session: dict[str, Any] = {
        "schema_version": 1,
        "session_id": datetime.now(UTC).strftime("SESSION-%Y%m%dT%H%M%SZ"),
        "started_at": datetime.now(UTC).isoformat(),
        "branch": git(root, "branch", "--show-current").strip(),
        "head": head_revision(root),
        "index_fingerprint": index_fingerprint(root),
        "goal_id": goal["goal_id"],
        "obligation_id": live["obligation_id"],
        "work_id": work["work_id"],
        "allowed_paths": work["allowed_paths"],
        "protected_hashes": hashes,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(session, indent=2) + "\n", encoding="utf-8", newline="\n")
    return session


def verify(root: Path) -> dict[str, Any]:
    """Verify branch, HEAD, private goal, and public-path scope."""
    state = validate_state(root)
    session = load_session(root)
    if git(root, "branch", "--show-current").strip() != session["branch"]:
        raise GuardFailure("Git branch changed during the session")
    current_head = head_revision(root)
    if current_head != session["head"]:
        raise GuardFailure("HEAD changed during the session; close and restart after checkpointing")
    if current_head is None and index_fingerprint(root) != session["index_fingerprint"]:
        raise GuardFailure("Git index changed during the unborn-repository session")
    if state["GOAL.json"]["goal_id"] != session["goal_id"]:
        raise GuardFailure("permanent goal changed during the session")
    if state["LIVE_OBLIGATION.json"]["obligation_id"] != session["obligation_id"]:
        raise GuardFailure("live obligation changed without a new guarded session")
    allowed = cast(list[str], session["allowed_paths"])
    unexpected = [path for path in public_changes(root) if not path_allowed(path, allowed)]
    if unexpected:
        raise GuardFailure("public paths changed outside CURRENT_WORK:\n" + "\n".join(unexpected))
    baseline = cast(dict[str, str | None], session["protected_hashes"])
    changed_protected: list[str] = []
    for relative, expected in baseline.items():
        if file_hash(root / relative) != expected and not path_allowed(relative, allowed):
            changed_protected.append(relative)
    if changed_protected:
        raise GuardFailure(
            "protected surfaces changed without authorization:\n" + "\n".join(changed_protected)
        )
    return {
        "session_id": session["session_id"],
        "head": session["head"],
        "changed_paths": public_changes(root),
        "work_id": state["CURRENT_WORK.json"]["work_id"],
    }


def status(root: Path) -> dict[str, object]:
    """Return active-session status without starting one."""
    path = runtime_path(root)
    if not path.exists():
        return {"active": False, "public_changes": public_changes(root)}
    session = load_session(root)
    return {
        "active": True,
        "session_id": session["session_id"],
        "branch": session["branch"],
        "head": session["head"],
        "public_changes": public_changes(root),
    }


def close(root: Path) -> dict[str, Any]:
    """Verify and close the active session, preserving an ignored report."""
    report = verify(root)
    session_path = runtime_path(root)
    generated = root / ".research" / "generated"
    generated.mkdir(parents=True, exist_ok=True)
    destination = generated / f"{report['session_id']}.json"
    destination.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8", newline="\n")
    session_path.unlink()
    return report


def parse_arguments(arguments: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("start", "status", "verify", "close"))
    return parser.parse_args(arguments)


def main(arguments: Sequence[str] | None = None) -> int:
    """Run one guard operation."""
    options = parse_arguments(arguments)
    root = repository_root()
    try:
        operations = {"start": start, "status": status, "verify": verify, "close": close}
        print(json.dumps(operations[options.command](root), indent=2, ensure_ascii=True))
    except (GuardFailure, StateFailure, OSError, ValueError, json.JSONDecodeError) as error:
        print(f"session guard failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
