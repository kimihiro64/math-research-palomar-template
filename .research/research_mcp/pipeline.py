"""Read-only handoff for a supervised, resumable sequence of math assignments."""

from __future__ import annotations

import json
import time

from .desk import Desk
from .jobs import Report, Runner
from .services import require


def assignment(desk: Desk, part: str, offset: int) -> Report:
    """Resume without exposing the private receipt, full lease or unsent payload."""
    task = desk.active(working=False)
    values = {
        "skeleton": task.get("skeleton"),
        "notes": task.get("team_notes"),
        "board": task.get("board"),
        "dead_ends": task.get("dead_ends"),
        "plan": {key: task.get(key) for key in ("role_task", "literature", "route")},
    }
    require(part in values, "Unknown assignment view")
    value = values[part]
    data = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    data = data.replace(task["lease"], "[redacted]")
    require(0 <= offset <= len(data), "Invalid page offset")
    end = offset + 5000
    return {
        "problem": task["problem"],
        "file": task["screen"]["path"],
        "status": task["status"],
        "part": part,
        "data": data[offset:end],
        "next": end if end < len(data) else None,
    }


def next_step(desk: Desk, runner: Runner) -> Report:
    """Give one recommendation. Never claim, renew, send a note, or publish on a timer."""
    status = desk.status()
    job = runner.status()
    task = status["active"]
    busy = job["status"] == "running"
    if status["unresolved_acquisition"]:
        action = "Verify the uncertain acquisition with the desk before lts_review"
    elif not task:
        if (desk.store.root / "current.json").exists():
            action = "Inspect the existing desk assignment before using this client"
        elif busy:
            action = "job_status"
        else:
            action = "lts_queue"
    elif task["status"] in ("hold", "stopped"):
        action = "Stop proof work and reconcile the lease with the desk"
    elif task["beat_due_in_seconds"] <= 60:
        action = "lts_beat"
    elif task["status"] == "review":
        action = "Read lts_assignment notes and role before lts_review"
    elif pending := task.get("pending"):
        action = (
            "lts_recover_pr"
            if pending["operation"] == "publish"
            else "Verify the previous write externally before lts_review"
        )
    elif task.get("recorded") == "finish":
        action = "lts_release"
    elif task.get("pr"):
        action = "lts_record finish"
    elif task.get("role") == "lead" and not task.get("plan"):
        action = "lts_note PLAN"
    elif not task.get("recorded"):
        action = "lts_record start"
    elif busy:
        action = "job_status"
    elif task.get("checked"):
        action = "Review the proof and lts_preview before any authorized publication"
    else:
        action = "Continue the authorized assignment and run lts_check when ready"
    return {
        "next": action,
        "active": task,
        "running_job": job.get("job") if busy else None,
        "cooldowns": {
            k: v for k, v in status.items() if k.endswith("_retry") and v and v > time.time()
        },
    }
