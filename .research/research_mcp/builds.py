"""Project-local, offline checks with no arbitrary shell or target arguments."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
import uuid
from pathlib import Path

from .desk import Desk, public_text
from .jobs import Report, Runner, environment, executable
from .screen import blob, digest, safe_file
from .services import identifier, require


def git(root: Path, binary: str, *args: str) -> str:
    cmd = [str(executable(binary)), "--no-optional-locks", "-C", str(root), *args]
    result = subprocess.run(
        cmd,
        env=environment(),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        timeout=15,
        check=False,
    )
    require(result.returncode == 0, "Local Git query failed")
    return result.stdout.decode("utf-8").rstrip("\r\n")


def tracked(root: Path, binary: str, relative: str) -> Path:
    items = git(root, binary, "ls-files", "-z", "--", relative).split("\0")
    require(items == [relative, ""], "Expected one tracked source path")
    file = safe_file(root, items[0])
    require(file.is_file(), "Tracked source is missing")
    return file


def lean_build(
    runner: Runner, root: Path, git_bin: str, lean: str, cache: list[str], module: str, timeout: int
) -> Report:
    """Use an explicitly installed compiler, never an elan shim or a resolver."""
    require(
        re.fullmatch(r"[A-Za-z_][A-Za-z0-9_']*(?:\.[A-Za-z_][A-Za-z0-9_']*)*", module),
        "Expected a dotted module name",
    )
    pin = tracked(root, git_bin, "lean-toolchain").read_text().strip()
    match = re.fullmatch(r"leanprover/lean4:v([0-9]+\.[0-9]+\.[0-9]+(?:-rc[0-9]+)?)", pin)
    require(match, "A release toolchain pin is required")
    compiler = executable(lean)
    version = pin.split(":v")[1]
    library = compiler.parent.parent / "lib" / "lean"
    init = library / "Init.olean"
    require(
        init.is_file() and compiler.name in ("lean", "lean.exe"), "Select a real Lean installation"
    )
    env = environment()
    env["PATH"] = str(compiler.parent) + os.pathsep + env.get("PATH", "")
    info = subprocess.run(
        [str(compiler), "--version"],
        cwd=root,
        env=env,
        capture_output=True,
        stdin=subprocess.DEVNULL,
        check=True,
        timeout=10,
        text=True,
    ).stdout
    commit = re.search(r"commit ([a-f0-9]{7,40})", info)
    if not commit or not re.search(r"version " + re.escape(version) + r"[, )]", info):
        raise ValueError("Compiler differs from the tracked toolchain pin")

    def header(file: Path) -> None:
        with file.open("rb") as stream:
            start = stream.read(96)
        require(
            start.startswith(b"olean")
            and start[7:40].split(b"\0")[0] == version.encode()
            and start[40:80].startswith(commit[1].encode()),
            "Incompatible cached object: " + file.name,
        )

    header(init)
    roots = [Path(p) for p in cache]
    require(
        all(p.is_absolute() and p.is_dir() and os.pathsep not in str(p) for p in roots),
        "LEAN_PATH entries must be existing absolute cache directories",
    )
    out = safe_file(root, ".research/runtime/lean")
    source = tracked(root, git_bin, module.replace(".", "/") + ".lean")
    original = source.read_bytes()
    # Lean checks transitive object compatibility. Preflight direct imports before launch.
    for line in original.decode().splitlines():
        found = re.match(r"^\s*(?:(?:public|meta)\s+)*import\s+(.+)$", line)
        if not found:
            continue
        for module_id in found[1].split("--")[0].split():
            parts = [part.removeprefix("«").removesuffix("»") for part in module_id.split(".")]
            require(all(re.fullmatch(r"[\w']+", p) for p in parts), "Unsupported import syntax")
            relative = Path(*parts).with_suffix(".olean")
            provider = next(
                (r / relative for r in [out, *roots, library] if (r / relative).is_file()), None
            )
            if provider is None:
                raise ValueError("Missing cached provider: " + module_id)
            header(provider)
    out.mkdir(parents=True, exist_ok=True)
    env["LEAN_PATH"] = os.pathsep.join(map(str, [out, *roots]))
    target = out / (module.replace(".", "/") + ".olean")
    require(target.resolve() == target, "Invalid output path")
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_name(uuid.uuid4().hex + ".olean")

    def accept(_: str) -> Report:
        require(
            source.read_bytes() == original and tmp.is_file(), "Missing output or changed source"
        )
        header(tmp)
        tmp.replace(target)
        return {
            "module": module,
            "source_sha256": digest(original),
            "version": version,
            "compiler_commit": commit[1],
            "artifact": str(target.relative_to(root)),
        }

    return runner.start(
        "lean",
        [str(compiler), "-j1", "-o", str(tmp), str(source.relative_to(root))],
        root,
        timeout,
        accept,
        env,
    )


def proof_bytes(desk: Desk, task: Report) -> bytes:
    proof = safe_file(desk.screen.root, task["screen"]["path"])
    require(
        proof.is_file() and 0 < proof.stat().st_size <= 1_000_000, "Missing proof or size limit"
    )
    raw = proof.read_bytes()
    src = public_text(raw.decode("utf-8"), task["lease"])
    require(
        not re.search(
            r"\b(?:sorry|sorryAx|axiom|admit|native_decide|unsafe|run_cmd|implemented_by)\b", src
        ),
        "Remove forbidden declarations before the official check",
    )
    parent = task["screen"]["prerequisite"]
    if parent:
        require(
            blob(safe_file(desk.screen.root, parent).read_bytes())
            == task["screen"]["prerequisite_blob"],
            "Prerequisite changed since screening",
        )
    return raw


def check_proof(
    desk: Desk, runner: Runner, checker: str, pin: str, fc: str, timeout: int
) -> Report:
    """Checker interface matches tools/check.sh FILE VERDICT_JSON."""
    task = desk.active()
    require(
        task.get("recorded") == "start" and not task.get("pending") and not task.get("pr"),
        "Require an open attempt without an unresolved write or submitted PR",
    )
    require(time.time() - task["last_beat"] < 420, "Renew the lease before checking")
    if task["role"] == "lead":
        require(task.get("plan"), "Post the team plan before checking")
    path = executable(checker)
    require(digest(path.read_bytes()) == pin, "Review the checker and its SHA-256")
    root = desk.screen.root
    problem = identifier(task["problem"])
    relative = f"proofs/{problem}.lean"
    require(task["screen"]["path"] == relative, "Unexpected proof file")
    source = proof_bytes(desk, task)
    attempt = task["attempt"]
    verdict = desk.store.root / (uuid.uuid4().hex + ".json")
    env = environment()
    if fc:
        require(Path(fc).is_absolute() and Path(fc).is_dir(), "Missing prepared OMA_FC")
        env["OMA_FC"] = fc
    require(os.environ.get("OMA_NO_LOCAL_CHECKS") != "1", "Local checks disabled")
    task.pop("checked", None)
    task.pop("preview", None)

    def accept(job: str) -> Report:
        with desk.store.transaction():
            active = desk.active()
            require(
                active["attempt"] == attempt and proof_bytes(desk, active) == source,
                "Proof changed",
            )
            require(
                verdict.is_file()
                and not verdict.is_symlink()
                and verdict.stat().st_size < 1_000_000,
                "Expected a fresh checker verdict",
            )
            row = json.loads(verdict.read_bytes())
            require(
                row.get("verdict") == "accepted" and row.get("file") == relative,
                "Unaccepted file or verdict",
            )
            require(
                (row.get("prerequisite") or "") == active["screen"]["prerequisite"],
                "Checker prerequisite differs from screened input",
            )
            receipt = {
                "sha256": digest(source),
                "blob": blob(source),
                "checker": pin,
                "job": job,
                "prerequisite_blob": active["screen"]["prerequisite_blob"],
            }
            active["checked"] = receipt
            return receipt

    prefix = [sys.executable, "-I"] if path.suffix == ".py" else []
    return runner.start(
        "lts-check", [*prefix, str(path), relative, str(verdict)], root, timeout, accept, env
    )
