from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = (
    REPOSITORY_ROOT
    / ".agents"
    / "skills"
    / "lean-eval-submission"
    / "scripts"
    / "structure_submission.py"
)


def _load_script() -> ModuleType:
    spec = importlib.util.spec_from_file_location("structure_submission", SCRIPT_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


submission = _load_script()


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="")


def test_parser_handles_public_multiple_and_multiline_imports() -> None:
    source = """\
/- import Fake.Block -/
public import Foo.A Foo.B -- import Fake.Line
import
  Foo.C
  Foo.D

#eval "import Fake.String"
"""
    assert [ref.module for ref in submission.parse_imports(source)] == [
        "Foo.A",
        "Foo.B",
        "Foo.C",
        "Foo.D",
    ]


def test_plan_is_read_only_and_rewrites_only_import_tokens(tmp_path: Path) -> None:
    source_root = tmp_path / "source"
    entry = tmp_path / "authored" / "Submission.lean"
    destination = tmp_path / "output"
    _write(
        source_root / "Project" / "Main.lean",
        """\
public import
  Project.Support
-- import Project.CommentOnly
def note := "import Project.StringOnly"
""",
    )
    _write(source_root / "Project" / "Support.lean", "import Mathlib.Data.Nat.Basic\n")
    _write(entry, "import ChallengeDeps\nimport Project.Main\n")

    plan = submission.build_plan(
        entry=str(entry),
        source_roots=[str(source_root)],
        authored_values=[],
        destination=str(destination),
        extra_platform_prefixes=[],
    )

    assert not destination.exists()
    assert set(plan.vendored) == {"Project.Main", "Project.Support"}
    main_output = plan.output_files[Path("Submission/Project/Main.lean")]
    assert "Submission.Project.Support" in main_output
    assert "-- import Project.CommentOnly" in main_output
    assert '"import Project.StringOnly"' in main_output


def test_unknown_prefix_fails_closed(tmp_path: Path) -> None:
    source_root = tmp_path / "source"
    entry = tmp_path / "Submission.lean"
    _write(source_root / "Project" / "Main.lean", "import Missing.Package\n")
    _write(entry, "import Project.Main\n")

    with pytest.raises(submission.SubmissionError, match="Unclassified import"):
        submission.build_plan(
            entry=str(entry),
            source_roots=[str(source_root)],
            authored_values=[],
            destination=str(tmp_path / "output"),
            extra_platform_prefixes=[],
        )


def test_validation_scans_every_shipped_file_as_a_root(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    _write(workspace / "Submission.lean", "import Submission.A\n")
    _write(workspace / "Submission" / "A.lean", "import Mathlib.Data.Nat.Basic\n")
    _write(workspace / "Submission" / "Unused.lean", "import Submission.Missing\n")
    _write(
        workspace / "Submission" / "VENDORED_MODULES.txt",
        "A\nUnused\n",
    )

    with pytest.raises(submission.SubmissionError, match="unresolved import"):
        submission.validate_workspace(
            workspace,
            authored_modules=[],
            extra_platform_prefixes=[],
        )


def test_validation_rejects_unreachable_shipped_module(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    _write(workspace / "Submission.lean", "import Submission.A\n")
    _write(workspace / "Submission" / "A.lean", "import Mathlib.Data.Nat.Basic\n")
    _write(workspace / "Submission" / "Extra.lean", "import Mathlib.Data.Nat.Basic\n")
    _write(workspace / "Submission" / "VENDORED_MODULES.txt", "A\nExtra\n")

    with pytest.raises(submission.SubmissionError, match="not reachable"):
        submission.validate_workspace(
            workspace,
            authored_modules=[],
            extra_platform_prefixes=[],
        )


def test_write_stages_then_validates_complete_overlay(tmp_path: Path) -> None:
    source_root = tmp_path / "source"
    entry = tmp_path / "authored" / "Submission.lean"
    helper = tmp_path / "authored" / "Helpers.lean"
    destination = tmp_path / "output"
    _write(source_root / "Project" / "Main.lean", "import Mathlib.Data.Nat.Basic\n")
    _write(helper, "import Project.Main\n")
    _write(entry, "import ChallengeDeps\nimport Helpers\n")

    plan = submission.build_plan(
        entry=str(entry),
        source_roots=[str(source_root)],
        authored_values=[f"Helpers={helper}"],
        destination=str(destination),
        extra_platform_prefixes=[],
    )
    backup = submission._write_plan(plan, replace_existing=False)

    assert backup is None
    assert (destination / "Submission.lean").is_file()
    assert (destination / "Submission" / "Helpers.lean").is_file()
    assert (destination / "Submission" / "Project" / "Main.lean").is_file()
    report = submission.validate_workspace(
        destination,
        authored_modules=["Helpers"],
        extra_platform_prefixes=[],
    )
    assert report.vendored_modules == ("Project.Main",)


def test_manifest_must_match_exact_vendored_inventory(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    _write(workspace / "Submission.lean", "import Submission.Helpers\n")
    _write(workspace / "Submission" / "Helpers.lean", "import Submission.Project.Main\n")
    _write(
        workspace / "Submission" / "Project" / "Main.lean",
        "import Mathlib.Data.Nat.Basic\n",
    )
    _write(workspace / "Submission" / "VENDORED_MODULES.txt", "Project.Wrong\n")

    with pytest.raises(submission.SubmissionError, match="manifest mismatch"):
        submission.validate_workspace(
            workspace,
            authored_modules=["Helpers"],
            extra_platform_prefixes=[],
        )
