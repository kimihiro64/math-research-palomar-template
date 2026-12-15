"""Configure the same desk tools in any project, without account-specific defaults."""

from __future__ import annotations

import argparse
import os
import re
import tempfile
import tomllib
from pathlib import Path

from .builds import git, tracked
from .jobs import executable
from .screen import blob, digest
from .services import NAME, require

START = "# BEGIN math_research (managed by server.py)"
END = "# END math_research"


def configure_desk(args: argparse.Namespace) -> None:
    """A configured math desk includes the whole assignment cycle."""
    if args.owner:
        require(
            NAME.fullmatch(args.owner) and not args.github_auth,
            "Do not combine a legacy owner pin with a provider",
        )
    args.github_auth = args.github_auth or ("git" if args.owner else "client")
    require(
        re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", args.token_env),
        "Use an environment variable name for --token-env",
    )
    if args.read_only:
        require(
            not (args.allow_build or args.allow_desk or args.allow_publish),
            "Remove write flags when using --read-only",
        )
        return
    if not args.oma:
        require(not args.allow_desk and not args.allow_publish, "Desk requires --oma")
        return
    generating = args.install or args.print_config
    # Keep existing clients that only supplied a checkout and login usable.
    if not args.model and not generating and not args.allow_desk and not args.allow_publish:
        return
    require(
        re.fullmatch("[A-Za-z0-9._-]{2,100}", args.model)
        and args.model.lower() not in ("unknown", "actual_model_id", "model_id"),
        "Supply the actual --model for this session, or use --read-only",
    )
    if args.allow_desk and not args.allow_publish and not generating:
        return  # Legacy, explicitly desk-only configuration.
    args.allow_build = args.allow_desk = args.allow_publish = True
    if not args.checker:
        path = tracked(args.oma, args.git, "tools/check.sh")
        require(
            blob(path.read_bytes()) == git(args.oma, args.git, "rev-parse", "HEAD:tools/check.sh"),
            "Review the modified checker or restore the tracked revision before setup",
        )
        args.checker = str(path)
    if not args.checker_sha256:
        path = executable(args.checker)
        require(generating, "Pin the checker using --install or --print-config")
        args.checker_sha256 = digest(path.read_bytes())
    if generating:
        verify_checker(args)


def verify_checker(args: argparse.Namespace) -> None:
    """Check the pinned executable before claiming work, even after a server restart."""
    path = executable(args.checker)
    require(
        digest(path.read_bytes()) == args.checker_sha256,
        "Checker changed. Review it and rerun setup.",
    )
    if path.suffix != ".py":
        require(
            os.access(path, os.X_OK) and (os.name != "nt" or path.suffix.lower() == ".exe"),
            "Use the upstream checker in Linux or WSL, or supply a runnable --checker",
        )
    if args.oma_fc:
        require(
            Path(args.oma_fc).is_absolute() and Path(args.oma_fc).is_dir(),
            "Missing prepared --oma-fc directory",
        )


def install(root: Path, section: str) -> Path:
    """Update just the managed server section, keeping other project settings intact."""
    directory = root / ".codex"
    path = directory / "config.toml"
    require(
        directory.resolve() == directory and not path.is_symlink(),
        "Expected a local .codex/config.toml",
    )
    directory.mkdir(mode=0o700, exist_ok=True)
    before = path.read_bytes() if path.exists() else b""
    current = before.decode("utf-8")
    document = tomllib.loads(current)
    server = tomllib.loads(section)["mcp_servers"]["math_research"]
    existing = document.setdefault("mcp_servers", {})
    block = START + "\n" + section.rstrip() + "\n" + END
    if START in current or END in current:
        require(current.count(START) == current.count(END) == 1, "Ambiguous MCP markers")
        prefix, _, rest = current.partition(START)
        previous, marker, suffix = rest.partition(END)
        require(
            marker
            and tomllib.loads(previous)
            == {"mcp_servers": {"math_research": existing.get("math_research")}},
            "Inspect the managed section before replacing it",
        )
        updated = prefix + block + suffix
    else:
        if existing.get("math_research") == server:
            return path
        require(
            "math_research" not in existing,
            "Existing manual math_research config. Merge --print-config by hand.",
        )
        updated = current + ("\n\n" if current else "") + block + "\n"
    existing["math_research"] = server
    require(tomllib.loads(updated) == document, "Unexpected project config change")
    fd, tmp = tempfile.mkstemp(dir=directory)
    try:
        with os.fdopen(fd, "wb") as file:
            file.write(updated.encode())
        require(
            (path.read_bytes() if path.exists() else b"") == before,
            "Project config changed during setup",
        )
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)
    return path
