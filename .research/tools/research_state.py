"""Validate and summarize the ignored mathematical research state."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path
from typing import Any, Final, cast

RECORDS: Final[dict[str, str]] = {
    "PROJECT.json": "project",
    "GOAL.json": "permanent_goal",
    "LIVE_OBLIGATION.json": "live_obligation",
    "CURRENT_WORK.json": "current_work",
    "PROOF_GRAPH.json": "proof_graph",
    "TERM_REGISTRY.json": "term_registry",
    "BRANCHES.json": "branches",
    "LITERATURE.json": "literature",
}


class StateFailure(RuntimeError):  # noqa: N818
    """Raised when research state is inconsistent."""


def repository_root() -> Path:
    """Return the child repository root."""
    return Path(__file__).resolve().parents[2]


def state_root(root: Path) -> Path:
    """Return the ignored research-state directory."""
    return root / ".research"


def load_record(path: Path, expected_kind: str) -> dict[str, Any]:
    """Load one typed state record."""
    if not path.is_file():
        raise StateFailure(f"missing state record: {path.name}")
    record = cast(dict[str, Any], json.loads(path.read_text(encoding="utf-8")))
    if record.get("schema_version") != 1:
        raise StateFailure(f"{path.name}: unsupported schema_version")
    if record.get("record_kind") != expected_kind:
        raise StateFailure(f"{path.name}: expected record_kind {expected_kind}")
    return record


def strings(value: object, path: str = "$") -> Iterator[tuple[str, str]]:
    """Yield nested string values with paths."""
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from strings(item, f"{path}[{index}]")
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from strings(item, f"{path}.{key}")


def required_string(record: Mapping[str, Any], key: str, label: str) -> str:
    """Read a required nonempty string."""
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise StateFailure(f"{label}.{key} must be a nonempty string")
    return value


def load_state(root: Path) -> dict[str, dict[str, Any]]:
    """Load every authoritative JSON state record."""
    directory = state_root(root)
    return {filename: load_record(directory / filename, kind) for filename, kind in RECORDS.items()}


def validate_state(root: Path) -> dict[str, dict[str, Any]]:
    """Validate cross-record invariants and return the loaded state."""
    state = load_state(root)
    project = state["PROJECT.json"]
    goal = state["GOAL.json"]
    live = state["LIVE_OBLIGATION.json"]
    work = state["CURRENT_WORK.json"]
    graph = state["PROOF_GRAPH.json"]
    branches = state["BRANCHES.json"]

    placeholders = [path for path, value in strings(project) if value.startswith("TEMPLATE:")]
    if placeholders:
        raise StateFailure("PROJECT.json contains template values:\n" + "\n".join(placeholders))
    goal_id = required_string(goal, "goal_id", "GOAL")
    obligation_id = required_string(live, "obligation_id", "LIVE_OBLIGATION")
    if goal.get("immutable") is not True:
        raise StateFailure("GOAL.json must set immutable to true")
    if live.get("status") != "live":
        raise StateFailure("LIVE_OBLIGATION.json must contain the one live obligation")
    if live.get("goal_id") != goal_id or work.get("goal_id") != goal_id:
        raise StateFailure("goal_id mismatch across GOAL, LIVE_OBLIGATION, and CURRENT_WORK")
    if work.get("obligation_id") != obligation_id:
        raise StateFailure("CURRENT_WORK does not name the live obligation")
    if work.get("status") != "active":
        raise StateFailure("CURRENT_WORK must contain one active action")
    allowed = work.get("allowed_paths")
    if (
        not isinstance(allowed, list)
        or not allowed
        or not all(isinstance(item, str) for item in allowed)
    ):
        raise StateFailure("CURRENT_WORK.allowed_paths must be a nonempty string list")
    if graph.get("goal_id") != goal_id:
        raise StateFailure("PROOF_GRAPH goal_id mismatch")
    nodes = cast(list[dict[str, Any]], graph.get("nodes", []))
    node_ids = [required_string(node, "id", "PROOF_GRAPH.nodes[]") for node in nodes]
    if not node_ids or len(node_ids) != len(set(node_ids)):
        raise StateFailure("PROOF_GRAPH node ids must be nonempty and unique")
    for edge in cast(list[dict[str, Any]], graph.get("edges", [])):
        if edge.get("from") not in node_ids or edge.get("to") not in node_ids:
            raise StateFailure("PROOF_GRAPH edge references an unknown node")
    branch_list = cast(list[dict[str, Any]], branches.get("branches", []))
    active = [branch for branch in branch_list if branch.get("status") == "active"]
    if len(active) != 1:
        raise StateFailure("BRANCHES must contain exactly one active branch")
    return state


def snapshot(root: Path) -> dict[str, object]:
    """Return a compact, deterministic research snapshot."""
    state = validate_state(root)
    project = cast(dict[str, Any], state["PROJECT.json"]["project"])
    goal = state["GOAL.json"]
    live = state["LIVE_OBLIGATION.json"]
    work = state["CURRENT_WORK.json"]
    graph = state["PROOF_GRAPH.json"]
    nodes = cast(list[dict[str, Any]], graph["nodes"])
    counts: dict[str, int] = {}
    for node in nodes:
        status = str(node.get("status", "unknown"))
        counts[status] = counts.get(status, 0) + 1
    return {
        "project": project["name"],
        "goal_id": goal["goal_id"],
        "goal": goal["title"],
        "obligation_id": live["obligation_id"],
        "obligation": live["title"],
        "quantifier_signature": cast(dict[str, Any], live["quantifier_signature"])["full"],
        "work_id": work["work_id"],
        "single_action": work["single_action"],
        "proof_graph_status": counts,
    }


def parse_arguments(arguments: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("validate", "snapshot"), nargs="?", default="validate")
    return parser.parse_args(arguments)


def main(arguments: Sequence[str] | None = None) -> int:
    """Validate or print a compact state snapshot."""
    options = parse_arguments(arguments)
    root = repository_root()
    try:
        if options.command == "snapshot":
            print(json.dumps(snapshot(root), indent=2, ensure_ascii=True))
        else:
            validate_state(root)
            print("research state: valid")
    except (StateFailure, OSError, ValueError, json.JSONDecodeError) as error:
        print(f"research state invalid: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
