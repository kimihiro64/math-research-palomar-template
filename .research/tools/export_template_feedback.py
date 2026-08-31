"""Export sanitized child workflow lessons for human review."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Final, cast

ALLOWED_FIELDS: Final[set[str]] = {
    "schema_version",
    "record_kind",
    "feedback_id",
    "status",
    "trigger",
    "preflight",
    "lesson",
    "validation",
    "sensitivity",
}
FORBIDDEN_TEXT: Final[tuple[re.Pattern[str], ...]] = (
    re.compile(r"[A-Za-z]:[\\/]"),
    re.compile(r"(?m)(?:^|\s)/(?:home|Users|private|tmp|var)/"),
    re.compile(r"https?://", re.IGNORECASE),
    re.compile(r"\b(?:ghp_|github_pat_|sk-|token\s*=|password\s*=)", re.IGNORECASE),
    re.compile(r"-----BEGIN [A-Z ]+ PRIVATE KEY-----"),
)


class FeedbackFailure(RuntimeError):  # noqa: N818
    """Raised when a feedback entry is not safe to export."""


def repository_root() -> Path:
    """Return the child repository root."""
    return Path(__file__).resolve().parents[2]


def load_entries(path: Path) -> list[dict[str, Any]]:
    """Load non-seed JSON Lines feedback entries."""
    entries: list[dict[str, Any]] = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        entry = cast(dict[str, Any], json.loads(line))
        if entry.get("status") == "seed":
            continue
        if entry.get("schema_version") != 1 or entry.get("record_kind") != "template_feedback":
            raise FeedbackFailure(f"line {number}: invalid feedback schema")
        unknown = sorted(set(entry) - ALLOWED_FIELDS)
        if unknown:
            raise FeedbackFailure(f"line {number}: unsupported fields: {', '.join(unknown)}")
        for field in ("feedback_id", "trigger", "preflight", "lesson", "validation"):
            value = entry.get(field)
            if not isinstance(value, str) or not value.strip():
                raise FeedbackFailure(f"line {number}: {field} must be nonempty")
            for pattern in FORBIDDEN_TEXT:
                if pattern.search(value):
                    raise FeedbackFailure(f"line {number}: {field} contains sensitive text")
        if entry.get("sensitivity") != "public-safe":
            raise FeedbackFailure(f"line {number}: sensitivity must be public-safe")
        entries.append(entry)
    if not entries:
        raise FeedbackFailure("no non-seed feedback entries are ready")
    return entries


def render(entries: Sequence[dict[str, Any]]) -> str:
    """Render a reviewable Markdown packet."""
    lines = [
        "# Sanitized template feedback",
        "",
        "This packet contains workflow lessons only. Human review is required before",
        "any change is applied or sent to the private parent template.",
        "",
    ]
    for entry in entries:
        lines.extend(
            (
                f"## {entry['feedback_id']}",
                "",
                f"- Trigger: {entry['trigger']}",
                f"- Preflight evidence: {entry['preflight']}",
                f"- Proposed lesson: {entry['lesson']}",
                f"- Validation: {entry['validation']}",
                "- Sensitivity: public-safe",
                "",
            )
        )
    return "\n".join(lines)


def parse_arguments(arguments: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    return parser.parse_args(arguments)


def main(arguments: Sequence[str] | None = None) -> int:
    """Validate entries and write an ignored local packet."""
    options = parse_arguments(arguments)
    root = repository_root()
    source = root / ".research" / "TEMPLATE_FEEDBACK.jsonl"
    output = options.output or root / ".research" / "generated" / "template-feedback.md"
    try:
        entries = load_entries(source)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(render(entries), encoding="utf-8", newline="\n")
    except (FeedbackFailure, OSError, ValueError, json.JSONDecodeError) as error:
        print(f"feedback export failed: {error}", file=sys.stderr)
        return 1
    print(f"feedback packet written for human review: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
