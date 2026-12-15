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


def validate_case_splits(nodes: list[dict[str, Any]], edges: list[dict[str, Any]]) -> None:
    """Check declared branches and their consumers, without inferring proof coverage."""
    by_id = {node["id"]: node for node in nodes}
    dependencies = {(e["from"], e["to"]) for e in edges if e.get("kind") == "required-by"}
    for parent, node in by_id.items():
        if "case_split" not in node:
            continue
        label = f"{parent}.case_split"
        split = node["case_split"]
        if not isinstance(split, dict):
            raise StateFailure(f"{label} must be an object")
        required_string(split, "condition", label)
        required_string(split, "recombine", label)
        yes = required_string(split, "when_true", label)
        no = required_string(split, "when_false", label)
        if len({parent, yes, no}) != 3:
            raise StateFailure(f"{label} needs two distinct branches separate from the parent")
        for child in (yes, no):
            if child not in by_id or (child, parent) not in dependencies:
                raise StateFailure(f"{label} needs a required-by edge from {child} to {parent}")
            required_string(by_id[child], "label", child)
            required_string(by_id[child], "method", child)


def case_plans(graph: dict[str, Any], selected: str, *, required: bool) -> list[dict[str, Any]]:
    """Keep the active node's prerequisites and its enclosing splits in view."""
    inputs: dict[str, list[str]] = {}
    outputs: dict[str, list[str]] = {}
    for edge in graph.get("edges", []):
        if edge.get("kind") == "required-by":
            inputs.setdefault(edge["to"], []).append(edge["from"])
            outputs.setdefault(edge["from"], []).append(edge["to"])

    def reachable(links: dict[str, list[str]]) -> set[str]:
        seen = {selected}
        pending = [selected]
        while pending:
            for neighbor in links.get(pending.pop(), []):
                if neighbor not in seen:
                    seen.add(neighbor)
                    pending.append(neighbor)
        return seen

    relevant = reachable(inputs) | reachable(outputs)
    nodes = {node["id"]: node for node in graph["nodes"]}
    plans = [
        {
            "parent": key,
            "condition": split["condition"],
            "when_true": nodes[split["when_true"]],
            "when_false": nodes[split["when_false"]],
            "recombine": split["recombine"],
        }
        for key, node in nodes.items()
        if key in relevant and (split := node.get("case_split")) is not None
    ]
    if required and not plans:
        raise StateFailure(f"proof-by-cases needs a case_split connected to {selected}")
    return plans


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
    edges = cast(list[dict[str, Any]], graph.get("edges", []))
    for edge in edges:
        if edge.get("from") not in node_ids or edge.get("to") not in node_ids:
            raise StateFailure("PROOF_GRAPH edge references an unknown node")
    validate_case_splits(nodes, edges)
    branch_list = cast(list[dict[str, Any]], branches.get("branches", []))
    active = [branch for branch in branch_list if branch.get("status") == "active"]
    if len(active) != 1:
        raise StateFailure("BRANCHES must contain exactly one active branch")
    if work.get("action_class") == "proof-by-cases":
        case_plans(graph, required_string(active[0], "target_node", "active branch"), required=True)
    return state


# These are starting points for the saved action. The project instructions
# cover task changes, including a blocker encountered during an ongoing proof.
ACTION_SKILLS: Final[dict[str, tuple[str, ...]]] = {
    "source-study": ("mathematical-research",),
    "proof-by-cases": ("mathematical-research",),
    "counterexample-search": ("mathematical-research",),
    "prove-source-lemma": ("mathematical-research", "lean-formalization"),
    "discharge-hypothesis": ("mathematical-research", "lean-formalization"),
    "compile-consumer-edge": ("lean-formalization",),
    "select-problem": ("research-triage",),
    "estimate-stalled": ("mathematical-research", "earlier-together-inside"),
    "tensor-comparison": ("mathematical-research", "arithmetic-tensor-geometry"),
    "design-module": ("proof-architecture", "lean-formalization"),
    "finite-replay": ("finite-certificates", "lean-formalization"),
    "checkpoint": ("research-progress",),
    "write-paper": ("research-paper",),
    "left-to-solve": ("left-to-solve",),
    "lean-eval-submission": ("lean-eval-submission",),
    "palomar-submission": ("palomar-submission",),
    "template-feedback": ("template-feedback",),
    "bootstrap": ("research-bootstrap",),
}


def skill_guidance(root: Path, work: dict[str, Any]) -> dict[str, object]:
    """Resolve existing local guides without treating arbitrary state text as a path."""
    action = work.get("action_class")
    names = ACTION_SKILLS.get(action, ()) if isinstance(action, str) else ()
    paths = [f".agents/skills/{name}/SKILL.md" for name in names]
    return {
        "action_class": action,
        "skill_paths": paths,
        "missing_skill_paths": [path for path in paths if not (root / path).is_file()],
    }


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
        **skill_guidance(root, work),
        "proof_graph_status": counts,
    }


def target(root: Path) -> dict[str, object]:
    """Show the active problem, its recorded dependencies and the immediate consumers."""
    state = validate_state(root)
    live = state["LIVE_OBLIGATION.json"]
    branches = cast(list[dict[str, Any]], state["BRANCHES.json"]["branches"])
    branch = next(row for row in branches if row.get("status") == "active")
    selected = required_string(branch, "target_node", "active branch")
    graph = state["PROOF_GRAPH.json"]
    nodes = {row["id"]: row for row in cast(list[dict[str, Any]], graph["nodes"])}
    if selected not in nodes:
        raise StateFailure("active branch target_node is absent from PROOF_GRAPH")
    edges = [
        edge
        for edge in cast(list[dict[str, Any]], graph.get("edges", []))
        if edge.get("kind") == "required-by"
    ]
    inputs: dict[str, list[str]] = {key: [] for key in nodes}
    for edge in edges:
        inputs[edge["to"]].append(edge["from"])

    # Follow only the active branch. Keep planned edges visible and distinguish
    # missing verification records from an actual failed proof.
    seen: set[str] = set()
    visiting: set[str] = set()
    order: list[str] = []

    def visit(key: str) -> None:
        if key in visiting:
            raise StateFailure(f"circular required-by dependency at {key}")
        if key in seen:
            return
        visiting.add(key)
        for predecessor in inputs[key]:
            visit(predecessor)
        visiting.remove(key)
        seen.add(key)
        order.append(key)

    visit(selected)
    to_inspect = [
        key
        for key in order
        if nodes[key].get("status") != "proved" or not nodes[key].get("verification")
    ]
    return {
        "scope": "Recorded dependencies only. Inspect the actual declarations and proof evidence.",
        "branch": branch["branch_id"],
        "active_target": selected,
        "case_splits": case_plans(graph, selected, required=False),
        "live_statement": live["authoritative_statement"],
        "quantifiers": live["quantifier_signature"],
        "missing_fact": live["open_mathematics"],
        "inspect_in_dependency_order": to_inspect,
        "nodes": [nodes[key] for key in order],
        "edges": [edge for edge in edges if edge["to"] in seen or edge["from"] == selected],
        "consumers": [nodes[edge["to"]] for edge in edges if edge["from"] == selected],
        "intended_use": live["compiled_consumer"],
        "next_action": state["CURRENT_WORK.json"]["single_action"],
        **skill_guidance(root, state["CURRENT_WORK.json"]),
    }


def parse_arguments(arguments: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "command", choices=("validate", "snapshot", "target"), nargs="?", default="validate"
    )
    return parser.parse_args(arguments)


def main(arguments: Sequence[str] | None = None) -> int:
    """Validate or print a compact state snapshot."""
    options = parse_arguments(arguments)
    root = repository_root()
    try:
        if options.command in {"snapshot", "target"}:
            report = snapshot(root) if options.command == "snapshot" else target(root)
            print(json.dumps(report, indent=2, ensure_ascii=True))
        else:
            validate_state(root)
            print("research state: valid")
    except (StateFailure, OSError, ValueError, json.JSONDecodeError) as error:
        print(f"research state invalid: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
