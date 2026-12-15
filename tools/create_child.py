"""Create a clean public child and inject an ignored private research layer."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, Final, cast

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools.audit_distribution import (
    DistributionFailure,
    audit_child,
    audit_parent,
    git_paths,
    load_config,
    public_files,
    template_root,
)
from tools.project_config import (
    ProjectFailure,
    load_project,
    replacements,
    repository_slug,
    require_mapping,
    require_string,
    tex_escape,
)

__all__ = [
    "ProjectFailure",
    "audit_initial_surface",
    "build_child",
    "load_project",
    "main",
    "tex_escape",
]

TEXT_SUFFIXES: Final[set[str]] = {
    ".cff",
    ".html",
    ".json",
    ".lean",
    ".lock",
    ".md",
    ".ps1",
    ".py",
    ".rb",
    ".sh",
    ".tex",
    ".toml",
    ".txt",
    ".yaml",
    ".yml",
}
TEXT_NAMES: Final[set[str]] = {"Gemfile", "lean-toolchain", ".gitignore", ".gitattributes"}
FORBIDDEN_BOOTSTRAP_MARKERS: Final[tuple[str, ...]] = (
    "n + n = 2 * n",
    "def twice",
    "add_self_eq_two_mul",
    "main_result_proof",
    "assembled_main_result",
    "toy doubling",
)


def persistent_repository_root() -> Path | None:
    """Return the required persistent repository root for this host."""
    if os.name == "nt":
        return Path("C:/Code").resolve()
    configured = os.environ.get("MATH_RESEARCH_ROOT")
    return Path(configured).resolve() if configured else None


def validate_persistent_target(target: Path, repository_root: Path | None) -> None:
    """Require persistent children to be direct descendants of the approved root."""
    if repository_root is None:
        return
    resolved_target = target.resolve()
    resolved_root = repository_root.resolve()
    if resolved_target.parent != resolved_root:
        raise ProjectFailure(
            f"child target must be directly under {resolved_root}: {resolved_target}"
        )


def audit_initial_surface(child: Path) -> None:
    """Reject the template's generic arithmetic fixture before initial history."""
    checked = [child / "Challenge.lean", child / "Solution.lean"]
    checked.extend(sorted(path for path in child.glob("*/**/*.lean") if path.is_file()))
    failures = [
        f"{path.relative_to(child).as_posix()}: {marker}"
        for path in checked
        for marker in FORBIDDEN_BOOTSTRAP_MARKERS
        if marker in path.read_text(encoding="utf-8")
    ]
    if failures:
        raise ProjectFailure(
            "replace the generic arithmetic fixture before the first commit:\n"
            + "\n".join(failures)
        )


def copy_private_seed(root: Path, child: Path, config: Mapping[str, Any]) -> None:
    """Copy starter files, keeping local notes and runtime artifacts out of new projects."""
    entries = cast(list[dict[str, str]], config["private_seed_paths"])
    excluded = {"runtime", "generated", "literature", "__pycache__", "PROJECT.json"}
    if not (root / ".git").exists():
        # Source archives have no index. They must be clean extractions.
        for entry in entries:
            source = root / entry["source"]
            destination = child / entry["destination"]
            if source.is_dir():
                shutil.copytree(source, destination, ignore=shutil.ignore_patterns(*excluded))
            else:
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, destination)
        return

    sources = [entry["source"] for entry in entries]
    tracked = git_paths(root, ("ls-files", "-z", "--", *sources))
    for entry in entries:
        base = Path(entry["source"])
        for name in tracked:
            path = Path(name)
            if not path.is_relative_to(base) or excluded.intersection(path.parts):
                continue
            source = root / path
            if not source.is_file() or source.is_symlink() or source.resolve() != source:
                raise ProjectFailure(f"invalid starter file: {name}")
            destination = child / entry["destination"] / path.relative_to(base)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)


def replace_tokens(child: Path, project_data: Mapping[str, Any]) -> None:
    """Replace scaffold tokens in public and private text files."""
    namespace = require_string(
        require_mapping(project_data["project"], "project"), "namespace", "project"
    )
    old_directory = child / "PalomarTemplate"
    old_root = child / "PalomarTemplate.lean"
    if namespace != "PalomarTemplate":
        old_directory.rename(child / namespace)
        old_root.rename(child / f"{namespace}.lean")
    normal = replacements(project_data)
    latex = replacements(project_data, latex=True)
    for path in sorted(item for item in child.rglob("*") if item.is_file()):
        if ".git" in path.relative_to(child).parts:
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in TEXT_NAMES:
            continue
        text = path.read_text(encoding="utf-8")
        if path == child / "AGENTS.md":
            # CHILD_AGENTS.md moves one directory up in a generated project.
            text = text.replace("](../.agents/skills/", "](.agents/skills/")
        text = text.replace("PalomarTemplate", namespace)
        selected = latex if path.suffix.lower() == ".tex" else normal
        for token, value in selected.items():
            if path.suffix.lower() in {".json", ".jsonl"}:
                value = json.dumps(value, ensure_ascii=False)[1:-1]
            text = text.replace(token, value)
        path.write_text(text, encoding="utf-8", newline="\n")
    if "palomar" not in project_data:
        goal_path = child / ".research" / "GOAL.json"
        goal = json.loads(goal_path.read_text(encoding="utf-8"))
        goal["completion_requirements"] = [
            row for row in goal["completion_requirements"] if row["id"] != "CR-PALOMAR"
        ]
        goal["completion_test"] = (
            "The exact headline is kernel-checked, audited for axioms, "
            "aligned with its sources, documented and independently replayed."
        )
        goal_path.write_text(json.dumps(goal, indent=2) + "\n", encoding="utf-8", newline="\n")
    project_path = child / ".research" / "PROJECT.json"
    project_path.write_text(
        json.dumps(project_data, indent=2, ensure_ascii=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def run(command: Sequence[str], *, cwd: Path, environment: Mapping[str, str] | None = None) -> None:
    """Run a command and raise a concise project failure."""
    result = subprocess.run(list(command), cwd=cwd, check=False, env=environment)
    if result.returncode != 0:
        raise ProjectFailure(f"command failed ({result.returncode}): {' '.join(command)}")


def git_environment(git: str) -> dict[str, str]:
    """Return an environment that exposes the mechanically resolved Git."""
    environment = dict(os.environ)
    environment["PATH"] = str(Path(git).resolve().parent) + os.pathsep + environment.get("PATH", "")
    return environment


def build_child(
    root: Path,
    target: Path,
    project_data: Mapping[str, Any],
    *,
    commit: bool = False,
) -> Path:
    """Build and audit one child repository."""
    audit_parent(root)
    distribution = load_config(root)
    if target.exists():
        raise ProjectFailure(f"target already exists: {target}")
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary_parent = Path(tempfile.mkdtemp(prefix="math-child-", dir=target.parent))
    temporary = temporary_parent / target.name
    try:
        public_source = root / str(distribution["public_source"])
        excludes = cast(list[str], distribution["public_export_exclude"])
        exported_paths = public_files(public_source, excludes)
        for relative in exported_paths:
            source = public_source / relative
            destination = temporary / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
        copy_private_seed(root, temporary, distribution)
        replace_tokens(temporary, project_data)
        git = shutil.which("git")
        if git is None:
            raise ProjectFailure("Git was not found on PATH")
        environment = git_environment(git)
        run((git, "init", "--initial-branch=main"), cwd=temporary, environment=environment)
        run((git, "add", "."), cwd=temporary, environment=environment)
        for relative in exported_paths:
            if relative.endswith(".sh"):
                run(
                    (git, "update-index", "--chmod=+x", "--", relative),
                    cwd=temporary,
                    environment=environment,
                )
        audit_child(root, temporary)
        audit_initial_surface(temporary)
        run(
            (sys.executable, "scripts/check.py", "--profile", "fast"),
            cwd=temporary,
            environment=environment,
        )
        if commit:
            name = require_string(
                require_mapping(project_data["project"], "project"), "name", "project"
            )
            run(
                (git, "-c", "commit.gpgSign=false", "commit", "-m", f"chore: initialize {name}"),
                cwd=temporary,
                environment=environment,
            )
        temporary.rename(target)
    except Exception:
        shutil.rmtree(temporary_parent, ignore_errors=True)
        raise
    temporary_parent.rmdir()
    return target


def publish_child(child: Path, repository: str) -> None:
    """Create and push an explicitly requested public GitHub repository."""
    if not re.fullmatch(r"[^/\s]+/[^/\s]+", repository):
        raise ProjectFailure("--publish must be owner/repository")
    gh = shutil.which("gh")
    if gh is None:
        raise ProjectFailure("GitHub CLI was not found on PATH")
    run(
        (
            gh,
            "repo",
            "create",
            repository,
            "--public",
            "--source",
            str(child),
            "--remote",
            "origin",
            "--push",
        ),
        cwd=child,
    )


def parse_arguments(arguments: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path)
    parser.add_argument("--target", type=Path, required=True)
    parser.add_argument("--publish", metavar="OWNER/REPOSITORY")
    parser.add_argument(
        "--commit",
        action="store_true",
        help="create the first commit after relevance, boundary, and fast checks pass",
    )
    parser.add_argument("--allow-template", action="store_true", help=argparse.SUPPRESS)
    return parser.parse_args(arguments)


def main(arguments: Sequence[str] | None = None) -> int:
    """Create, audit, optionally commit, and optionally publish a child."""
    options = parse_arguments(arguments)
    root = template_root()
    config_path = options.config or root / ".research" / "PROJECT.json"
    try:
        target = options.target.resolve()
        validate_persistent_target(target, persistent_repository_root())
        project_data = load_project(config_path.resolve(), allow_template=options.allow_template)
        project = require_mapping(project_data["project"], "project")
        if options.publish is not None and not options.commit:
            raise ProjectFailure("--publish requires --commit")
        if options.publish is not None:
            expected = repository_slug(require_string(project, "repository_url", "project"))
            if options.publish != expected:
                raise ProjectFailure(f"--publish must match project.repository_url: {expected}")
        child = build_child(
            root,
            target,
            project_data,
            commit=options.commit,
        )
        if options.publish is not None:
            publish_child(child, options.publish)
    except (
        DistributionFailure,
        ProjectFailure,
        OSError,
        ValueError,
        json.JSONDecodeError,
    ) as error:
        print(f"child creation failed: {error}", file=sys.stderr)
        return 1
    print(f"child created: {child}")
    print("private research files are present locally and absent from the Git index")
    if not options.commit:
        print("no commit created; replace or confirm the project-specific research surface first")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
