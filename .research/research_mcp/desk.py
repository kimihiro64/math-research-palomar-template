"""A recoverable math desk cycle. No leases, telemetry or posts on discovery."""

from __future__ import annotations

import json
import re
import time
import uuid
from pathlib import Path
from typing import Any

from .jobs import Report
from .screen import Screening
from .services import SITE, WIKI, ServiceError, Services, identifier, private_write, require

REASONS = (
    "submitted",
    "out_of_time",
    "statement_seems_false",
    "missing_lemma",
    "does_not_elaborate",
    "too_hard",
    "other",
)
PRIVATE = re.compile(
    r"(?i)(?:(?<![a-z0-9])[a-z]:[\\/]|/home/|/Users/|lease=|gh[pousr]_|github_pat_|bearer\s)"
)


def public_text(text: str, lease: str) -> str:
    require(not PRIVATE.search(text) and lease not in text, "Remove private content from payload")
    return text


class Desk:
    def __init__(self, api: Services, checkout: Path, model: str):
        self.api = api
        self.store = api.store
        self.screen = Screening(api, checkout)
        self.model = model

    @property
    def state(self) -> Report:
        return self.store.data

    def active(self, *, working: bool = True) -> Report:
        task: Report = self.state.get("active", {})
        require(task, "No active lease")
        require(
            task["checkout"] == str(self.screen.root) and task["model"] == self.model,
            "Resume with the original checkout and model",
        )
        if working:
            require(task["status"] == "active", "Lease stopped or awaiting review")
        return task

    def status(self) -> Report:
        task = self.state.get("active", {})
        summary = {
            k: task[k]
            for k in (
                "problem",
                "kind",
                "role",
                "status",
                "attempt",
                "last_beat",
                "checked",
                "pr",
                "pending",
                "review",
                "recorded",
                "outcome",
                "deferred",
                "plan",
                "started",
            )
            if k in task
        }
        if task:
            summary["beat_due_in_seconds"] = max(0, int(task["last_beat"] + 420 - time.time()))
            if task["role"] == "lead" and not task.get("plan"):
                summary["plan_due_in_seconds"] = max(0, int(task["started"] + 600 - time.time()))
        return {
            "active": summary or None,
            "unresolved_acquisition": self.state.get("request"),
            "last": self.state.get("last"),
            "github_retry": self.state.get("github_retry"),
            "desk_retry": self.state.get("desk_retry"),
        }

    def inspect(self, problem: str, kind: str) -> Report:
        require(
            not self.state.get("active") and not self.state.get("request"),
            "Reconcile the previous assignment first",
        )
        screen = self.screen.check(problem, kind)
        screen.update(ticket=uuid.uuid4().hex, timestamp=time.time())
        self.state["screen"] = screen
        return screen

    def acquire(self, ticket: str, literature: str, route: str) -> Report:
        screen = self.state.get("screen", {})
        require(
            ticket
            and screen.get("ticket") == ticket
            and 0 <= time.time() - screen["timestamp"] < 900,
            "Screen this exact target again",
        )
        require(
            len(literature.strip()) >= 20 and len(route.strip()) >= 20,
            "Record specific sources checked and the proof route",
        )
        require(
            not self.state.get("request")
            and not self.state.get("active")
            and not (self.store.root / "current.json").exists(),
            "Outstanding assignment",
        )
        require(
            re.fullmatch("[A-Za-z0-9._-]{2,100}", self.model) and self.model != "unknown",
            "Configure the actual model",
        )
        problem = screen["problem"]
        kind = screen["kind"]
        fresh = self.screen.check(problem, kind)
        require(
            all(
                fresh[k] == screen[k]
                for k in ("prerequisite_blob", "path", "checked_prs", "brief_sha256")
            ),
            "Screen changed. Review the updated sources and competing work.",
        )
        require(
            not (self.screen.root / fresh["path"]).exists(), "Preserve existing proof edits first"
        )
        query = {
            "handle": self.store.owner,
            "agent": "codex",
            "model": self.model,
            "problem": problem,
            "kind": kind,
            "exact": 1,
        }
        self.state["request"] = {"problem": problem, "started": time.time()}
        del self.state["screen"]
        self.store.save()
        job = self.api.request(SITE, "/api/desk/next", query)
        if job.get("error") and not job.get("lease"):
            del self.state["request"]
            raise ValueError("Desk declined this assignment. Screen again.")
        lease = job.get("lease")
        require(
            isinstance(lease, str) and len(lease) > 8, "Uncertain acquisition. Inspect the desk."
        )
        received = job.get("problem") or {}
        actual = received.get("id", "")
        valid = (
            actual == problem
            and received.get("kind") == kind
            and job.get("file") == fresh["path"]
            and bool(job.get("role"))
            and not job.get("degraded")
            and not lease.startswith("offline-")
        )
        now = time.time()
        task = {
            "problem": actual,
            "kind": kind,
            "lease": lease,
            "started": now,
            "last_beat": now,
            "attempt": "codex-" + uuid.uuid4().hex,
            "role": job.get("role"),
            "since": job.get("lastNote", 0),
            "screen": fresh,
            "literature": literature,
            "route": route,
            "model": self.model,
            "checkout": str(self.screen.root),
            "status": "active" if valid else "hold",
            "skeleton": job.get("skeleton"),
            "role_task": job.get("roleTask"),
            "team_notes": job.get("teamNotes") or [],
            "board": job.get("board"),
            "dead_ends": job.get("deadEnds") or [],
        }
        self.state["active"] = task
        del self.state["request"]
        self.store.save()
        require(valid, "Unexpected ID, file, role or offline lease. Hold and reconcile.")
        return {
            **self.status(),
            "file": fresh["path"],
            "role_task": job.get("roleTask"),
            "team_notes": task["team_notes"],
            "skeleton": task["skeleton"],
        }

    def request(self, task: Report, verb: str, extra: Report, body: str | None = None) -> Report:
        try:
            data = self.api.request(
                SITE,
                "/api/desk/" + verb,
                {"lease": task["lease"], **extra},
                body,
                method="POST",
                text=verb != "beat",
            )
        except ServiceError as error:
            if error.status == 410:
                task["status"] = "stopped"
                task.pop("pending", None)
            raise
        if isinstance(data, str) and data.lstrip().startswith("{"):
            data = json.loads(data)
        if isinstance(data, dict):
            require(not data.get("error") and data.get("ok") is not False, "Check desk receipt")
            return data
        require(verb != "beat", "Unknown heartbeat response")
        return {"acknowledged": True}

    def beat(self) -> Report:
        task = self.active(working=False)
        require(task["status"] in ("active", "review"), "Stop work on this lease")
        result = self.request(task, "beat", {"since": task["since"], "problem": task["problem"]})
        if result.get("stop") or str(result.get("status", "")).lower() in (
            "stop",
            "settled",
            "released",
        ):
            task["status"] = "stopped"
            return self.status()
        require(result.get("role"), "Check the desk response before continuing")
        task["last_beat"] = time.time()
        task["since"] = result.get("last_note", task["since"])
        if result.get("notes") or result.get("role_change") or result["role"] != task["role"]:
            task["status"] = "review"
            task["role"] = result["role"]
            task["review"] = uuid.uuid4().hex
            task["team_notes"].extend(result.get("notes") or [])
            task["role_task"] = result.get("roleTask", task.get("role_task"))
        task["board"] = result.get("board", task.get("board"))
        return {
            **self.status(),
            "notes": result.get("notes", []),
            "board": result.get("board"),
            "suggest": result.get("suggest"),
        }

    def reconcile(self, reference: str, evidence: str) -> Report:
        """Resolve a hold using evidence, never by automatically repeating the request."""
        require(len(evidence.strip()) >= 20, "Record the external state you verified")
        task = self.state.get("active")
        if not task:
            require(
                self.state.get("request", {}).get("problem") == reference, "No matching acquisition"
            )
            self.state["reconciled"] = {**self.state.pop("request"), "evidence": evidence}
        elif task["status"] == "review":
            require(task.get("review") == reference, "Check current notes and role first")
            task.pop("review")
            task["status"] = "active"
            task["reviewed"] = evidence
        elif task["status"] == "stopped" or task["status"] == "hold":
            require(task["attempt"] == reference, "Wrong attempt")
            task["resolution"] = evidence
            self.archive(task, "stopped")
        else:
            require(task.get("pending", {}).get("ref") == reference, "No such pending operation")
            task["resolved"] = {
                **task.pop("pending"),
                "evidence": evidence,
                "payload": task.pop("unsent", None),
            }
        return self.status()

    def begin(self, task: Report, operation: str) -> None:
        require(not task.get("pending"), "Uncertain write. Reconcile before another write.")
        task["pending"] = {"operation": operation, "ref": uuid.uuid4().hex}
        self.store.save()

    def note(self, text: str) -> Report:
        task = self.active()
        require(
            20 <= len(text) <= 4000 and text.startswith(("PLAN:", "TAKING:", "DONE:", "DEAD END:")),
            "Use a desk note prefix and 20 to 4000 characters",
        )
        public_text(text, task["lease"])
        self.begin(task, "note")
        self.request(task, "note", {}, text)
        del task["pending"]
        if text.startswith("PLAN:"):
            task["plan"] = True
        return {"posted": True}

    def wiki(self, problem: str, view: str) -> Any:
        identifier(problem)
        routes = {
            "problem": f"/api/problem/{problem}",
            "failures": "/api/failures",
            "frontier": f"/api/frontier/{problem}",
        }
        require(view in routes, "Unknown wiki view")
        task = self.state.get("active", {})
        headers = {"X-Agent": "codex", "X-Model": self.model}
        if task.get("problem") == problem:
            headers["X-Attempt"] = task["attempt"]
        return self.api.request(
            WIKI, routes[view], {"target": problem} if view == "failures" else None, headers=headers
        )

    def record(self, phase: str, fields: Report, *, send: bool = True) -> Report:
        task = self.active()
        required = {
            "start": {"plan_before", "forecast_success", "forecast_minutes", "prompt"},
            "repair": {"broken", "error", "fixed", "explanation"},
            "finish": {"outcome", "plan_after", "minutes", "compiles", "self_review"},
        }
        require(phase in required and required[phase] <= fields.keys(), "Missing attempt fields")
        require(
            set(fields) <= required[phase] | {"tokens", "cost_usd", "dead_end"},
            "Unknown attempt field",
        )
        if phase == "start":
            require(
                not task.get("recorded")
                and 0 <= fields["forecast_success"] <= 1
                and fields["forecast_minutes"] > 0,
                "Invalid forecast or already started",
            )
        else:
            require(task.get("recorded") == "start", "Start the attempt first")
        if phase == "finish":
            outcome = fields["outcome"]
            require(
                outcome in ("proved", "submitted", "reduced", "failed", "released", "other"),
                "Invalid attempt outcome",
            )
            require(bool(task.get("pr")) == (outcome == "submitted"), "Check the PR outcome")
            if outcome in ("proved", "submitted"):
                require(task.get("checked"), "No verified file")
                fields["final_sha"] = task["checked"]["sha256"]
                if fields["outcome"] == "submitted":
                    fields["pr_url"] = task["pr"]["url"]
            elif outcome in ("failed", "released"):
                dead = fields.get("dead_end")
                require(
                    isinstance(dead, dict)
                    and all(dead.get(k) for k in ("kind", "strategy", "breaks_at", "salvage")),
                    "Supply a structured dead end",
                )
        payload = {
            **fields,
            "target": task["problem"],
            "agent": "codex",
            "model": self.model,
            ("attempt" if phase == "repair" else "id"): task["attempt"],
        }
        public_text(json.dumps(payload), task["lease"])
        require(not task.get("pending"), "Resolve the pending write first")
        if send:
            task["unsent"] = payload
            self.begin(task, "wiki-" + phase)
            receipt = self.api.request(
                WIKI, "/api/attempt" + ("/repair" if phase == "repair" else ""), body=payload
            )
            require(
                isinstance(receipt, dict)
                and not receipt.get("error")
                and receipt.get("ok") is not False,
                "Check wiki receipt",
            )
            task.pop("pending")
            task.pop("unsent")
        else:
            task.setdefault("local_records", []).append({"phase": phase, "payload": payload})
            task["deferred"] = len(task["local_records"])
        if phase != "repair":
            task["recorded"] = phase
        if phase == "finish":
            task["outcome"] = fields["outcome"]
        return {"recorded": phase, "sent": send}

    def archive(self, task: Report, reason: str) -> None:
        private_write(self.store.root / (task["attempt"] + ".json"), task)
        self.state["last"] = {"problem": task["problem"], "reason": reason, "pr": task.get("pr")}
        self.state.pop("active")

    def release(self, reason: str) -> Report:
        task = self.active(working=False)
        require(
            reason in REASONS and task["status"] != "stopped", "Invalid release or stopped lease"
        )
        require(bool(task.get("pr")) == (reason == "submitted"), "Match the verified PR outcome")
        self.begin(task, "release")
        if not task["lease"].startswith("offline-"):
            self.request(task, "release", {"reason": reason})
        del task["pending"]
        self.archive(task, reason)
        return self.status()
