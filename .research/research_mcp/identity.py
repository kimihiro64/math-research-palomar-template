"""Resolve a selected GitHub identity without asking the model for credentials."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from .jobs import environment, executable


def local_token(provider: str, git: str, variable: str, owner: str = "") -> str:
    """Use only the requested provider. Never return a token to the MCP client."""
    if provider == "env":
        token = os.environ.get(variable, "").strip()
        if not token:
            raise ValueError("Selected token environment variable is unavailable")
        return token
    env = environment()
    if provider == "gh":
        binary = str(executable(shutil.which("gh") or ""))
        command = [binary, "auth", "token", "--hostname", "github.com"]
        payload = ""
        for key in ("GH_CONFIG_DIR", "XDG_CONFIG_HOME"):
            if key in os.environ:
                env[key] = os.environ[key]
        env["GH_PROMPT_DISABLED"] = "1"
    elif provider == "git":
        command = [git, "credential", "fill"]
        payload = "protocol=https\nhost=github.com\n"
        if owner:
            payload += f"username={owner}\n"
        payload += "\n"
        env["PATH"] = str(Path(git).parent) + os.pathsep + env.get("PATH", "")
    else:
        raise ValueError("Unknown GitHub credential provider")
    result = subprocess.run(
        command,
        input=payload,
        capture_output=True,
        text=True,
        env=env,
        cwd=Path.home(),
        timeout=12,
        check=False,
    )
    if result.returncode:
        raise ValueError("Selected GitHub credential provider failed")
    if provider == "gh":
        token = result.stdout.strip()
    else:
        token = next(
            (line[9:] for line in result.stdout.splitlines() if line.startswith("password=")), ""
        )
    if not token:
        raise ValueError("No noninteractive GitHub credential available")
    return token
