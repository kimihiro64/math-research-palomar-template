"""A public user can install the full desk without giving this server a login."""

import asyncio
import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
from mcp import Client
from mcp.client.stdio import StdioServerParameters
from research_mcp.screen import digest
from research_mcp.server import ROOT, config, options
from research_mcp.setup import install, verify_checker

from tools.audit_distribution import audit_child
from tools.create_child import build_child, load_project


def test_public_install(tmp_path: Path) -> None:
    git = shutil.which("git")
    assert git
    project = load_project(ROOT / "examples/cyclic-matches.json")
    child = build_child(ROOT, tmp_path / "fresh", project)
    oma = tmp_path / "math checkout"
    oma.mkdir()
    subprocess.run([git, "init", "--initial-branch=main"], cwd=oma, check=True)
    command = [
        sys.executable,
        "-I",
        ".research/research_mcp/server.py",
        "--install",
        "--oma",
        str(oma),
        "--model",
        "fixture-model",
        "--state-dir",
        str(tmp_path / "state"),
    ]
    if os.name == "nt":
        checker = oma / "checker.py"
        checker.write_text("raise AssertionError('setup must never run me')\n")
        command += ["--checker", str(checker)]
    else:
        checker = oma / "tools/check.sh"
        checker.parent.mkdir()
        checker.write_text("#!/bin/sh\nexit 1\n", encoding="ascii")
        checker.chmod(0o755)
        subprocess.run([git, "add", "tools/check.sh"], cwd=oma, check=True)
        subprocess.run(
            [
                git,
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.invalid",
                "-c",
                "commit.gpgSign=false",
                "commit",
                "-m",
                "fixture",
            ],
            cwd=oma,
            check=True,
        )
    cfg = child / ".codex/config.toml"
    cfg.parent.mkdir()
    other = b'[mcp_servers.other]\ncommand = "keep"\n'
    cfg.write_bytes(other)
    subprocess.run(command, cwd=child, check=True)
    raw = cfg.read_bytes()
    assert raw.startswith(other)
    conf = tomllib.loads(raw.decode())["mcp_servers"]["math_research"]
    assert digest(checker.read_bytes()) in conf["args"]
    assert "--owner" not in conf["args"] and "--install" not in conf["args"]
    assert not any(arg.startswith("--allow") for arg in conf["args"])
    args = options(conf["args"][2:])
    assert args.github_auth == "client" and args.allow_publish
    verify_checker(args)

    async def smoke() -> None:
        params = StdioServerParameters(
            command=conf["command"], args=conf["args"], cwd=conf["cwd"], env=dict(os.environ)
        )
        async with Client(params, read_timeout_seconds=15) as client:
            names = {t.name for t in (await client.list_tools()).tools}
            assert {
                "github_connect",
                "lts_acquire",
                "lts_beat",
                "lts_note",
                "lts_check",
                "lts_preview",
                "lts_publish",
                "lts_recover_pr",
                "lts_release",
            } <= names
            state = (await client.call_tool("project_status", {})).structured_content
            assert state["publish"] and state["desk_writes"] and not state["connected"]
            assert (await client.call_tool("lts_queue", {})).is_error

    asyncio.run(smoke())
    checker.write_text("changed\n", encoding="ascii")
    with pytest.raises(ValueError, match="Checker changed"):
        verify_checker(args)
    audit_child(ROOT, child)
    assert not subprocess.check_output([git, "ls-files", "--", ".codex", ".research"], cwd=child)


def test_profiles_and_config_preservation(tmp_path: Path) -> None:
    git = shutil.which("git")
    assert git
    argv = ["--print-config", "--oma", str(ROOT), "--read-only"]
    rendered = config(argv, git)
    path = install(tmp_path, rendered)
    original = path.read_bytes()
    assert install(tmp_path, rendered).read_bytes() == original
    conf = tomllib.loads(rendered)["mcp_servers"]["math_research"]
    args = options(conf["args"][2:])
    assert not args.allow_desk and not args.allow_publish and not args.allow_build
    with pytest.raises(ValueError, match="model"):
        options(["--oma", str(ROOT), "--install"])
    manual = b'[mcp_servers.math_research]\ncommand="custom"\n'
    path.write_bytes(manual)
    with pytest.raises(ValueError, match="manual"):
        install(tmp_path, rendered)
    assert path.read_bytes() == manual
