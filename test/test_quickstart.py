"""End-to-end checks for the public quickstart and local skill navigation."""

from __future__ import annotations

import json
import re
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from tools.audit_distribution import audit_child, template_root
from tools.create_child import build_child, copy_private_seed, load_project
from tools.validate_skills import validate_skill


def local_links(page: Path, root: Path) -> set[Path]:
    """Resolve ordinary relative Markdown links in a guide."""
    links: set[Path] = set()
    source = page.read_text(encoding="utf-8")
    lines = [line.strip() for line in source.splitlines()]
    assert "$" not in lines, page
    assert lines.count("$$") % 2 == 0, page
    for link in re.findall(r"\[[^\]]+\]\(([^)\s]+)\)", source):
        path = link.partition("#")[0]
        if not path or "://" in path:
            continue
        target = (page.parent / path).resolve()
        assert target.is_relative_to(root), (page, link)
        assert target.is_file(), (page, link)
        links.add(target)
    return links


def test_quickstart(tmp_path: Path) -> None:
    root = template_root()
    project = load_project(root / "examples" / "cyclic-matches.json")
    child = build_child(root, tmp_path / "cyclic-matches", project)
    audit_child(root, child)
    git = shutil.which("git")
    assert git is not None
    refs = subprocess.check_output([git, "for-each-ref"], cwd=child, text=True)
    assert refs == ""
    assert subprocess.check_output([git, "remote"], cwd=child, text=True) == ""
    paths = subprocess.check_output([git, "ls-files"], cwd=child, text=True).splitlines()
    assert "CyclicMatches.lean" in paths
    assert "examples/cyclic-matches.json" not in paths
    snapshot = subprocess.check_output(
        [sys.executable, ".research/tools/research_state.py", "snapshot"],
        cwd=child,
        text=True,
    )
    assert json.loads(snapshot)["quantifier_signature"] == project["problem"]["informal_statement"]
    plan = (child / "PLANS.md").read_text(encoding="utf-8")
    assert plan == (child / ".research" / "PLANS.md").read_text(encoding="utf-8")
    assert project["project"]["name"] in plan
    assert all(
        old not in plan
        for old in ("Robin1984", "Bombieri-Vinogradov", "Authorized pending infrastructure")
    )
    check_target_report(child)
    links = local_links(root / "README.md", root)
    guides = {page for page in links if page.name == "SKILL.md"}
    indexed = subprocess.check_output(
        [git, "ls-files", "--", ".agents/skills/*/SKILL.md"], cwd=root, text=True
    )
    assert guides and guides == {root / name for name in indexed.splitlines()}
    assert guides == local_links(root / ".research" / "CHILD_AGENTS.md", root)
    installed_guides = {child / guide.relative_to(root) for guide in guides}
    assert installed_guides == local_links(child / "AGENTS.md", child)
    check_skill_selection(child, installed_guides)
    for guide in guides:
        installed = child / guide.relative_to(root)
        assert installed.is_file()
        assert validate_skill(installed.parent) == []
        for target in local_links(installed, child):
            if target.suffix == ".md":
                local_links(target, child)


def check_skill_selection(child: Path, installed: set[Path]) -> None:
    """Follow action changes inside the generated project, without calling a model."""
    reader = runpy.run_path(str(child / ".research" / "tools" / "research_state.py"))
    snapshot = reader["snapshot"]
    work_path = child / ".research" / "CURRENT_WORK.json"
    original = work_path.read_bytes()
    work = json.loads(original)
    routes = {
        "source-study": ["mathematical-research"],
        "counterexample-search": ["mathematical-research"],
        "estimate-stalled": ["mathematical-research", "earlier-together-inside"],
        "tensor-comparison": ["mathematical-research", "arithmetic-tensor-geometry"],
        "prove-source-lemma": ["mathematical-research", "lean-formalization"],
        "discharge-hypothesis": ["mathematical-research", "lean-formalization"],
        "compile-consumer-edge": ["lean-formalization"],
        "design-module": ["proof-architecture", "lean-formalization"],
        "finite-replay": ["finite-certificates", "lean-formalization"],
        "select-problem": ["research-triage"],
        "checkpoint": ["research-progress"],
        "write-paper": ["research-paper"],
        "bootstrap": ["research-bootstrap"],
        "left-to-solve": ["left-to-solve"],
        "palomar-submission": ["palomar-submission"],
        "lean-eval-submission": ["lean-eval-submission"],
        "template-feedback": ["template-feedback"],
        "unrecognized-action": [],
    }
    selected: set[Path] = set()
    for action, expected in routes.items():
        work["action_class"] = action
        work_path.write_text(json.dumps(work), encoding="utf-8")
        report = snapshot(child)
        assert report["skill_paths"] == [f".agents/skills/{name}/SKILL.md" for name in expected]
        assert report["missing_skill_paths"] == []
        selected.update(child / path for path in report["skill_paths"])
    assert selected == installed
    work_path.write_bytes(original)
    guide = child / ".agents" / "skills" / "mathematical-research" / "SKILL.md"
    backup = guide.with_suffix(".bak")
    guide.rename(backup)
    try:
        assert snapshot(child)["missing_skill_paths"] == [guide.relative_to(child).as_posix()]
    finally:
        backup.rename(guide)


def check_target_report(child: Path) -> None:
    """Exercise a real generated checkout, then simulate a partially proved branch."""
    cmd = [sys.executable, ".research/tools/research_state.py", "target"]
    graph_path = child / ".research" / "PROOF_GRAPH.json"
    original = graph_path.read_bytes()
    report = json.loads(subprocess.check_output(cmd, cwd=child, text=True))
    assert graph_path.read_bytes() == original
    assert report["inspect_in_dependency_order"] == ["NODE-LIVE"]
    assert report["skill_paths"] == [".agents/skills/mathematical-research/SKILL.md"]
    assert [node["id"] for node in report["consumers"]] == ["NODE-MAIN"]
    assert report["edges"][0]["status"] == "planned"

    graph = json.loads(original)
    for key, verification in (("needed", None), ("checked", "test evidence")):
        graph["nodes"].append({"id": key, "status": "proved", "verification": verification})
        graph["edges"].append({"from": key, "to": "NODE-LIVE", "kind": "required-by"})
    graph["nodes"].append({"id": "other-branch", "status": "open"})
    graph_path.write_text(json.dumps(graph), encoding="utf-8")
    report = json.loads(subprocess.check_output(cmd, cwd=child, text=True))
    assert report["inspect_in_dependency_order"] == ["needed", "NODE-LIVE"]
    assert {node["id"] for node in report["nodes"]} == {"needed", "checked", "NODE-LIVE"}

    graph["edges"].append({"from": "NODE-LIVE", "to": "needed", "kind": "required-by"})
    graph_path.write_text(json.dumps(graph), encoding="utf-8")
    failure = subprocess.run(cmd, cwd=child, capture_output=True, text=True, check=False)
    assert failure.returncode == 1
    assert "circular required-by dependency" in failure.stderr
    graph_path.write_bytes(original)


def test_case_coverage_in_generated_project(tmp_path: Path) -> None:
    """A full proof needs a route for each side, even after resuming inside one."""
    root = template_root()
    project = load_project(root / "examples" / "cyclic-matches.json")
    child = build_child(root, tmp_path / "case-review", project)
    private = child / ".research"
    reader = runpy.run_path(str(private / "tools" / "research_state.py"))
    target = reader["target"]
    failure = reader["StateFailure"]
    assert target(child)["case_splits"] == []
    work_path = private / "CURRENT_WORK.json"
    work = json.loads(work_path.read_bytes())
    work["action_class"] = "proof-by-cases"
    work_path.write_text(json.dumps(work), encoding="utf-8")
    with pytest.raises(failure, match="case_split connected to NODE-LIVE"):
        target(child)
    path = private / "PROOF_GRAPH.json"
    graph = json.loads(path.read_bytes())
    parent = next(node for node in graph["nodes"] if node["id"] == "NODE-LIVE")
    split = {
        "condition": "n >= 1",
        "when_true": "POSITIVE",
        "when_false": "NONPOSITIVE",
        "recombine": "Split at 1 and expand the product.",
    }
    parent.update(label="For every integer n, n squared is at least n", case_split=split)
    for name, label, method in (
        ("POSITIVE", "n >= 1", "Multiply the nonnegative factors n and n-1."),
        ("NONPOSITIVE", "n < 1", "Use integrality and multiply two nonpositive factors."),
    ):
        graph["nodes"].append({"id": name, "status": "open", "label": label, "method": method})
        graph["edges"].append({"from": name, "to": "NODE-LIVE", "kind": "required-by"})

    def save() -> None:
        path.write_text(json.dumps(graph), encoding="utf-8")

    save()
    assert target(child)["inspect_in_dependency_order"] == ["POSITIVE", "NONPOSITIVE", "NODE-LIVE"]
    branches = private / "BRANCHES.json"
    state = json.loads(branches.read_bytes())
    state["branches"][0]["target_node"] = "POSITIVE"
    branches.write_text(json.dumps(state), encoding="utf-8")
    report = target(child)
    assert report["skill_paths"] == [".agents/skills/mathematical-research/SKILL.md"]
    assert report["inspect_in_dependency_order"] == ["POSITIVE"]
    (plan,) = report["case_splits"]
    assert plan["parent"] == "NODE-LIVE"
    assert plan["when_false"] == graph["nodes"][-1]
    assert plan["recombine"] == split["recombine"]

    graph["nodes"].append({"id": "UNRELATED", "status": "open"})
    save()
    state["branches"][0]["target_node"] = "UNRELATED"
    branches.write_text(json.dumps(state), encoding="utf-8")
    with pytest.raises(failure, match="case_split connected to UNRELATED"):
        target(child)
    state["branches"][0]["target_node"] = "POSITIVE"
    branches.write_text(json.dumps(state), encoding="utf-8")
    graph["nodes"].pop()
    for field in ("when_true", "when_false", "condition", "recombine"):
        old = split.pop(field)
        save()
        with pytest.raises(failure, match=field):
            target(child)
        split[field] = old
    split["when_false"] = "POSITIVE"
    save()
    with pytest.raises(failure, match="distinct branches"):
        target(child)
    split["when_false"] = "NONPOSITIVE"
    remaining = graph["nodes"][-1]
    method = remaining["method"]
    remaining["method"] = "  "
    save()
    with pytest.raises(failure, match="NONPOSITIVE.method"):
        target(child)
    remaining["method"] = method
    graph["edges"].pop()
    save()
    with pytest.raises(failure, match="required-by edge from NONPOSITIVE"):
        target(child)


def test_only_tracked_starter_files_follow_a_checkout(tmp_path: Path) -> None:
    git = shutil.which("git")
    assert git is not None
    root = tmp_path / "template"
    root.mkdir()
    subprocess.run([git, "init", "--initial-branch=main"], cwd=root, check=True)
    seeds = [".research/PLANS.md", ".agents/skills/example/SKILL.md"]
    local = [".research/draft.md", ".agents/skills/extra/SKILL.md"]
    caches = [".research/runtime/session.json", ".research/tools/__pycache__/old.pyc"]
    for name in seeds + local + caches:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("fixture", encoding="utf-8")
    subprocess.run([git, "add", "--force", "--", *seeds, *caches], cwd=root, check=True)
    config = {
        "private_seed_paths": [
            {"source": ".research/PLANS.md", "destination": "PLANS.md"},
            {"source": ".research", "destination": ".research"},
            {"source": ".agents", "destination": ".agents"},
        ]
    }
    child = tmp_path / "child"
    copy_private_seed(root, child, config)
    assert all((child / name).is_file() for name in [*seeds, "PLANS.md"])
    assert all(not (child / name).exists() for name in local + caches)


def test_implicit_skill_selection_cannot_be_disabled_silently(tmp_path: Path) -> None:
    source = template_root() / ".agents" / "skills" / "research-progress"
    skill = tmp_path / source.name
    shutil.copytree(source, skill)
    assert validate_skill(skill) == []
    config = skill / "agents" / "openai.yaml"
    contents = config.read_text(encoding="utf-8")
    config.write_text(
        contents.replace("allow_implicit_invocation: true", "allow_implicit_invocation: false"),
        encoding="utf-8",
    )
    failures = validate_skill(skill)
    assert len(failures) == 1
    assert "implicit invocation" in failures[0]
