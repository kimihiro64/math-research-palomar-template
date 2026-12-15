"""Generate Palomar metadata from private project state after theorem completion."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, cast

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from research_state import StateFailure, validate_state  # noqa: E402
from scripts.lean_source import FORBIDDEN_LEAN, strip_lean_comments  # noqa: E402


class SubmissionFailure(RuntimeError):  # noqa: N818
    """Raised when the project cannot safely activate a submission surface."""


def mapping(value: object, label: str) -> dict[str, Any]:
    """Return a mapping or fail."""
    if not isinstance(value, dict):
        raise SubmissionFailure(f"{label} must be an object")
    return cast(dict[str, Any], value)


def string(value: object, label: str) -> str:
    """Return a nonempty string or fail."""
    if not isinstance(value, str) or not value.strip():
        raise SubmissionFailure(f"{label} must be a nonempty string")
    return value.strip()


def string_list(value: object, label: str, *, allow_empty: bool = False) -> list[str]:
    """Return a validated string list."""
    if not isinstance(value, list) or (not allow_empty and not value):
        raise SubmissionFailure(f"{label} must be {'a' if allow_empty else 'a nonempty'} list")
    if not all(isinstance(item, str) and item.strip() for item in value):
        raise SubmissionFailure(f"{label} must contain nonempty strings")
    return cast(list[str], value)


def declaration_present(source: str, declaration: str) -> bool:
    """Check for an explicit fully qualified theorem or definition declaration."""
    pattern = re.compile(rf"(?m)^\s*(?:theorem|lemma|def)\s+{re.escape(declaration)}(?:\s|\()")
    return pattern.search(strip_lean_comments(source)) is not None


def check_statement_surface(
    root: Path, theorem_names: Sequence[str], definition_names: Sequence[str]
) -> None:
    """Require matching explicit names and a placeholder-free Solution."""
    challenge = (root / "Challenge.lean").read_text(encoding="utf-8")
    solution = (root / "Solution.lean").read_text(encoding="utf-8")
    missing: list[str] = []
    for declaration in [*theorem_names, *definition_names]:
        if not declaration_present(challenge, declaration):
            missing.append(f"Challenge.lean: {declaration}")
        if not declaration_present(solution, declaration):
            missing.append(f"Solution.lean: {declaration}")
    if missing:
        raise SubmissionFailure("advertised declarations are missing:\n" + "\n".join(missing))
    if match := FORBIDDEN_LEAN.search(strip_lean_comments(solution)):
        raise SubmissionFailure(
            f"Solution.lean contains forbidden source: {match.group(0).strip()}"
        )


def count_proof_sorries(root: Path) -> int:
    """Count proof-source sorries outside the deliberate Challenge surface."""
    count = 0
    for path in root.rglob("*.lean"):
        relative = path.relative_to(root)
        if ".lake" in relative.parts or relative.as_posix() == "Challenge.lean":
            continue
        code = strip_lean_comments(path.read_text(encoding="utf-8"))
        count += len(re.findall(r"\bsorry\b", code))
    return count


def formalization(project_data: Mapping[str, Any], root: Path) -> dict[str, Any]:
    """Build formalization.yaml data from the standardized private record."""
    project = mapping(project_data["project"], "project")
    palomar = mapping(project_data["palomar"], "palomar")
    lean = mapping(project_data["lean"], "lean")
    authors = cast(list[dict[str, Any]], project["authors"])
    theorem_names = string_list(lean.get("theorem_names"), "lean.theorem_names")
    string_list(lean.get("definition_names", []), "lean.definition_names", allow_empty=True)
    permitted_axioms = string_list(
        lean.get("permitted_axioms"), "lean.permitted_axioms", allow_empty=True
    )
    sorry_count = count_proof_sorries(root)
    if sorry_count != 0:
        raise SubmissionFailure(f"proof development contains {sorry_count} sorry occurrence(s)")
    alignment = cast(list[dict[str, Any]], palomar["alignment"])
    metadata: dict[str, Any] = {
        "version": "v0.4",
        "project": {
            "name": string(project.get("name"), "project.name"),
            "description": string(project.get("description"), "project.description"),
            "authors": [string(author.get("name"), "project.authors[].name") for author in authors],
            "license": "Apache-2.0",
            "responsible_maintainers": string_list(
                project.get("responsible_maintainers"), "project.responsible_maintainers"
            ),
        },
        "classification": {
            "arxiv": string_list(palomar.get("arxiv"), "palomar.arxiv"),
            "msc2020": string_list(palomar.get("msc2020"), "palomar.msc2020"),
        },
        "sources": palomar["sources"],
        "related_formalizations": palomar.get("related_formalizations", []),
        "status": {
            "scope": string(palomar.get("status_scope"), "palomar.status_scope"),
            "sorry_count": 0,
            "sorry_in_definitions": 0,
            "axioms": permitted_axioms,
            "main_results": [
                {
                    "declaration": declaration,
                    "file": "Solution.lean",
                    "sorry_count": 0,
                    "axioms": permitted_axioms,
                    "comparator_config": "comparator.json",
                }
                for declaration in theorem_names
            ],
        },
        "automation": palomar["automation"],
        "fidelity": {
            "divergences": string(
                palomar.get("fidelity_divergences"), "palomar.fidelity_divergences"
            )
        },
        "review": {
            "status": string(palomar.get("review_status"), "palomar.review_status"),
            "reviewers": string_list(
                palomar.get("reviewers", []), "palomar.reviewers", allow_empty=True
            ),
            "notes": string(palomar.get("review_notes"), "palomar.review_notes"),
        },
        "alignment": {
            "namespace": string(project.get("namespace"), "project.namespace"),
            "statements": alignment,
        },
        "acknowledgements": string(palomar.get("acknowledgements"), "palomar.acknowledgements"),
    }
    return metadata


def comparator(project_data: Mapping[str, Any]) -> dict[str, Any]:
    """Build comparator.json data."""
    lean = mapping(project_data["lean"], "lean")
    return {
        "challenge_module": "Challenge",
        "solution_module": "Solution",
        "theorem_names": string_list(lean.get("theorem_names"), "lean.theorem_names"),
        "definition_names": string_list(
            lean.get("definition_names", []), "lean.definition_names", allow_empty=True
        ),
        "permitted_axioms": string_list(
            lean.get("permitted_axioms"), "lean.permitted_axioms", allow_empty=True
        ),
        "enable_nanoda": True,
    }


def citation(project_data: Mapping[str, Any]) -> str:
    """Render deterministic CFF metadata."""
    project = mapping(project_data["project"], "project")
    authors = cast(list[dict[str, Any]], project["authors"])
    lines = [
        "cff-version: 1.2.0",
        'message: "If you use this formalization, cite the repository and its '
        'mathematical sources."',
        "type: software",
        f"title: {json.dumps(string(project.get('name'), 'project.name'))}",
        "authors:",
    ]
    for author in authors:
        lines.extend(
            (
                "  - family-names: "
                + json.dumps(string(author.get("family_names"), "author.family_names")),
                "    given-names: "
                + json.dumps(string(author.get("given_names"), "author.given_names")),
            )
        )
    description = string(project.get("description"), "project.description")
    repository_url = string(project.get("repository_url"), "project.repository_url")
    lines.extend(
        (
            f"abstract: {json.dumps(description)}",
            "license: Apache-2.0",
            f"repository-code: {json.dumps(repository_url)}",
            f"url: {json.dumps(repository_url)}",
            "keywords:",
            '  - "Lean 4"',
            '  - "formalized mathematics"',
        )
    )
    return "\n".join(lines) + "\n"


def activate(root: Path, project_data: Mapping[str, Any]) -> None:
    """Write the public submission metadata after all semantic preflights."""
    lean = mapping(project_data["lean"], "lean")
    theorem_names = string_list(lean.get("theorem_names"), "lean.theorem_names")
    definition_names = string_list(
        lean.get("definition_names", []), "lean.definition_names", allow_empty=True
    )
    check_statement_surface(root, theorem_names, definition_names)
    metadata = formalization(project_data, root)
    (root / "formalization.yaml").write_text(
        "# yaml-language-server: $schema=https://raw.githubusercontent.com/"
        "mathlib-initiative/formalization.yaml/main/schema/formalization.schema.json\n"
        + json.dumps(metadata, indent=2, ensure_ascii=True)
        + "\n",
        encoding="utf-8",
        newline="\n",
    )
    (root / "comparator.json").write_text(
        json.dumps(comparator(project_data), indent=2, ensure_ascii=True) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    (root / "CITATION.cff").write_text(citation(project_data), encoding="utf-8", newline="\n")


def parse_arguments(arguments: Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--activate", action="store_true")
    return parser.parse_args(arguments)


def main(arguments: Sequence[str] | None = None) -> int:
    """Check or activate the Palomar submission surface."""
    options = parse_arguments(arguments)
    root = ROOT
    try:
        state = validate_state(root)
        project_data = state["PROJECT.json"]
        if "palomar" not in project_data:
            raise SubmissionFailure(
                "Research-only project. Complete PROJECT.palomar.example.json metadata "
                "in PROJECT.json and move sources into palomar.sources before submission."
            )
        lean = mapping(project_data["lean"], "lean")
        check_statement_surface(
            root,
            string_list(lean.get("theorem_names"), "lean.theorem_names"),
            string_list(
                lean.get("definition_names", []), "lean.definition_names", allow_empty=True
            ),
        )
        formalization(project_data, root)
        if options.activate:
            activate(root, project_data)
            print("submission metadata activated; run the public release profile")
        else:
            print("submission surface preflight passed; use --activate to write metadata")
    except (SubmissionFailure, StateFailure, OSError, ValueError, json.JSONDecodeError) as error:
        print(f"submission sync failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
