"""Validate repository-local skill metadata without a global Codex install."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any, cast

import yaml

NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def validate_skill(path: Path) -> list[str]:
    """Return validation findings for one skill directory."""
    failures: list[str] = []
    source_path = path / "SKILL.md"
    if not source_path.is_file():
        return [f"{path.name}: missing SKILL.md"]
    source = source_path.read_text(encoding="utf-8")
    match = re.match(r"\A---\n(.*?)\n---\n", source, re.DOTALL)
    if match is None:
        return [f"{path.name}: invalid YAML frontmatter"]
    metadata = cast(dict[str, Any], yaml.safe_load(match.group(1)))
    name = metadata.get("name")
    description = metadata.get("description")
    if name != path.name or not isinstance(name, str) or NAME.fullmatch(name) is None:
        failures.append(f"{path.name}: frontmatter name mismatch")
    if not isinstance(description, str) or not description.strip() or "TODO" in description:
        failures.append(f"{path.name}: description is missing or unfinished")
    if "TODO" in source or "[TODO" in source:
        failures.append(f"{path.name}: unfinished scaffold text")
    interface_path = path / "agents" / "openai.yaml"
    if not interface_path.is_file():
        failures.append(f"{path.name}: missing agents/openai.yaml")
    else:
        interface_data = cast(
            dict[str, Any], yaml.safe_load(interface_path.read_text(encoding="utf-8"))
        )
        interface = cast(dict[str, Any], interface_data.get("interface", {}))
        policy = interface_data.get("policy")
        if not isinstance(policy, dict) or policy.get("allow_implicit_invocation") is not True:
            failures.append(f"{path.name}: explicitly enable implicit invocation in the template")
        prompt = interface.get("default_prompt")
        short = interface.get("short_description")
        if not isinstance(prompt, str) or f"${path.name}" not in prompt:
            failures.append(f"{path.name}: default_prompt must mention ${path.name}")
        if not isinstance(short, str) or not 25 <= len(short) <= 64:
            failures.append(f"{path.name}: short_description must be 25-64 characters")
    return failures


def main() -> int:
    """Validate all research skills."""
    root = Path(__file__).resolve().parent.parent
    skills = root / ".agents" / "skills"
    failures = [
        finding
        for path in sorted(skills.iterdir())
        if path.is_dir()
        for finding in validate_skill(path)
    ]
    if failures:
        print("skill validation failed:\n" + "\n".join(failures), file=sys.stderr)
        return 1
    print(f"skill validation: clean ({sum(path.is_dir() for path in skills.iterdir())} skills)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
