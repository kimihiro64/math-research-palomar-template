"""Drive a newly generated private server via the real stdio transport."""

import asyncio
import os
import shutil
import subprocess
import sys
from pathlib import Path

from mcp import Client
from mcp.client.stdio import StdioServerParameters
from research_mcp.server import ROOT

from tools.audit_distribution import audit_child
from tools.create_child import build_child, load_project


def test_generated_server(tmp_path: Path) -> None:
    project = load_project(ROOT / "examples/cyclic-matches.json")
    child = build_child(ROOT, tmp_path / "child", project)
    server = child / ".research/research_mcp/server.py"
    git = shutil.which("git")
    assert git and server.is_file()

    async def check() -> None:
        params = StdioServerParameters(
            command=sys.executable,
            args=[
                "-I",
                str(server),
                "--git",
                str(git),
                "--allow-build",
                "--state-dir",
                str(tmp_path / "private"),
            ],
            cwd=str(child),
            env=dict(os.environ),
        )
        async with Client(params, read_timeout_seconds=30) as client:
            status = await client.call_tool("project_status", {})
            assert not status.is_error, status
            snapshot = status.structured_content["snapshot"]
            assert snapshot["quantifier_signature"] == project["problem"]["informal_statement"]
            launch = await client.call_tool("project_check", {"timeout": 90})
            assert not launch.is_error, launch
            job = launch.structured_content["job"]
            for _ in range(480):
                answer = await client.call_tool("job_status", {"job": job})
                assert not answer.is_error, answer
                result = answer.structured_content
                if result["status"] != "running":
                    break
                await asyncio.sleep(0.25)
            assert result["status"] == "succeeded" and result["exit_code"] == 0, result

    asyncio.run(check())
    audit_child(ROOT, child)
    assert not subprocess.check_output(
        [git, "ls-files", "--", ".research", ".codex", ".agents", "AGENTS.md"], cwd=child
    )
