"""Validate project descriptions and render scaffold replacement values."""

from __future__ import annotations

import json
import re
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any, Final, cast
from urllib.parse import urlparse

NAMESPACE: Final[re.Pattern[str]] = re.compile(r"[A-Z][A-Za-z0-9_']*")
SLUG: Final[re.Pattern[str]] = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


class ProjectFailure(RuntimeError):  # noqa: N818
    """Raised when project input or child generation is invalid."""


def iter_strings(value: object, path: str = "$") -> Iterator[tuple[str, str]]:
    """Yield JSON string values with a readable field path."""
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from iter_strings(item, f"{path}[{index}]")
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from iter_strings(item, f"{path}.{key}")


def require_mapping(value: object, label: str) -> dict[str, Any]:
    """Return a JSON mapping or fail."""
    if not isinstance(value, dict):
        raise ProjectFailure(f"{label} must be an object")
    return cast(dict[str, Any], value)


def require_string(mapping: Mapping[str, Any], key: str, label: str) -> str:
    """Return a required nonempty single-line string."""
    value = mapping.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ProjectFailure(f"{label}.{key} must be a nonempty string")
    if "\n" in value or "\r" in value:
        raise ProjectFailure(f"{label}.{key} must be one line")
    return value.strip()


def load_project(path: Path, *, allow_template: bool = False) -> dict[str, Any]:
    """Load and validate a standardized project description."""
    if not path.is_file():
        raise ProjectFailure(
            f"missing {path}; copy .research/PROJECT.example.json to .research/PROJECT.json"
        )
    data = cast(dict[str, Any], json.loads(path.read_text(encoding="utf-8")))
    if data.get("schema_version") != 1 or data.get("record_kind") != "project":
        raise ProjectFailure("unsupported PROJECT.json schema or record_kind")
    placeholders = [field for field, value in iter_strings(data) if value.startswith("TEMPLATE:")]
    if placeholders and not allow_template:
        raise ProjectFailure("replace TEMPLATE values:\n" + "\n".join(placeholders))
    project = require_mapping(data.get("project"), "project")
    problem = require_mapping(data.get("problem"), "problem")
    lean = require_mapping(data.get("lean"), "lean")
    palomar = require_mapping(data.get("palomar"), "palomar")
    namespace = require_string(project, "namespace", "project")
    slug = require_string(project, "slug", "project")
    if not NAMESPACE.fullmatch(namespace):
        raise ProjectFailure("project.namespace must be one Lean namespace component")
    if not SLUG.fullmatch(slug):
        raise ProjectFailure("project.slug must be lowercase hyphenated text")
    for key in ("name", "description", "repository_url"):
        require_string(project, key, "project")
    for key in ("title", "informal_statement", "significance", "research_audience"):
        require_string(problem, key, "problem")
    theorem_names = lean.get("theorem_names")
    if (
        not isinstance(theorem_names, list)
        or not theorem_names
        or not all(isinstance(item, str) and item.strip() for item in theorem_names)
    ):
        raise ProjectFailure("lean.theorem_names must be a nonempty string list")
    sources = palomar.get("sources")
    if not isinstance(sources, list) or not sources:
        raise ProjectFailure("palomar.sources must be nonempty")
    return data


def repository_slug(repository_url: str) -> str:
    """Extract owner/repository from a GitHub URL."""
    parsed = urlparse(repository_url)
    if parsed.netloc.lower() != "github.com":
        raise ProjectFailure("project.repository_url must be an https://github.com URL")
    parts = [part for part in parsed.path.strip("/").split("/") if part]
    if len(parts) != 2:
        raise ProjectFailure("project.repository_url must identify owner/repository")
    repository = parts[1][:-4] if parts[1].endswith(".git") else parts[1]
    return f"{parts[0]}/{repository}"


def tex_escape(value: str) -> str:
    """Escape plain project metadata for LaTeX text contexts."""
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(character, character) for character in value)


def first_source(project_data: Mapping[str, Any]) -> dict[str, Any]:
    """Return the first Palomar source mapping."""
    palomar = require_mapping(project_data["palomar"], "palomar")
    sources = cast(list[object], palomar["sources"])
    return require_mapping(sources[0], "palomar.sources[0]")


def replacements(project_data: Mapping[str, Any], *, latex: bool = False) -> dict[str, str]:
    """Build deterministic scaffold token replacements."""
    project = require_mapping(project_data["project"], "project")
    problem = require_mapping(project_data["problem"], "problem")
    lean = require_mapping(project_data["lean"], "lean")
    authors = cast(list[object], project["authors"])
    first_author = require_mapping(authors[0], "project.authors[0]")
    source = first_source(project_data)
    theorem_names = cast(list[str], lean["theorem_names"])
    exclusions = cast(list[str], problem["explicit_exclusions"])
    author_names = ", ".join(
        require_string(require_mapping(author, "project.authors[]"), "name", "author")
        for author in authors
    )
    source_authors = ", ".join(cast(list[str], source.get("authors", [])))
    source_citation = ". ".join(
        value
        for value in (
            source_authors,
            require_string(source, "title", "source"),
            str(source.get("location", "")),
        )
        if value
    )
    values = {
        "__PROJECT_NAME__": require_string(project, "name", "project"),
        "__PROJECT_SLUG__": require_string(project, "slug", "project"),
        "__PROJECT_DESCRIPTION__": require_string(project, "description", "project"),
        "__LEAN_NAMESPACE__": require_string(project, "namespace", "project"),
        "__REPOSITORY_URL__": require_string(project, "repository_url", "project"),
        "__REPOSITORY_SLUG__": repository_slug(
            require_string(project, "repository_url", "project")
        ),
        "__AUTHOR_NAMES__": author_names,
        "__AUTHOR_GIVEN_NAMES__": require_string(first_author, "given_names", "author"),
        "__AUTHOR_FAMILY_NAMES__": require_string(first_author, "family_names", "author"),
        "__PROBLEM_TITLE__": require_string(problem, "title", "problem"),
        "__INFORMAL_STATEMENT__": require_string(problem, "informal_statement", "problem"),
        "__EXPLICIT_EXCLUSION__": exclusions[0] if exclusions else "No unstated stronger claim.",
        "__HEADLINE_THEOREM__": theorem_names[0],
        "__SOURCE_CITATION__": source_citation,
        "__SOURCE_ID__": str(source.get("id", "not-recorded")),
        "__SOURCE_RELATIONSHIP__": require_string(source, "relationship", "source"),
    }
    if latex:
        return {token: tex_escape(value) for token, value in values.items()}
    return values
