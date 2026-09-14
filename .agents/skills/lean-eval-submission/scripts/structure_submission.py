#!/usr/bin/env python3
"""Build and validate a self-contained LeanEval Submission overlay."""

from __future__ import annotations

import argparse
import os
import re
import sys
import tempfile
from collections import deque
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

DEFAULT_PLATFORM_PREFIXES = (
    "Aesop",
    "Batteries",
    "Challenge",
    "ChallengeDeps",
    "Cli",
    "ImportGraph",
    "Init",
    "Lean",
    "LeanSearchClient",
    "Mathlib",
    "Plausible",
    "ProofWidgets",
    "Qq",
    "Std",
)
EXCLUDED_DIRECTORIES = frozenset(
    {".git", ".lake", ".mypy_cache", ".pytest_cache", ".ruff_cache", "__pycache__", "build"}
)
MODULE_TOKEN = re.compile(r"[A-Za-z_][A-Za-z0-9_']*(?:\.[A-Za-z_][A-Za-z0-9_']*)*")
IMPORT_HEAD = re.compile(r"^[ \t]*(?:public[ \t]+)?import\b")
PROOF_TOKEN = re.compile(r"\b(?:admit|axiom|sorry)\b")


class SubmissionError(RuntimeError):
    """A fail-closed packaging or validation error."""


@dataclass(frozen=True)
class ImportRef:
    module: str
    start: int
    end: int


@dataclass(frozen=True)
class SourceModule:
    name: str
    path: Path
    text: str


@dataclass(frozen=True)
class PackagePlan:
    entry: Path
    destination: Path
    authored: dict[str, SourceModule]
    vendored: dict[str, SourceModule]
    output_files: dict[Path, str]
    platform_prefixes: frozenset[str]


@dataclass(frozen=True)
class ValidationReport:
    shipped_modules: tuple[str, ...]
    vendored_modules: tuple[str, ...]
    non_ascii_modules: tuple[str, ...]
    proof_token_modules: tuple[str, ...]


def _read_utf8(path: Path) -> str:
    if path.is_symlink():
        raise SubmissionError(f"Refusing symbolic-link source: {path}")
    if not path.is_file():
        raise SubmissionError(f"Source is not a regular file: {path}")
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        raise SubmissionError(f"Source is not valid UTF-8: {path}") from exc


def _mask_non_code(source: str) -> str:
    """Mask comments and strings while preserving offsets and newlines."""
    masked = list(source)
    size = len(source)
    index = 0
    block_depth = 0
    in_string = False
    in_line_comment = False

    def blank(position: int) -> None:
        if source[position] not in "\r\n":
            masked[position] = " "

    while index < size:
        if in_line_comment:
            if source[index] in "\r\n":
                in_line_comment = False
            else:
                blank(index)
            index += 1
            continue

        if block_depth:
            if source.startswith("/-", index):
                blank(index)
                blank(index + 1)
                block_depth += 1
                index += 2
            elif source.startswith("-/", index):
                blank(index)
                blank(index + 1)
                block_depth -= 1
                index += 2
            else:
                blank(index)
                index += 1
            continue

        if in_string:
            blank(index)
            if source[index] == "\\" and index + 1 < size:
                index += 1
                blank(index)
            elif source[index] == '"':
                in_string = False
            index += 1
            continue

        if source.startswith("--", index):
            blank(index)
            blank(index + 1)
            in_line_comment = True
            index += 2
        elif source.startswith("/-", index):
            blank(index)
            blank(index + 1)
            block_depth = 1
            index += 2
        elif source[index] == '"':
            blank(index)
            in_string = True
            index += 1
        else:
            index += 1

    if block_depth:
        raise SubmissionError("Unterminated block comment in Lean source")
    if in_string:
        raise SubmissionError("Unterminated string in Lean source")
    return "".join(masked)


def _line_records(text: str) -> list[tuple[int, str]]:
    records: list[tuple[int, str]] = []
    offset = 0
    for line in text.splitlines(keepends=True):
        records.append((offset, line))
        offset += len(line)
    if not records or offset < len(text):
        records.append((offset, text[offset:]))
    return records


def _parse_module_region(masked: str, base_offset: int) -> list[ImportRef]:
    refs: list[ImportRef] = []
    cursor = 0
    for match in MODULE_TOKEN.finditer(masked):
        if masked[cursor : match.start()].strip():
            fragment = masked[cursor : match.start()].strip()
            raise SubmissionError(f"Unsupported import syntax near {fragment!r}")
        refs.append(
            ImportRef(
                module=match.group(0),
                start=base_offset + match.start(),
                end=base_offset + match.end(),
            )
        )
        cursor = match.end()
    if masked[cursor:].strip():
        fragment = masked[cursor:].strip()
        raise SubmissionError(f"Unsupported import syntax near {fragment!r}")
    return refs


def parse_imports(source: str) -> tuple[ImportRef, ...]:
    """Parse ordinary, public, multi-module, and multiline Lean imports."""
    masked = _mask_non_code(source)
    records = _line_records(masked)
    imports: list[ImportRef] = []
    line_index = 0

    while line_index < len(records):
        line_offset, line = records[line_index]
        head = IMPORT_HEAD.match(line)
        if head is None:
            line_index += 1
            continue

        indent = len(line) - len(line.lstrip(" \t"))
        same_line = _parse_module_region(line[head.end() :], line_offset + head.end())
        if same_line:
            imports.extend(same_line)
            line_index += 1
            continue

        continuation: list[ImportRef] = []
        next_index = line_index + 1
        while next_index < len(records):
            next_offset, next_line = records[next_index]
            if not next_line.strip():
                next_index += 1
                continue
            next_indent = len(next_line) - len(next_line.lstrip(" \t"))
            if next_indent <= indent:
                break
            line_refs = _parse_module_region(next_line, next_offset)
            if not line_refs:
                break
            continuation.extend(line_refs)
            next_index += 1

        if not continuation:
            source_line = source.count("\n", 0, line_offset) + 1
            raise SubmissionError(f"Import command has no modules at line {source_line}")
        imports.extend(continuation)
        line_index = next_index

    return tuple(imports)


def _normalize_submission_module(module: str) -> str:
    prefix = "Submission."
    if module.startswith(prefix):
        module = module[len(prefix) :]
    if module == "Submission" or not MODULE_TOKEN.fullmatch(module):
        raise SubmissionError(f"Invalid module name: {module!r}")
    return module


def _module_from_path(relative: Path) -> str:
    if relative.suffix != ".lean":
        raise SubmissionError(f"Expected a Lean source path: {relative}")
    module = ".".join(relative.with_suffix("").parts)
    return _normalize_submission_module(module)


def _top_prefix(module: str) -> str:
    return module.split(".", maxsplit=1)[0]


def _resolve_file(raw_path: str) -> Path:
    path = Path(raw_path).expanduser().resolve(strict=True)
    if path.is_symlink() or not path.is_file():
        raise SubmissionError(f"Expected a regular, non-symlink file: {path}")
    return path


def _resolve_directory(raw_path: str) -> Path:
    path = Path(raw_path).expanduser().resolve(strict=True)
    if path.is_symlink() or not path.is_dir():
        raise SubmissionError(f"Expected a regular, non-symlink directory: {path}")
    return path


def _index_source_roots(raw_roots: Iterable[str]) -> dict[str, SourceModule]:
    roots = [_resolve_directory(raw_root) for raw_root in raw_roots]
    if not roots:
        raise SubmissionError("At least one --source-root is required")

    modules: dict[str, SourceModule] = {}
    casefolded: dict[str, str] = {}
    for root in roots:
        for current_raw, directory_names, file_names in os.walk(root, followlinks=False):
            current = Path(current_raw)
            kept_directories: list[str] = []
            for directory_name in sorted(directory_names):
                candidate = current / directory_name
                if directory_name in EXCLUDED_DIRECTORIES:
                    continue
                if candidate.is_symlink():
                    raise SubmissionError(f"Refusing symbolic-link directory: {candidate}")
                kept_directories.append(directory_name)
            directory_names[:] = kept_directories

            for file_name in sorted(file_names):
                if not file_name.endswith(".lean"):
                    continue
                path = current / file_name
                if path.is_symlink() or not path.is_file():
                    raise SubmissionError(f"Refusing non-regular Lean source: {path}")
                module = _module_from_path(path.relative_to(root))
                folded = module.casefold()
                if folded in casefolded and casefolded[folded] != module:
                    raise SubmissionError(
                        f"Case-insensitive module collision: {casefolded[folded]} and {module}"
                    )
                if module in modules and modules[module].path != path:
                    raise SubmissionError(
                        f"Module collision for {module}: {modules[module].path} and {path}"
                    )
                casefolded[folded] = module
                modules[module] = SourceModule(module, path, _read_utf8(path))
    return modules


def _parse_authored(values: Iterable[str]) -> dict[str, SourceModule]:
    authored: dict[str, SourceModule] = {}
    casefolded: dict[str, str] = {}
    for value in values:
        if "=" not in value:
            raise SubmissionError("--authored must have MODULE=PATH form")
        raw_module, raw_path = value.split("=", maxsplit=1)
        module = _normalize_submission_module(raw_module.strip())
        path = _resolve_file(raw_path.strip())
        folded = module.casefold()
        if folded in casefolded:
            raise SubmissionError(f"Duplicate authored module: {module}")
        casefolded[folded] = module
        authored[module] = SourceModule(module, path, _read_utf8(path))
    return authored


def _classify_import(
    imported: str,
    available: dict[str, SourceModule],
    authored: dict[str, SourceModule],
    platform_prefixes: frozenset[str],
) -> tuple[str, str | None]:
    if imported.startswith("Submission."):
        local = _normalize_submission_module(imported)
        if local not in authored and local not in available:
            raise SubmissionError(f"Unresolved vendored import: {imported}")
        return "local", local
    if _top_prefix(imported) in platform_prefixes:
        return "platform", None
    if imported in authored or imported in available:
        return "local", imported
    raise SubmissionError(f"Unclassified import {imported}; add its source root or platform prefix")


def _rewrite_imports(
    source: str,
    available: dict[str, SourceModule],
    authored: dict[str, SourceModule],
    platform_prefixes: frozenset[str],
) -> str:
    replacements: list[tuple[int, int, str]] = []
    for ref in parse_imports(source):
        kind, local = _classify_import(ref.module, available, authored, platform_prefixes)
        if kind == "local" and local is not None:
            replacements.append((ref.start, ref.end, f"Submission.{local}"))
    rewritten = source
    for start, end, replacement in reversed(replacements):
        rewritten = rewritten[:start] + replacement + rewritten[end:]
    return rewritten


def _assert_acyclic(edges: dict[str, set[str]]) -> None:
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(module: str, trail: tuple[str, ...]) -> None:
        if module in visiting:
            cycle_start = trail.index(module)
            cycle = (*trail[cycle_start:], module)
            raise SubmissionError(f"Import cycle: {' -> '.join(cycle)}")
        if module in visited:
            return
        visiting.add(module)
        for dependency in sorted(edges.get(module, set())):
            visit(dependency, (*trail, module))
        visiting.remove(module)
        visited.add(module)

    for module in sorted(edges):
        visit(module, ())


def _source_audit(vendored: dict[str, SourceModule]) -> tuple[tuple[str, ...], tuple[str, ...]]:
    non_ascii = tuple(
        sorted(
            module
            for module, source in vendored.items()
            if any(ord(character) > 127 for character in source.text)
        )
    )
    proof_tokens = tuple(
        sorted(
            module
            for module, source in vendored.items()
            if PROOF_TOKEN.search(_mask_non_code(source.text))
        )
    )
    return non_ascii, proof_tokens


def _render_audit(vendored: dict[str, SourceModule]) -> str:
    non_ascii, proof_tokens = _source_audit(vendored)
    lines = [
        "Vendored sources were copied as UTF-8.",
        f"non_ascii_modules={len(non_ascii)}",
        f"proof_token_modules={len(proof_tokens)}",
        "",
        "[non_ascii_modules]",
        *non_ascii,
        "",
        "[proof_token_modules]",
        *proof_tokens,
        "",
    ]
    return "\n".join(lines)


def build_plan(
    *,
    entry: str,
    source_roots: Sequence[str],
    authored_values: Sequence[str],
    destination: str,
    extra_platform_prefixes: Sequence[str],
) -> PackagePlan:
    entry_path = _resolve_file(entry)
    destination_path = Path(destination).expanduser().resolve(strict=False)
    available = _index_source_roots(source_roots)
    authored = _parse_authored(authored_values)
    platform_prefixes = frozenset((*DEFAULT_PLATFORM_PREFIXES, *extra_platform_prefixes))

    entry_text = _read_utf8(entry_path)
    queue: deque[str] = deque()
    for ref in parse_imports(entry_text):
        kind, local = _classify_import(ref.module, available, authored, platform_prefixes)
        if kind == "local" and local is not None:
            queue.append(local)

    selected: dict[str, SourceModule] = {}
    edges: dict[str, set[str]] = {"Submission": set(queue)}
    while queue:
        module = queue.popleft()
        if module in selected:
            continue
        source = authored.get(module, available.get(module))
        if source is None:
            raise SubmissionError(f"Missing local source for {module}")
        selected[module] = source
        dependencies: set[str] = set()
        for ref in parse_imports(source.text):
            kind, local = _classify_import(ref.module, available, authored, platform_prefixes)
            if kind == "local" and local is not None:
                dependencies.add(local)
                queue.append(local)
        edges[module] = dependencies

    unreachable_authored = sorted(set(authored) - set(selected))
    if unreachable_authored:
        raise SubmissionError(
            "Authored modules are not reachable from Submission.lean: "
            + ", ".join(unreachable_authored)
        )
    _assert_acyclic(edges)

    selected_authored = {
        module: source for module, source in selected.items() if module in authored
    }
    vendored = {module: source for module, source in selected.items() if module not in authored}
    output_files: dict[Path, str] = {
        Path("Submission.lean"): _rewrite_imports(
            entry_text, available, authored, platform_prefixes
        )
    }
    for module, source in sorted(selected.items()):
        relative = Path("Submission", *module.split(".")).with_suffix(".lean")
        if relative in output_files:
            raise SubmissionError(f"Destination collision: {relative}")
        output_files[relative] = _rewrite_imports(
            source.text, available, authored, platform_prefixes
        )

    manifest = "\n".join(sorted(vendored))
    if manifest:
        manifest += "\n"
    output_files[Path("Submission", "VENDORED_MODULES.txt")] = manifest
    output_files[Path("Submission", "SOURCE_AUDIT.txt")] = _render_audit(vendored)
    folded_paths: dict[str, Path] = {}
    for relative in output_files:
        folded = str(relative).casefold()
        if folded in folded_paths:
            raise SubmissionError(
                f"Case-insensitive destination collision: {folded_paths[folded]} and {relative}"
            )
        folded_paths[folded] = relative

    return PackagePlan(
        entry=entry_path,
        destination=destination_path,
        authored=selected_authored,
        vendored=vendored,
        output_files=output_files,
        platform_prefixes=platform_prefixes,
    )


def _parse_manifest(path: Path) -> tuple[str, ...]:
    modules = tuple(
        line.strip()
        for line in _read_utf8(path).splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    )
    for module in modules:
        _normalize_submission_module(module)
    if tuple(sorted(set(modules))) != modules:
        raise SubmissionError("VENDORED_MODULES.txt must be unique and ordinally sorted")
    return modules


def validate_workspace(
    workspace: Path,
    *,
    authored_modules: Iterable[str],
    extra_platform_prefixes: Iterable[str],
    check_manifest: bool = True,
) -> ValidationReport:
    workspace = workspace.resolve(strict=True)
    entry_path = workspace / "Submission.lean"
    submission_root = workspace / "Submission"
    if not entry_path.is_file():
        raise SubmissionError(f"Missing Submission.lean: {entry_path}")
    if submission_root.is_symlink() or not submission_root.is_dir():
        raise SubmissionError(f"Missing regular Submission directory: {submission_root}")

    shipped: dict[str, SourceModule] = {}
    casefolded: dict[str, str] = {}
    for path in sorted(submission_root.rglob("*.lean")):
        if path.is_symlink() or not path.is_file():
            raise SubmissionError(f"Refusing non-regular shipped source: {path}")
        module = _module_from_path(path.relative_to(submission_root))
        folded = module.casefold()
        if folded in casefolded:
            raise SubmissionError(
                f"Case-insensitive shipped module collision: {casefolded[folded]} and {module}"
            )
        casefolded[folded] = module
        shipped[module] = SourceModule(module, path, _read_utf8(path))
    if not shipped:
        raise SubmissionError("Submission contains no shipped Lean modules")

    authored = {_normalize_submission_module(module) for module in authored_modules}
    missing_authored = sorted(authored - set(shipped))
    if missing_authored:
        raise SubmissionError(
            "Declared authored modules are missing: " + ", ".join(missing_authored)
        )
    platform_prefixes = frozenset((*DEFAULT_PLATFORM_PREFIXES, *extra_platform_prefixes))

    def local_import(imported: str, owner: str) -> str | None:
        if imported.startswith("Submission."):
            local = _normalize_submission_module(imported)
            if local not in shipped:
                raise SubmissionError(f"{owner}: unresolved import {imported}")
            return local
        if _top_prefix(imported) in platform_prefixes:
            return None
        if imported in shipped:
            raise SubmissionError(
                f"{owner}: local import must be rewritten as Submission.{imported}"
            )
        raise SubmissionError(f"{owner}: unclassified import {imported}")

    edges: dict[str, set[str]] = {"Submission": set()}
    for ref in parse_imports(_read_utf8(entry_path)):
        dependency = local_import(ref.module, "Submission.lean")
        if dependency is not None:
            edges["Submission"].add(dependency)
    for module, source in shipped.items():
        dependencies: set[str] = set()
        for ref in parse_imports(source.text):
            dependency = local_import(ref.module, module)
            if dependency is not None:
                dependencies.add(dependency)
        edges[module] = dependencies
    _assert_acyclic(edges)

    reachable: set[str] = set()
    pending = list(edges["Submission"])
    while pending:
        module = pending.pop()
        if module in reachable:
            continue
        reachable.add(module)
        pending.extend(edges.get(module, set()))
    unreachable = sorted(set(shipped) - reachable)
    if unreachable:
        raise SubmissionError(
            "Shipped modules are not reachable from Submission.lean: " + ", ".join(unreachable)
        )

    vendored = {module: source for module, source in shipped.items() if module not in authored}
    manifest_path = submission_root / "VENDORED_MODULES.txt"
    if check_manifest:
        if not manifest_path.is_file():
            raise SubmissionError(f"Missing vendored manifest: {manifest_path}")
        recorded = _parse_manifest(manifest_path)
        expected = tuple(sorted(vendored))
        if recorded != expected:
            missing = sorted(set(expected) - set(recorded))
            extra = sorted(set(recorded) - set(expected))
            raise SubmissionError(f"Vendored manifest mismatch; missing={missing}, extra={extra}")

    non_ascii, proof_tokens = _source_audit(vendored)
    return ValidationReport(
        shipped_modules=tuple(sorted(shipped)),
        vendored_modules=tuple(sorted(vendored)),
        non_ascii_modules=non_ascii,
        proof_token_modules=proof_tokens,
    )


def _write_plan(plan: PackagePlan, *, replace_existing: bool) -> Path | None:
    destination = plan.destination
    if destination.exists() and not replace_existing:
        raise SubmissionError(
            f"Destination exists; use --replace-existing for an atomic backup: {destination}"
        )
    destination.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f".{destination.name}.stage-", dir=destination.parent))
    try:
        for relative, content in sorted(plan.output_files.items(), key=lambda item: str(item[0])):
            target = staging / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content.encode("utf-8"))
        validate_workspace(
            staging,
            authored_modules=plan.authored,
            extra_platform_prefixes=plan.platform_prefixes - set(DEFAULT_PLATFORM_PREFIXES),
        )
    except Exception as exc:
        raise SubmissionError(
            f"Staged overlay failed validation and was retained at {staging}"
        ) from exc

    backup: Path | None = None
    if destination.exists():
        timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
        backup = destination.with_name(f"{destination.name}.backup-{timestamp}")
        if backup.exists():
            raise SubmissionError(f"Backup destination already exists: {backup}")
        destination.rename(backup)
    try:
        staging.rename(destination)
    except Exception:
        if backup is not None and not destination.exists():
            backup.rename(destination)
        raise
    return backup


def _print_plan(plan: PackagePlan, *, mode: str) -> None:
    print(f"mode={mode}")
    print(f"entry={plan.entry}")
    print(f"destination={plan.destination}")
    print(f"authored_modules={len(plan.authored)}")
    print(f"vendored_modules={len(plan.vendored)}")
    print(f"output_files={len(plan.output_files)}")
    if mode == "plan":
        print("No files were written.")


def _add_package_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--entry", required=True, help="Authored Submission.lean")
    parser.add_argument(
        "--source-root",
        action="append",
        required=True,
        help="Root containing import-addressable Lean modules; repeat as needed",
    )
    parser.add_argument(
        "--authored",
        action="append",
        default=[],
        metavar="MODULE=PATH",
        help="Authored helper under Submission/; repeat as needed",
    )
    parser.add_argument("--destination", required=True, help="Output problem directory")
    parser.add_argument(
        "--platform-prefix",
        action="append",
        default=[],
        help="Additional pristine-workspace module prefix",
    )


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Structure and validate a self-contained LeanEval Submission overlay."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    plan = commands.add_parser("plan", help="Compute and validate without writing")
    _add_package_arguments(plan)
    write = commands.add_parser("write", help="Atomically write a validated overlay")
    _add_package_arguments(write)
    write.add_argument(
        "--replace-existing",
        action="store_true",
        help="Move an existing destination to a timestamped backup before replacement",
    )
    validate = commands.add_parser("validate", help="Validate an existing overlay")
    validate.add_argument("--workspace", required=True)
    validate.add_argument(
        "--authored-module",
        action="append",
        default=[],
        help="Module beneath Submission/ excluded from the vendored manifest",
    )
    validate.add_argument(
        "--platform-prefix",
        action="append",
        default=[],
        help="Additional pristine-workspace module prefix",
    )
    validate.add_argument(
        "--no-manifest-check",
        action="store_true",
        help="Skip exact VENDORED_MODULES.txt comparison",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    try:
        if args.command in {"plan", "write"}:
            plan = build_plan(
                entry=args.entry,
                source_roots=args.source_root,
                authored_values=args.authored,
                destination=args.destination,
                extra_platform_prefixes=args.platform_prefix,
            )
            if args.command == "plan":
                _print_plan(plan, mode="plan")
            else:
                backup = _write_plan(plan, replace_existing=bool(args.replace_existing))
                _print_plan(plan, mode="write")
                if backup is not None:
                    print(f"backup={backup}")
            return 0

        report = validate_workspace(
            Path(args.workspace),
            authored_modules=args.authored_module,
            extra_platform_prefixes=args.platform_prefix,
            check_manifest=not args.no_manifest_check,
        )
        print("mode=validate")
        print(f"shipped_modules={len(report.shipped_modules)}")
        print(f"vendored_modules={len(report.vendored_modules)}")
        print(f"non_ascii_modules={len(report.non_ascii_modules)}")
        print(f"proof_token_modules={len(report.proof_token_modules)}")
        return 0
    except (OSError, SubmissionError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
