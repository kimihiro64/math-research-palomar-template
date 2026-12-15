"""Runtime integration with an isolated, proof-free two-module project."""

from __future__ import annotations

import asyncio
import os
import shutil
import subprocess
from pathlib import Path

import pytest
from mcp import Client
from research_mcp import server
from research_mcp.builds import lean_build
from research_mcp.jobs import Runner


def test_missing_config_fails_closed(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="publishing|Publishing|Desk"):
        server.options(["--allow-publish"])
    with pytest.raises(ValueError, match="module name"):
        lean_build(Runner(), tmp_path, "", "", [], "../outside", 5)


@pytest.mark.skipif("MCP_TEST_LEAN" not in os.environ, reason="optional real Lean compiler")
def test_compile_and_consume(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    git = shutil.which("git")
    assert git
    lean = os.environ["MCP_TEST_LEAN"]
    pin = os.environ["MCP_TEST_PIN"]
    root = tmp_path / "project"
    root.mkdir()
    (root / "lean-toolchain").write_text(pin + "\n", encoding="ascii")
    modules = {
        "Input": "import Init\n\ndef sampleValue : Nat := 4\n",
        "Consumer": "import Input\n\ndef secondValue : Nat := sampleValue\n",
    }
    for name, text in modules.items():
        assert text.isascii() and "!=" not in text and "import Mathlib" not in text
        path = root / (name + ".lean")
        path.write_text(text, encoding="ascii")
        assert path.read_bytes().isascii()
    subprocess.run([git, "init", "--initial-branch=main"], cwd=root, check=True)
    subprocess.run(
        [git, "add", "--", "lean-toolchain", "Input.lean", "Consumer.lean"], cwd=root, check=True
    )
    monkeypatch.setattr(server, "ROOT", root)
    args = server.options(["--lean", lean, "--allow-build", "--state-dir", str(tmp_path / "state")])
    runner = Runner()

    async def exercise() -> None:
        async with Client(server.create(args, runner)) as client:
            for module in modules:
                start = await client.call_tool(
                    "lean_build_module", {"module": module, "timeout": 30}
                )
                assert not start.is_error, start
                job = start.structured_content["job"]
                for _ in range(350):
                    result = await client.call_tool("job_status", {"job": job})
                    assert not result.is_error, result
                    info = result.structured_content
                    if info["status"] != "running":
                        break
                    await asyncio.sleep(0.1)
                assert info["status"] == "succeeded" and info["exit_code"] == 0, info
                assert (root / info["artifact"]).is_file()
                assert info["version"] == pin.split(":v")[1]
            bad = await client.call_tool("lean_build_module", {"module": "Missing"})
            assert bad.is_error

    try:
        asyncio.run(exercise())
    finally:
        runner.close()
