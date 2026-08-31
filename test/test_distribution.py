from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import pytest

from tools.audit_distribution import (
    audit_parent,
    is_denied,
    matches_allowlist,
    public_files,
    template_root,
)
from tools.create_child import ProjectFailure, build_child, load_project, tex_escape


def concrete_project() -> dict[str, Any]:
    return {
        "schema_version": 1,
        "record_kind": "project",
        "project": {
            "name": "Example Theorem",
            "slug": "example-theorem",
            "namespace": "ExampleTheorem",
            "description": "A formalization scaffold for an example theorem.",
            "repository_url": "https://github.com/example/example-theorem",
            "authors": [
                {
                    "name": "Ada Example",
                    "given_names": "Ada",
                    "family_names": "Example",
                }
            ],
            "responsible_maintainers": ["Ada Example"],
        },
        "problem": {
            "kind": "formalization",
            "title": "Example theorem",
            "informal_statement": "For every natural number n, n plus n equals two times n.",
            "significance": "This fixture tests the repository generator.",
            "research_audience": "Developers of formalized mathematics infrastructure.",
            "source_alignment": "Generator regression fixture.",
            "explicit_exclusions": ["This fixture is not a research contribution."],
        },
        "lean": {
            "theorem_names": ["ExampleTheorem.main_result"],
            "definition_names": [],
            "permitted_axioms": ["propext", "Quot.sound", "Classical.choice"],
        },
        "palomar": {
            "arxiv": ["math.LO"],
            "msc2020": ["03B35"],
            "sources": [
                {
                    "title": "Generator fixture",
                    "authors": ["Ada Example"],
                    "id": "fixture-001",
                    "type": "other",
                    "location": "local test fixture",
                    "relationship": "other",
                    "note": "Tests scaffolding only.",
                    "license": "Apache-2.0",
                    "author_endorsement": "participated",
                }
            ],
            "related_formalizations": [],
            "status_scope": "Only the generator fixture is in scope.",
            "automation": {
                "methods": [
                    {
                        "method": "manual",
                        "models": [],
                        "framework": "n/a",
                        "tool_setup": "Test fixture.",
                        "cost": {
                            "wall_time": "not tracked",
                            "spend_usd": "not tracked",
                            "hardware": "local",
                        },
                        "prompting_notes": "n/a",
                    }
                ],
                "spend_usd": "not tracked",
                "notes": "Test fixture.",
            },
            "fidelity_divergences": "n/a",
            "review_status": "self-assessed",
            "reviewers": [],
            "review_notes": "Generator behavior only.",
            "alignment": [
                {
                    "source": "Fixture",
                    "lean": "ExampleTheorem.main_result",
                    "module": "Solution",
                    "status": "proved",
                    "note": "Toy wiring theorem.",
                }
            ],
            "acknowledgements": "Lean and Mathlib.",
        },
    }


def test_parent_distribution_is_closed() -> None:
    audit_parent(template_root())


def test_component_denylist() -> None:
    assert is_denied(".research/GOAL.json", [".research"])
    assert is_denied("AGENTS.md", ["AGENTS.md"])
    assert not is_denied("AGENTS.md.example", ["AGENTS.md"])
    assert matches_allowlist("scripts/check.py", ["scripts/**"])


def test_generated_artifacts_are_excluded(tmp_path: Path) -> None:
    public = tmp_path / "public"
    (public / ".ruff_cache").mkdir(parents=True)
    (public / ".ruff_cache" / "cache-entry").write_text("cache", encoding="utf-8")
    (public / "scripts").mkdir()
    (public / "scripts" / "check.py").write_text("pass\n", encoding="utf-8")
    exported = public_files(public, [".ruff_cache/**"])
    assert exported == ["scripts/check.py"]


def test_template_project_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "PROJECT.json"
    path.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "record_kind": "project",
                "project": {"name": "TEMPLATE: replace"},
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ProjectFailure, match="replace TEMPLATE values"):
        load_project(path)


def test_tex_escape() -> None:
    assert tex_escape("A & B_1") == r"A \& B\_1"


def test_generated_child_has_fresh_public_index(tmp_path: Path) -> None:
    child = build_child(
        template_root(),
        tmp_path / "example-theorem",
        concrete_project(),
        commit=False,
    )
    result = subprocess.run(
        ["git", "-C", str(child), "ls-files"],
        check=True,
        capture_output=True,
        text=True,
    )
    tracked = set(result.stdout.splitlines())
    assert "ExampleTheorem.lean" in tracked
    assert "ExampleTheorem/Definitions/Basic.lean" in tracked
    assert "ExampleTheorem/Helpers/Arithmetic.lean" in tracked
    assert "ExampleTheorem/Proof/Main.lean" in tracked
    assert "ExampleTheorem/Assembly/Main.lean" in tracked
    assert "AGENTS.md" not in tracked
    assert not any(path.startswith(".agents/") for path in tracked)
    assert not any(path.startswith(".research/") for path in tracked)
    assert (child / "AGENTS.md").is_file()
    assert (child / ".agents" / "skills").is_dir()
    assert (child / ".research" / "PROJECT.json").is_file()


def test_python_modules_stay_below_hard_size_limit() -> None:
    root = template_root()
    source_roots = (root / "tools", root / ".research" / "tools", root / "public" / "scripts")
    oversized = {
        path.relative_to(root).as_posix(): len(path.read_text(encoding="utf-8").splitlines())
        for source_root in source_roots
        for path in source_root.rglob("*.py")
        if len(path.read_text(encoding="utf-8").splitlines()) > 450
    }
    assert oversized == {}
