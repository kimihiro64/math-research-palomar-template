"""Private durable state, serial desk access and bounded fixed-origin requests."""

from __future__ import annotations

import importlib
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from .jobs import Report, environment

GITHUB = "https://api.github.com"
SITE = "https://lefttosolve.com"
WIKI = "https://wiki.lefttosolve.com"
UPSTREAM = "lefttosolve2/open-math-agents"
API = "/repos/" + UPSTREAM
NAME = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9-]{0,38}")
IDENTIFIER = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,179}")
SHA = re.compile("[0-9a-f]{40}")


def require(condition: object, reason: str) -> None:
    if not condition:
        raise ValueError(reason)


def identifier(value: str) -> str:
    require(IDENTIFIER.fullmatch(value) and ".." not in value, "Invalid full problem ID")
    return value


def private_write(path: Path, data: Report) -> None:
    fd, tmp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, allow_nan=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        Path(tmp).unlink(missing_ok=True)


class Store:
    def __init__(self, directory: Path, owner: str):
        require(NAME.fullmatch(owner), "Invalid account")
        self.root = directory
        self.owner = owner
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.path = directory / "research-mcp.json"
        self.lock = threading.Lock()
        self.data: Report = {}

    @contextmanager
    def transaction(self) -> Iterator[Report]:
        """Never operate on a stale lease from a second MCP client."""
        with self.lock, (self.root / "research-mcp.lock").open("a+b") as fp:
            if sys.platform == "win32":
                import msvcrt

                fp.seek(0)
                msvcrt.locking(fp.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(fp, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.data = (
                json.loads(self.path.read_bytes()) if self.path.exists() else {"owner": self.owner}
            )
            require(self.data["owner"] == self.owner, "State belongs to a different account")
            try:
                yield self.data
            finally:
                self.save()

    def save(self) -> None:
        private_write(self.path, self.data)

    def pace(self) -> None:
        """Called under transaction. Also coordinate with the existing Windows math desk."""
        event: Any = None
        mutex: Any = None
        if sys.platform == "win32":
            event = importlib.import_module("win32event")
            mutex = event.CreateMutex(None, False, "Local\\LeftToSolve-" + self.owner + "-request")
            require(
                event.WaitForSingleObject(mutex, 15000) in (0, 128), "Desk pacing lock unavailable"
            )
        try:
            stamp = self.root / "desk-last-request.ticks"
            last = int(stamp.read_text("ascii")) if stamp.exists() else 0
            while True:
                now = time.time_ns() // 100 + 621355968000000000
                require(now >= last, "Desk clock moved backwards")
                wait = 31000000 - (now - last)
                if wait <= 0:
                    break
                time.sleep(wait / 10000000)
            stamp.write_text(str(now), encoding="ascii")
        finally:
            if mutex is not None:
                event.ReleaseMutex(mutex)
                mutex.Close()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args: Any, **kwargs: Any) -> None:
        return None


class ServiceError(ValueError):
    def __init__(self, status: int, message: str = ""):
        self.status = status
        super().__init__(f"Service returned HTTP {status}. {message}")


class Services:
    """No caller-supplied URL, auth header, shell, write target or generic network tool."""

    def __init__(self, store: Store, git: str):
        self.store = store
        self.git = git
        self._token = ""
        self.opener = urllib.request.build_opener(NoRedirect)

    def login(self) -> str:
        if not self._token:
            owner = self.store.owner
            raw = f"protocol=https\nhost=github.com\nusername={owner}\n\n"
            env = environment()
            env["PATH"] = str(Path(self.git).parent) + os.pathsep + env.get("PATH", "")
            result = subprocess.run(
                [self.git, "credential", "fill"],
                input=raw,
                capture_output=True,
                text=True,
                env=env,
                cwd=self.store.root,
                timeout=12,
                check=False,
            )
            creds = dict(line.split("=", 1) for line in result.stdout.splitlines() if "=" in line)
            require(
                result.returncode == 0 and creds.get("password"), "Saved GitHub account unavailable"
            )
            self._token = creds["password"]
        user = self.gh("/user")
        if user["login"].lower() != self.store.owner.lower():
            self._token = ""
            raise ValueError("Authenticated account mismatch")
        return str(user["login"])

    def gh(
        self,
        path: str,
        *,
        query: Report | None = None,
        body: Report | None = None,
        missing: bool = False,
        method: str = "GET",
    ) -> Any:
        require(self._token, "Confirm GitHub identity first")
        try:
            return self.request(
                GITHUB,
                path,
                query,
                body,
                method=method,
                headers={"Authorization": "Bearer " + self._token},
            )
        except ServiceError as e:
            if e.status == 404 and missing:
                return None
            raise

    def request(
        self,
        origin: str,
        path: str,
        query: Report | None = None,
        body: Report | str | None = None,
        *,
        method: str = "GET",
        headers: dict[str, str] | None = None,
        text: bool = False,
    ) -> Any:
        require(
            origin in (GITHUB, SITE, WIKI) and path.startswith("/") and not path.startswith("//"),
            "Unsupported service",
        )
        url = origin + path + ("?" + urllib.parse.urlencode(query) if query else "")
        info = {"User-Agent": "math-research-template/1", **(headers or {})}
        data = None
        if body is not None:
            if isinstance(body, str):
                info["Content-Type"] = "text/plain; charset=utf-8"
                data = body.encode()
            else:
                info["Content-Type"] = "application/json"
                data = json.dumps(body, allow_nan=False).encode()
            if method == "GET":
                method = "POST"
        req = urllib.request.Request(url, data=data, headers=info, method=method)
        state = self.store.data
        key = "github" if origin == GITHUB else "desk"
        require(time.time() >= state.get(key + "_retry", 0), f"Respect the {key} cooldown")
        if key == "desk":
            self.store.pace()
        try:
            with self.opener.open(req, timeout=18) as response:
                raw = response.read(4_000_001)
            require(len(raw) <= 4_000_000, "Incomplete service response: size limit")
            if not raw:
                return {}
            return raw.decode("utf-8") if text else json.loads(raw)
        except urllib.error.HTTPError as exc:
            if exc.code in (403, 429):
                retry = exc.headers.get("Retry-After", "")
                reset = exc.headers.get("X-RateLimit-Reset", "")
                until = time.time() + (int(retry) if retry.isdigit() else 90)
                if reset.isdigit() and exc.headers.get("X-RateLimit-Remaining") == "0":
                    until = max(until, int(reset) + 1)
                state[key + "_retry"] = until
            raise ServiceError(exc.code, f"{key} {path.split('?')[0]}") from None
        except (OSError, ValueError) as exc:
            raise ValueError(f"{key} transport or decoding failed ({type(exc).__name__})") from None
