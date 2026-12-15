"""Optional read-only MCP smoke test. Uses the caller's noninteractive GitHub account."""

import argparse
import asyncio
import os
import sys
from pathlib import Path

from mcp import Client
from mcp.client.stdio import StdioServerParameters


async def run() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--server",
        type=Path,
        default=Path(__file__).resolve().parents[1] / ".research/research_mcp/server.py",
    )
    parser.add_argument("--git", required=True)
    parser.add_argument("--github-auth", choices=("git", "gh", "env", "client"), default="git")
    parser.add_argument("--token-env", default="GITHUB_TOKEN")
    parser.add_argument("--profile-id", type=int, default=0)
    parser.add_argument("--github", required=True)
    parser.add_argument("--oma", required=True)
    parser.add_argument("--state-dir", required=True)
    parser.add_argument("--screen", default="")
    parser.add_argument("--kind", choices=("open", "step", "known", "warmup"), default="known")
    args = parser.parse_args()
    params = StdioServerParameters(
        command=sys.executable,
        args=[
            "-I",
            str(args.server),
            "--read-only",
            "--git",
            args.git,
            "--github-auth",
            args.github_auth,
            "--token-env",
            args.token_env,
            "--github",
            args.github,
            "--oma",
            args.oma,
            "--state-dir",
            args.state_dir,
        ],
        env=dict(os.environ),
    )
    async with Client(params, read_timeout_seconds=180) as client:
        tools = (await client.list_tools()).tools
        assert all(t.annotations and t.annotations.read_only_hint for t in tools)
        print("Read-only tools", sorted(t.name for t in tools), flush=True)

        async def check(name: str, **kw: str | int) -> None:
            r = await client.call_tool(name, kw)
            if r.is_error:
                raise RuntimeError(str(r.content)[:220])
            d = r.structured_content
            if name == "github_status":
                print(name, d["repository"], d["head"], flush=True)
            elif name == "lts_status":
                print(name, "active", bool(d["active"]), flush=True)
                if d["active"] or d["unresolved_acquisition"]:
                    raise RuntimeError("Resume the existing attempt")
            elif name == "lts_queue":
                print(name, "clear", d["clear"], flush=True)
                if not d["clear"]:
                    raise RuntimeError("Check the rejection queue")
            elif name == "lts_scan":
                print(
                    name, len(d["candidates"]), [p["id"] for p in d["candidates"][:3]], flush=True
                )
            elif name == "lts_screen":
                print(name, d["problem"], d["main"], flush=True)
            else:
                print(name, sorted(d), flush=True)

        await check("project_status")
        await check("github_connect", profile_id=args.profile_id)
        await check("github_status")
        await check("lts_status")
        await check("lts_queue")
        if args.screen:
            await check("lts_screen", problem=args.screen, kind=args.kind)
        else:
            await check("lts_scan", kind=args.kind)


if __name__ == "__main__":
    asyncio.run(run())
