import asyncio
import os
import shutil
import sys
import tomllib
from pathlib import Path

from mcp import Client
from mcp.client.stdio import StdioServerParameters
from research_mcp.server import ROOT, config

SERVER = ROOT / ".research/research_mcp/server.py"


def test_config_and_stdio(tmp_path: Path) -> None:
    git = shutil.which("git")
    assert git
    rendered = tomllib.loads(config(["--print-config", "--state-dir", str(tmp_path)], git))
    conf = rendered["mcp_servers"]["math_research"]
    assert conf["default_tools_approval_mode"] == "writes"
    assert conf["command"] == sys.executable
    assert "--print-config" not in conf["args"]

    async def smoke() -> None:
        params = StdioServerParameters(
            command=conf["command"], args=conf["args"], cwd=conf["cwd"], env=dict(os.environ)
        )
        async with Client(params, read_timeout_seconds=15) as client:
            names = {t.name for t in (await client.list_tools()).tools}
            assert names == {"project_status", "job_status"}
            status = await client.call_tool("project_status", {})
            assert not status.is_error, status
            assert "## " in status.structured_content["git"]
            assert (await client.call_tool("job_status", {})).structured_content == {
                "status": "idle"
            }
        args = [
            "-I",
            str(SERVER),
            "--git",
            git,
            "--oma",
            str(ROOT),
            "--owner",
            "example",
            "--model",
            "example-model",
            "--state-dir",
            str(tmp_path),
            "--allow-build",
            "--allow-desk",
        ]
        async with Client(
            StdioServerParameters(command=sys.executable, args=args, env=dict(os.environ)),
            read_timeout_seconds=15,
        ) as client:
            tools = {t.name: t for t in (await client.list_tools()).tools}
            assert "lts_publish" not in tools and "job_cancel" in tools
            annotations = tools["lts_acquire"].annotations
            assert annotations and annotations.read_only_hint is False
            bad = await client.call_tool(
                "lts_acquire", {"ticket": "stale", "literature": "x", "route": "x"}
            )
            assert bad.is_error
            assert not (await client.call_tool("lts_status", {})).is_error

    asyncio.run(smoke())
