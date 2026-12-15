import subprocess
import sys
import time
from pathlib import Path

import pytest
from research_mcp.jobs import Report, Runner, _attach, environment

FIXTURE = str(Path(__file__).with_name("process_fixture.py"))


def wait(runner: Runner, job: str) -> Report:
    deadline = time.monotonic() + 12
    while time.monotonic() < deadline:
        item = runner.status(job)
        if item["status"] != "running":
            return item
        time.sleep(0.05)
    raise AssertionError("runner did not finish")


@pytest.mark.parametrize("action", ["cancel", "timeout", "close"])
def test_descendants(tmp_path: Path, action: str) -> None:
    runner = Runner()
    job = runner.start(
        "test",
        [sys.executable, FIXTURE, "parent"],
        tmp_path,
        2 if action == "timeout" else 10,
        lambda _: {"wrong": True},
    )["job"]
    try:
        for _ in range(60):
            if (tmp_path / "ready").exists():
                break
            time.sleep(0.025)
        assert (tmp_path / "ready").exists(), runner.status(job)
        with pytest.raises(ValueError, match="Unknown"):
            runner.status("not-owned", cancel=True)
        with pytest.raises(ValueError, match="running"):
            runner.start("second", [sys.executable, FIXTURE, "fail"], tmp_path, 10, lambda _: {})
        if action == "cancel":
            runner.status(job, cancel=True)
        if action == "close":
            runner.close()
        item = wait(runner, job)
        assert item["status"] == ("timed_out" if action == "timeout" else "cancelled")
        assert "wrong" not in item
        time.sleep(2.5)
        assert not (tmp_path / "escaped").exists()
    finally:
        runner.close()


def test_exit_and_output(tmp_path: Path) -> None:
    runner = Runner()
    first = runner.start(
        "test", [sys.executable, FIXTURE, "fail"], tmp_path, 5, lambda _: {"wrong": True}
    )
    result = wait(runner, first["job"])
    assert result["exit_code"] == 17 and result["status"] == "failed" and "wrong" not in result
    key = runner.start(
        "test", [sys.executable, FIXTURE, "verbose"], tmp_path, 5, lambda _: {"ok": True}
    )
    last = wait(runner, key["job"])
    assert last["ok"] and len(last["tail"]) == 4000 and "terminal" in last["tail"]
    assert runner.status(first["job"]) == result


def test_containment_before_command(tmp_path: Path) -> None:
    """Exercise process attachment directly so startup errors identify their exact phase."""
    with subprocess.Popen(
        [
            sys.executable,
            "-I",
            str(Path(FIXTURE).parents[1] / ".research/research_mcp/worker.py"),
            sys.executable,
            FIXTURE,
            "parent",
        ],
        stdin=subprocess.PIPE,
        cwd=tmp_path,
        env=environment(),
        start_new_session=sys.platform != "win32",
    ) as proc:
        try:
            stop = _attach(proc.pid)
            assert proc.poll() is None
            stop()
            proc.wait(timeout=5)
            assert proc.poll() is not None
        finally:
            if proc.poll() is None:
                proc.kill()
    assert not (tmp_path / "ready").exists()
