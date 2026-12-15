"""Account selection belongs to the user's GitHub connection."""

import asyncio
import json
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any

import pytest
from mcp import Client
from research_mcp.identity import local_token
from research_mcp.jobs import Runner
from research_mcp.server import ROOT, config, create, options
from research_mcp.services import GITHUB, Services, Store


@pytest.mark.parametrize("provider", ["git", "gh"])
def test_local_provider(provider: str, monkeypatch: pytest.MonkeyPatch) -> None:
    git = shutil.which("git")
    assert git
    monkeypatch.setattr(shutil, "which", lambda _: sys.executable)

    def mock(command: list[str], **kwargs: Any) -> subprocess.CompletedProcess[str]:
        assert kwargs["env"]["GIT_TERMINAL_PROMPT"] == "0"
        assert "username=" not in kwargs["input"]
        if provider == "gh":
            assert command[1:] == ["auth", "token", "--hostname", "github.com"]
            value = "example-value\n"
        else:
            assert command == [git, "credential", "fill"]
            value = "password=example-value\n"
        return subprocess.CompletedProcess(command, 0, value)

    monkeypatch.setattr(subprocess, "run", mock)
    assert local_token(provider, git, "") == "example-value"


@pytest.mark.parametrize("provider", ["env", "client"])
def test_connect(provider: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    git = shutil.which("git")
    assert git
    token = "example-private-value"
    monkeypatch.setenv("MY_GH_SECRET", token)
    argv = [
        "--print-config",
        "--github-auth",
        provider,
        "--token-env",
        "MY_GH_SECRET",
        "--oma",
        str(ROOT),
        "--read-only",
        "--state-dir",
        str(tmp_path),
    ]
    rendered = config(argv, git)
    assert token not in rendered and "--owner" not in rendered
    conf = tomllib.loads(rendered)["mcp_servers"]["math_research"]
    assert conf.get("env_vars") == (["MY_GH_SECRET"] if provider == "env" else None)
    requests: list[str] = []

    def request(self: Services, origin: str, path: str, *args: Any, **kwargs: Any) -> Any:
        assert origin == GITHUB
        if provider == "client":
            assert path == "/user/42" and not kwargs["headers"]
        else:
            assert path == "/user" and kwargs["headers"]["Authorization"] == "Bearer " + token
        requests.append(path)
        return {"id": 42, "login": "example"}

    monkeypatch.setattr(Services, "request", request)

    async def check() -> None:
        async with Client(create(options(conf["args"][2:]), Runner())) as client:
            values = {"profile_id": 42} if provider == "client" else {}
            result = await client.call_tool("github_connect", values)
            assert not result.is_error and result.structured_content["account"] == "example"
            assert token not in str(result)
            assert (await client.call_tool("github_connect", {"profile_id": 143})).is_error
            assert not (await client.call_tool("lts_status", {})).is_error

    asyncio.run(check())
    assert len(requests) == 1
    assert json.loads((tmp_path / "research-mcp.json").read_text()) == {"owner": "example"}


def test_client_cannot_mutate_github(tmp_path: Path) -> None:
    api = Services(Store(tmp_path, "example"), "unused")
    api.profile_id = 42
    with pytest.raises(ValueError, match="client"):
        api.gh("/repos/example/example/pulls", body={"title": "blocked"})
