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

__all__ = ["ProjectFailure", "build_child", "load_project", "main", "tex_escape"]

TEXT_SUFFIXES: Final[set[str]] = {
    ".cff",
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


def copy_private_seed(root: Path, child: Path, config: Mapping[str, Any]) -> None:
    """Copy private seed paths into ignored child locations."""
    for entry in cast(list[dict[str, str]], config["private_seed_paths"]):
        source = root / entry["source"]
        destination = child / entry["destination"]
        if source.is_dir():
            shutil.copytree(
                source,
                destination,
                dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("runtime", "generated", "PROJECT.json"),
            )
        else:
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
        text = text.replace("PalomarTemplate", namespace)
        selected = latex if path.suffix.lower() == ".tex" else normal
        for token, value in selected.items():
            text = text.replace(token, value)
        path.write_text(text, encoding="utf-8", newline="\n")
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
    commit: bool = True,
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
        for relative in public_files(public_source, excludes):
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
        audit_child(root, temporary)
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
    parser.add_argument("--no-commit", action="store_true")
    parser.add_argument("--allow-template", action="store_true", help=argparse.SUPPRESS)
    return parser.parse_args(arguments)


def main(arguments: Sequence[str] | None = None) -> int:
    """Create, audit, optionally commit, and optionally publish a child."""
    options = parse_arguments(arguments)
    root = template_root()
    config_path = options.config or root / ".research" / "PROJECT.json"
    try:
        project_data = load_project(config_path.resolve(), allow_template=options.allow_template)
        project = require_mapping(project_data["project"], "project")
        if options.publish is not None:
            expected = repository_slug(require_string(project, "repository_url", "project"))
            if options.publish != expected:
                raise ProjectFailure(f"--publish must match project.repository_url: {expected}")
        child = build_child(
            root,
            options.target.resolve(),
            project_data,
            commit=not options.no_commit,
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
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
