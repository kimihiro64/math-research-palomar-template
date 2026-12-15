"""One supervised child tree per server. Never accept a command from an MCP caller."""

from __future__ import annotations

import importlib
import os
import signal
import subprocess
import sys
import threading
import time
import uuid
from collections.abc import Callable
from contextlib import suppress
from pathlib import Path
from typing import Any

Report = dict[str, Any]


def environment() -> dict[str, str]:
    """Avoid forwarding tokens, Git overrides, Python paths or project hooks to a compiler."""
    keys = (
        "PATH",
        "HOME",
        "USERPROFILE",
        "TMPDIR",
        "TMP",
        "TEMP",
        "SYSTEMROOT",
        "WINDIR",
        "LOCALAPPDATA",
        "APPDATA",
        "PROGRAMFILES",
        "COMSPEC",
        "LANG",
        "LC_ALL",
    )
    return {
        **{k: os.environ[k] for k in keys if k in os.environ},
        "PYTHONUTF8": "1",
        "PYTHONIOENCODING": "utf-8",
        "LEAN_NUM_THREADS": "1",
        "GIT_TERMINAL_PROMPT": "0",
        "GCM_INTERACTIVE": "never",
    }


def executable(name: str) -> Path:
    path = Path(name)
    if not path.is_absolute() or not path.is_file():
        raise ValueError("An absolute path to an installed executable is required")
    return path.resolve(strict=True)


def _attach(pid: int) -> Callable[[], None]:
    """Own precisely the new process tree, including children outliving the leader."""
    if sys.platform != "win32":

        def terminate_group() -> None:
            with suppress(ProcessLookupError):
                os.killpg(pid, signal.SIGKILL)

        return terminate_group

    api = importlib.import_module("win32api")
    job = importlib.import_module("win32job")
    handle = job.CreateJobObject(None, "Local\\math-research-" + uuid.uuid4().hex)
    info = job.QueryInformationJobObject(handle, job.JobObjectExtendedLimitInformation)
    info["BasicLimitInformation"]["LimitFlags"] |= job.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    job.SetInformationJobObject(handle, job.JobObjectExtendedLimitInformation, info)
    proc = api.OpenProcess(0x0101, False, pid)  # SET_QUOTA | TERMINATE
    try:
        job.AssignProcessToJobObject(handle, proc)
    finally:
        proc.Close()

    def close_job() -> None:
        handle.Close()

    return close_job


class Runner:
    """A bounded, pollable job with explicit completion and cancellation receipts."""

    def __init__(self) -> None:
        self.lock = threading.RLock()
        self.cancelled = threading.Event()
        self.current: Report = {}
        self.history: dict[str, Report] = {}
        self.thread: threading.Thread | None = None

    def start(
        self,
        kind: str,
        argv: list[str],
        root: Path,
        timeout: int,
        done: Callable[[str], Report],
        env: dict[str, str] | None = None,
    ) -> Report:
        if not 1 <= timeout <= 3600:
            raise ValueError("Timeout must be between 1 and 3600 seconds")
        executable(argv[0])
        with self.lock:
            if self.thread and self.thread.is_alive():
                raise ValueError("Another job is running. Poll it before starting another.")
            self.cancelled.clear()
            key = uuid.uuid4().hex
            self.current = {"job": key, "kind": kind, "status": "running", "timeout": timeout}
            self.history[key] = self.current
            if len(self.history) > 32:
                del self.history[next(iter(self.history))]
            self.thread = threading.Thread(
                target=self._run,
                args=(argv, root, timeout, done, env or environment()),
                daemon=True,
            )
            self.thread.start()
            return self.current.copy()

    def _run(
        self,
        argv: list[str],
        root: Path,
        timeout: int,
        done: Callable[[str], Report],
        env: dict[str, str],
    ) -> None:
        start = time.monotonic()
        tail = bytearray()
        result: Report = {"status": "failed"}
        try:
            # On Windows, a gate keeps the real command from starting before Job assignment.
            gated = sys.platform == "win32"
            cmd = (
                [sys.executable, "-I", str(Path(__file__).with_name("worker.py")), *argv]
                if gated
                else argv
            )
            with subprocess.Popen(
                cmd,
                cwd=root,
                env=env,
                shell=False,
                start_new_session=not gated,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                stdin=subprocess.PIPE if gated else subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
            ) as proc:
                try:
                    stop = _attach(proc.pid)
                except Exception:
                    proc.kill()
                    raise
                assert proc.stdout
                stream = proc.stdout

                def drain() -> None:
                    while chunk := stream.read(8192):
                        tail.extend(chunk)
                        del tail[:-16384]

                reader = threading.Thread(target=drain, daemon=True)
                try:
                    reader.start()
                    if proc.stdin:
                        proc.stdin.write(b"go\n")
                        proc.stdin.close()
                    with self.lock:
                        self.current.update(pid=proc.pid, started=time.time())
                    while proc.poll() is None:
                        if self.cancelled.wait(0.05):
                            result["status"] = "cancelled"
                            break
                        if time.monotonic() - start >= timeout:
                            result["status"] = "timed_out"
                            break
                finally:
                    stop()
                result["exit_code"] = proc.wait(timeout=5)
                reader.join(timeout=5)
                if reader.is_alive():
                    raise RuntimeError("output reader did not finish")
                if not proc.returncode and result["status"] == "failed":
                    result.update(done(self.current["job"]))
                    result["status"] = "succeeded"
        except Exception as error:
            result.update(status="failed", failure=type(error).__name__)
        finally:
            with self.lock:
                self.current.update(
                    **result,
                    elapsed=round(time.monotonic() - start, 3),
                    tail=tail.decode("utf-8", "replace")[-4000:],
                )

    def status(self, job: str = "", cancel: bool = False) -> Report:
        with self.lock:
            if job and job not in self.history:
                raise ValueError("Unknown job for this server")
            item = self.history[job] if job else self.current
            if cancel:
                if not job or item is not self.current or item.get("status") != "running":
                    raise ValueError("Specify the active job ID")
                self.cancelled.set()
            return item.copy() or {"status": "idle"}

    def close(self) -> None:
        self.cancelled.set()
        if self.thread:
            self.thread.join(timeout=12)
