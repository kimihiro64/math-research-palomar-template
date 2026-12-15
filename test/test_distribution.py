from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from collections.abc import Iterator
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
from tools.create_child import (
    ProjectFailure,
    audit_initial_surface,
    build_child,
    load_project,
    tex_escape,
    validate_persistent_target,
)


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
    (public / "research_project_tools.egg-info").mkdir()
    (public / "research_project_tools.egg-info" / "PKG-INFO").write_text(
        "generated\n", encoding="utf-8"
    )
    (public / "scripts").mkdir()
    (public / "scripts" / "check.py").write_text("pass\n", encoding="utf-8")
    exported = public_files(public, [".ruff_cache/**", "*.egg-info/**"])
    assert exported == ["scripts/check.py"]


def test_excluded_directories_are_pruned_before_descent(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    public = tmp_path / "public"
    (public / "scripts").mkdir(parents=True)
    (public / "scripts" / "check.py").write_text("pass\n", encoding="utf-8")

    def fake_walk(_root: object, *, topdown: bool) -> Iterator[tuple[str, list[str], list[str]]]:
        assert topdown
        directories = [".lake", "scripts"]
        yield os.fspath(public), directories, []
        assert directories == ["scripts"]
        yield os.fspath(public / "scripts"), [], ["check.py"]

    monkeypatch.setattr(os, "walk", fake_walk)
    assert public_files(public, [".lake/**"]) == ["scripts/check.py"]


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


def test_persistent_target_must_be_direct_child(tmp_path: Path) -> None:
    repository_root = tmp_path / "Code"
    repository_root.mkdir()
    validate_persistent_target(repository_root / "valid-child", repository_root)
    with pytest.raises(ProjectFailure, match="child target must be directly under"):
        validate_persistent_target(tmp_path / "outputs" / "invalid-child", repository_root)


def test_initial_surface_rejects_generic_arithmetic_fixture(tmp_path: Path) -> None:
    (tmp_path / "Challenge.lean").write_text(
        "theorem Example.main_result (n : Nat) : n + n = 2 * n := by sorry\n",
        encoding="utf-8",
    )
    (tmp_path / "Solution.lean").write_text("import Challenge\n", encoding="utf-8")
    with pytest.raises(ProjectFailure, match="replace the generic arithmetic fixture"):
        audit_initial_surface(tmp_path)


def test_research_only_child(tmp_path: Path) -> None:
    project = concrete_project()
    project["sources"] = project.pop("palomar")["sources"]
    statement = r'For all n, the set "S" satisfies n \in S.'
    project["problem"]["informal_statement"] = statement
    config = tmp_path / "project.json"
    config.write_text(json.dumps(project), encoding="utf-8")
    child = build_child(template_root(), tmp_path / "research", load_project(config))
    private = child / ".research"
    goal = json.loads((private / "GOAL.json").read_text(encoding="utf-8"))
    assert {row["id"] for row in goal["completion_requirements"]} == {"CR-MAIN", "CR-ALIGNMENT"}
    live = json.loads((private / "LIVE_OBLIGATION.json").read_text(encoding="utf-8"))
    assert live["authoritative_statement"] == statement
    assert "palomar" not in json.loads((private / "PROJECT.json").read_text(encoding="utf-8"))
    subprocess.run(
        [sys.executable, ".research/tools/research_state.py", "snapshot"],
        cwd=child,
        check=True,
    )
    metadata = child / "formalization.yaml"
    original = metadata.read_bytes()
    result = subprocess.run(
        [sys.executable, ".research/tools/sync_submission.py", "--activate"],
        cwd=child,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1
    assert "Research-only project" in result.stderr
    assert metadata.read_bytes() == original
    skills = child / ".agents" / "skills"
    for name in ("earlier-together-inside", "arithmetic-tensor-geometry", "left-to-solve"):
        assert (skills / name / "SKILL.md").is_file()
        assert (skills / name / "agents" / "openai.yaml").is_file()
    assert (skills / "arithmetic-tensor-geometry" / "references" / "costs.md").is_file()
    assert (skills / "left-to-solve" / "references" / "desk.md").is_file()


def test_source_list_must_be_unambiguous(tmp_path: Path) -> None:
    project = concrete_project()
    config = tmp_path / "project.json"
    project["sources"] = project["palomar"]["sources"]
    config.write_text(json.dumps(project), encoding="utf-8")
    with pytest.raises(ProjectFailure, match="never both"):
        load_project(config)
    del project["palomar"]
    project["sources"] = []
    config.write_text(json.dumps(project), encoding="utf-8")
    with pytest.raises(ProjectFailure, match="nonempty list"):
        load_project(config)


def test_generated_child_has_fresh_public_index(tmp_path: Path) -> None:
    child = build_child(
        template_root(),
        tmp_path / "example-theorem",
        concrete_project(),
        commit=False,
    )
    git = shutil.which("git")
    assert git is not None
    result = subprocess.run(
        [git, "-C", str(child), "ls-files"],
        check=True,
        capture_output=True,
        text=True,
    )
    tracked = set(result.stdout.splitlines())
    assert "ExampleTheorem.lean" in tracked
    assert "ExampleTheorem/Mathlib.lean" in tracked
    assert "ExampleTheorem/Definitions/ResearchMode.lean" in tracked
    assert "ExampleTheorem/Helpers/ResearchMode.lean" in tracked
    assert "ExampleTheorem/Proof/ResearchMode.lean" in tracked
    assert "ExampleTheorem/Assembly/ResearchMode.lean" in tracked
    assert "MATHLIB_PORTING.md" in tracked
    assert "SIBLING_CAPABILITIES.md" in tracked
    candidate_facade = (child / "ExampleTheorem" / "Mathlib.lean").read_text(encoding="utf-8")
    candidate_manifest = (child / "MATHLIB_PORTING.md").read_text(encoding="utf-8")
    sibling_catalog = (child / "SIBLING_CAPABILITIES.md").read_text(encoding="utf-8")
    assert "ExampleTheorem/Mathlib/" in candidate_facade
    assert "ExampleTheorem/Mathlib/" in candidate_manifest
    assert "PalomarTemplate" not in candidate_facade
    assert "PalomarTemplate" not in candidate_manifest
    assert "https://github.com/kimihiro64/Robin1984" in sibling_catalog
    assert "https://github.com/kimihiro64/bombieri-vinogradov" in sibling_catalog
    release_paths = {
        "LICENSING.md",
        "RELEASE_VERSION",
        "assets/api-documentation-index.html",
        "scripts/check_docbuild_manifest.py",
        "scripts/prepare-api-docs.ps1",
        "scripts/prepare-release-licensing.ps1",
        "test/python/test_docbuild_manifest.py",
        "test/release_licensing_test.ps1",
    }
    assert release_paths <= tracked
    assert (child / "RELEASE_VERSION").read_text(encoding="utf-8").strip() == "0.1.0"
    for relative in release_paths - {"RELEASE_VERSION"}:
        text = (child / relative).read_text(encoding="utf-8")
        assert "__PROJECT_" not in text
        assert "__LEAN_NAMESPACE__" not in text
    release_packager = (child / "scripts/prepare-release-licensing.ps1").read_text(encoding="utf-8")
    assert "Join-Path $destination 'LICENSE'" in release_packager
    assert "Join-Path $destination 'LICENSING.md'" in release_packager
    release_workflow = (child / ".github/workflows/ci.yml").read_text(encoding="utf-8")
    workflow_lines = release_workflow.splitlines()
    lean_action_indices = [
        index
        for index, line in enumerate(workflow_lines)
        if "uses: leanprover/lean-action@" in line
    ]
    assert len(lean_action_indices) == 4
    for index in lean_action_indices:
        action_block = "\n".join(workflow_lines[index : index + 5])
        assert "build: false" in action_block
        assert "lint: false" in action_block
    build_lines = [
        index for index, line in enumerate(workflow_lines) if line.strip() == "run: lake build"
    ]
    lint_lines = [
        index for index, line in enumerate(workflow_lines) if line.strip() == "run: lake lint"
    ]
    assert len(build_lines) == 1
    assert len(lint_lines) == 1
    assert build_lines[0] < lint_lines[0]
    assert "mapfile -t build_entries" in release_workflow
    assert "tar --use-compress-program=unzstd -tf" in release_workflow
    assert "Lean archive contains $count copies of $required" in release_workflow
    conventional_licences = {
        path.name
        for path in child.iterdir()
        if path.is_file() and path.name.startswith(("LICENSE", "LICENCE", "COPYING", "NOTICE"))
    }
    assert conventional_licences == {"LICENSE"}
    assert "AGENTS.md" not in tracked
    assert not any(path.startswith(".agents/") for path in tracked)
    assert not any(path.startswith(".research/") for path in tracked)
    assert (child / "AGENTS.md").is_file()
    assert (child / ".agents" / "skills").is_dir()
    assert (child / ".agents" / "skills" / "lean-eval-submission" / "SKILL.md").is_file()
    assert (child / ".research" / "PROJECT.json").is_file()
    goal = json.loads((child / ".research" / "GOAL.json").read_text(encoding="utf-8"))
    assert "CR-PALOMAR" in {row["id"] for row in goal["completion_requirements"]}
    mode_result = subprocess.run(
        [git, "-C", str(child), "ls-files", "--stage", "--", "*.sh"],
        check=True,
        capture_output=True,
        text=True,
    )
    shell_modes = {
        fields[3]: fields[0]
        for line in mode_result.stdout.splitlines()
        if len(fields := line.split(maxsplit=3)) == 4
    }
    assert shell_modes
    assert set(shell_modes.values()) == {"100755"}
    child_check = subprocess.run(
        [sys.executable, "scripts/check.py", "--profile", "fast"],
        cwd=child,
        check=False,
        capture_output=True,
        text=True,
    )
    assert child_check.returncode == 0, child_check.stdout + child_check.stderr
    assert "submission link: current" in child_check.stdout


def test_sibling_catalog_indexes_reviewed_children_without_local_paths() -> None:
    catalog = (template_root() / "public" / "SIBLING_CAPABILITIES.md").read_text(encoding="utf-8")
    expected_markers = {
        "bfa72aec0c25c8ee29cefe4449d778ff30412bee",
        "0f15a38c619298b5cd786d39a84dd4bb8997324c",
        "7a1748306e026825ed6a5555516cc2f28989b2ac",
        "Robin1984.FiniteSupport.primeLogCoeff_abel",
        "BombieriVinogradov.VaughanIdentity.vaughanIdentity",
        "BombieriVinogradov.LargeSieve.additiveLargeSieve",
        "BombieriVinogradov.PrimeCountingConversion.weighted_to_prime_counting",
    }
    assert all(marker in catalog for marker in expected_markers)
    forbidden_private_paths = ("C:\\Code", "C:\\Users", "/home/")
    assert not any(path in catalog for path in forbidden_private_paths)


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


def test_comparator_uses_pinned_toolchain() -> None:
    script = (template_root() / "public" / "scripts" / "verify-comparator.sh").read_text(
        encoding="utf-8"
    )
    assert "lean4export_commit=076e8e57707e813375e8f9da8bf989799ace9680" in script
    assert '"$lean4export_toolchain" != "leanprover/lean4:v4.34.0"' in script
    assert '"$project_toolchain" != "leanprover/lean4:v4.34.0"' in script
    assert 'ELAN_TOOLCHAIN="$project_toolchain" lake build lean4export' in script


def test_session_guard_status_accepts_unborn_staged_repository(tmp_path: Path) -> None:
    research_tools = tmp_path / ".research" / "tools"
    research_tools.mkdir(parents=True)
    source_tools = template_root() / ".research" / "tools"
    shutil.copy2(source_tools / "research_state.py", research_tools / "research_state.py")
    shutil.copy2(source_tools / "session_guard.py", research_tools / "session_guard.py")
    (tmp_path / ".gitignore").write_text("/.research/\n", encoding="utf-8")
    public_file = tmp_path / "README.md"
    public_file.write_text("staged bootstrap\n", encoding="utf-8")
    subprocess.run(
        ["git", "init", "--initial-branch=main"], cwd=tmp_path, check=True, capture_output=True
    )
    subprocess.run(["git", "add", "."], cwd=tmp_path, check=True, capture_output=True)

    result = subprocess.run(
        [sys.executable, str(research_tools / "session_guard.py"), "status"],
        cwd=tmp_path,
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == {"active": False, "public_changes": []}
