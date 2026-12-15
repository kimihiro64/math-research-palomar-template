"""Publish one checked proof on a dedicated owner-fork branch and reconcile uncertain writes."""

from __future__ import annotations

import base64
import re
import time

from .builds import proof_bytes
from .desk import Desk
from .jobs import Report
from .screen import blob, digest
from .services import API, SHA, SITE, UPSTREAM, require


class Publication:
    def __init__(self, desk: Desk):
        self.desk = desk
        self.api = desk.api
        self.owner = desk.store.owner
        self.fork = f"/repos/{self.owner}/open-math-agents"

    def verify_fork(self) -> None:
        self.api.login()
        data = self.api.gh(self.fork)
        require(
            data["fork"]
            and data["owner"]["login"] == self.owner
            and data["parent"]["full_name"] == UPSTREAM
            and (self.api.delegated or data["permissions"]["push"]),
            "Use an existing writable owner fork of open-math-agents",
        )

    def candidate(self, task: Report) -> bytes:
        require(
            task.get("checked")
            and task.get("recorded") == "start"
            and not task.get("pending")
            and not task.get("pr"),
            "Expected an open checked attempt",
        )
        require(0 <= time.time() - task["last_beat"] < 420, "Renew this lease first")
        raw = proof_bytes(self.desk, task)
        require(
            digest(raw) == task["checked"]["sha256"] and blob(raw) == task["checked"]["blob"],
            "File changed. Run the official checker again.",
        )
        return raw

    def preview(self) -> Report:
        task = self.desk.active()
        raw = self.candidate(task)
        self.verify_fork()
        fresh = self.desk.screen.check(task["problem"], task["kind"], held=True)
        require(
            fresh["prerequisite_blob"] == task["checked"]["prerequisite_blob"],
            "Prerequisite changed. Review and replay first.",
        )
        branch = "oma/proof-" + task["attempt"]
        notes = sorted({int(n) for n in re.findall(rb"(?i)--\s*uses note #([0-9]+)", raw)})
        summary = {
            "problem": task["problem"],
            "path": fresh["path"],
            "base": fresh["main"],
            "branch": branch,
            "sha256": digest(raw),
            "blob": blob(raw),
            "uses": notes,
            "fork": self.fork.removeprefix("/repos/"),
            "upstream": UPSTREAM,
            "model": task["model"],
            "agent": "codex",
            "created": time.time(),
        }
        task["preview"] = summary
        return summary

    def find(self, branch: str) -> list[Report]:
        pulls: list[Report] = self.api.gh(
            API + "/pulls",
            query={
                "state": "all",
                "per_page": 100,
                "head": f"{self.owner}:{branch}",
                "base": "main",
            },
        )
        require(len(pulls) <= 1, "Ambiguous PR history. Inspect manually.")
        return pulls

    def remote_commit(self, preview: Report, tip: str) -> None:
        detail = self.api.gh(self.fork + "/commits/" + tip)
        files = detail["files"]
        require(
            detail["sha"] == tip
            and [p["sha"] for p in detail["parents"]] == [preview["base"]]
            and len(files) == 1
            and files[0]["filename"] == preview["path"]
            and files[0]["status"] == "added"
            and files[0]["sha"] == preview["blob"],
            "Fork branch must contain only the verified proof on the reviewed parent",
        )

    def recover(self) -> Report:
        """Inspect both the remote ref and all PR states before permitting a retry."""
        task = self.desk.active(working=False)
        preview = task.get("preview")
        if not preview:
            raise ValueError("Missing publication preview")
        self.verify_fork()
        branch = preview["branch"]
        pending = task.get("pending", {})
        require(pending.get("operation", "publish") == "publish", "Unresolved non-GitHub write")
        ref = self.api.gh(self.fork + "/git/ref/heads/" + branch, missing=True)
        pulls = self.find(branch)
        if not ref:
            require(not pulls, "PR exists with missing ref. Inspect manually.")
            return {"stage": "no-branch", "retry_requires_reconciliation": bool(pending)}
        tip = ref["object"]["sha"]
        if tip == preview["base"]:
            require(not pulls, "Unexpected empty PR")
            return {"stage": "base-only", "retry_requires_reconciliation": bool(pending)}
        self.remote_commit(preview, tip)
        if not pulls:
            return {
                "stage": "checked-commit",
                "tip": tip,
                "retry_requires_reconciliation": bool(pending),
            }
        return self.confirm(task, pulls[0], tip)

    def confirm(self, task: Report, pr: Report, tip: str) -> Report:
        require(
            pr["head"]["sha"] == tip
            and pr["head"]["ref"] == task["preview"]["branch"]
            and pr["head"]["repo"]["full_name"] == task["preview"]["fork"]
            and pr["base"]["ref"] == "main"
            and pr["base"]["repo"]["full_name"] == UPSTREAM,
            "Unexpected PR identity",
        )
        number = int(pr["number"])
        checked = self.desk.screen.pull(number)
        files = checked["files"]
        require(
            checked["head"] == tip
            and len(files) == 1
            and files[0]["filename"] == task["preview"]["path"]
            and files[0]["sha"] == task["checked"]["blob"],
            "Unexpected PR diff. Inspect before continuing.",
        )
        task["pr"] = {
            "number": number,
            "head": tip,
            "url": f"https://github.com/{UPSTREAM}/pull/{number}",
            "path": files[0]["filename"],
            "blob": files[0]["sha"],
            "state": checked["state"],
        }
        task.pop("pending", None)
        return {"stage": "pr", "pr": task["pr"]}

    def publish(self, expected_sha256: str, expected_main: str) -> Report:
        task = self.desk.active()
        preview: Report = task.get("preview", {})
        require(
            preview
            and preview["sha256"] == expected_sha256
            and preview["base"] == expected_main
            and 0 <= time.time() - preview["created"] < 900,
            "Review a fresh preview and confirm both hashes",
        )
        raw = self.candidate(task)
        stage = self.recover()
        if stage["stage"] == "pr":
            return stage
        fresh = self.desk.screen.check(task["problem"], task["kind"], held=True)
        require(
            fresh["main"] == expected_main
            and fresh["prerequisite_blob"] == task["checked"]["prerequisite_blob"],
            "Upstream advanced. Inspect the new baseline before submitting.",
        )
        require(self.candidate(task) == raw, "Recheck the proof")
        body = f"Lease: {task['lease'][:8]}\nAgent: codex\nModel: {task['model']}\n"
        if preview["uses"]:
            body += "Uses: " + ", ".join("#" + str(n) for n in preview["uses"]) + "\n"
        body += f"\nProblem: {SITE}/p/{task['problem']}\nLocal proof check passed."
        self.desk.begin(task, "publish")
        branch = preview["branch"]
        if self.api.delegated:
            return {
                "stage": "awaiting-client",
                "remote": stage,
                "fork": preview["fork"],
                "branch": branch,
                "parent": expected_main,
                "path": preview["path"],
                "sha256": expected_sha256,
                "blob": preview["blob"],
                "upstream": UPSTREAM,
                "base": "main",
                "title": task["problem"],
                "body": body,
                "next": "Use your connected GitHub tools, then verify with lts_recover_pr.",
            }
        if stage["stage"] == "no-branch":
            self.api.gh(
                self.fork + "/git/refs", body={"ref": "refs/heads/" + branch, "sha": expected_main}
            )
        if stage["stage"] in ("no-branch", "base-only"):
            result = self.api.gh(
                self.fork + "/contents/" + preview["path"],
                method="PUT",
                body={
                    "branch": branch,
                    "content": base64.b64encode(raw).decode(),
                    "message": "proof: " + task["problem"],
                },
            )
            tip = result["commit"]["sha"]
        else:
            tip = stage["tip"]
        require(SHA.fullmatch(tip), "Unexpected commit response")
        self.remote_commit(preview, tip)
        require(not self.find(branch), "PR appeared while publishing. Reconcile first.")
        require(
            self.api.gh(API + "/git/ref/heads/main")["object"]["sha"] == expected_main,
            "Upstream changed before PR creation. Reconcile first.",
        )
        pr = self.api.gh(
            API + "/pulls",
            body={
                "title": task["problem"],
                "body": body,
                "head": f"{self.owner}:{branch}",
                "base": "main",
            },
        )
        return self.confirm(task, pr, tip)

    def monitor(self, number: int) -> Report:
        require(number > 0, "PR number required")
        self.api.login()
        pr = self.desk.screen.pull(number)
        status = self.api.gh(API + "/commits/" + pr["head"] + "/status")
        return {
            "pr": number,
            "state": pr["state"],
            "merged": pr["merged"],
            "head": pr["head"],
            "github_status": status["state"],
            "files": [{"path": f["filename"], "blob": f["sha"]} for f in pr["files"][:25]],
            "truncated": len(pr["files"]) > 25,
            "next": "Check individual verdicts and the rejection queue before taking new work.",
        }
