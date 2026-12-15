"""Offline contract tests with a fake desk and an owner fork. No external credentials."""

from __future__ import annotations

import base64
import json
import re
import time
from pathlib import Path
from typing import Any

import pytest
from research_mcp.builds import check_proof
from research_mcp.desk import Desk, public_text
from research_mcp.jobs import Report, Runner
from research_mcp.pipeline import assignment, next_step
from research_mcp.publish import Publication
from research_mcp.screen import blob, digest
from research_mcp.services import API, SITE, UPSTREAM, WIKI, ServiceError, Services, Store

PROBLEM = "example.R2.H1"
PARENT = "reductions/example.R2.lean"
PROOF = "proofs/" + PROBLEM + ".lean"
SOURCE = b"-- uses note #42\n-- synthetic transport fixture\n"
BASE = "a" * 40
TIP = "b" * 40
SECRET = "test-only-private-lease"
OWNER = "example"
FORK = OWNER + "/open-math-agents"
LIT = "Checked the original literature and prior attempts."
ROUTE = "Separate the boundary and apply the finite identity."


class Fake(Services):
    def __init__(self, root: Path):
        super().__init__(Store(root / "desk", OWNER), "unused")
        self.detail: Report = {
            "id": PROBLEM,
            "kind": "step",
            "solution": None,
            "liveAgents": 0,
            "lean": "synthetic",
            "proofFile": PROOF,
        }
        self.changes = [{"filename": PROOF, "sha": blob(SOURCE), "status": "added"}]
        self.sent: list[str] = []
        self.pr: Report = {}
        self.head = ""
        self.rejected = False
        self.beat: Report = {"role": "lead"}
        self.expired = False
        self.similar = 49
        self.competitor = False
        self.partial = False
        self.timeout = False

    def login(self) -> str:
        return OWNER

    def request(
        self,
        origin: str,
        path: str,
        query: Report | None = None,
        body: Report | str | None = None,
        **kwargs: Any,
    ) -> Any:
        q = query or {}
        if origin == WIKI:
            assert "lease" not in q and SECRET not in str(body)
            self.sent.append(path)
            return {}
        assert origin == SITE
        if path == "/api/pending":
            if q["view"] == "open-rejections":
                return {"handle": OWNER, "total": int(self.rejected)}
            return {"asOf": "now", "earliest": {}}
        if path == "/api/desk/taken":
            return {"taken": {}}
        if path == f"/p/{PROBLEM}/agent.txt":
            return f"AGENT BRIEF · {PROBLEM}\n== THE EXACT LEAN TARGET ==\nPR #201"
        if path == "/api/problems/" + PROBLEM:
            return self.detail
        self.sent.append(path)
        if path == "/api/desk/next":
            assert q["exact"] == 1 and q["problem"] == PROBLEM
            return {
                "lease": SECRET,
                "role": "lead",
                "file": PROOF,
                "problem": self.detail,
                "skeleton": "synthetic",
            }
        assert q["lease"] == SECRET
        if path == "/api/desk/beat":
            if self.expired:
                raise ServiceError(410)
            return self.beat
        assert path in ("/api/desk/note", "/api/desk/release")
        return {}

    def gh(
        self,
        path: str,
        *,
        query: Report | None = None,
        body: Report | None = None,
        missing: bool = False,
        method: str = "GET",
    ) -> Any:
        if path == API + "/git/ref/heads/main":
            return {"object": {"sha": BASE}}
        if path == API + "/contents/" + PROOF:
            assert missing
            return None
        if path == API + "/contents/" + PARENT:
            return {"type": "file", "path": PARENT, "sha": blob(b"parent")}
        if path == "/search/issues":
            assert query and PROBLEM in query["q"]
            return {
                "incomplete_results": False,
                "total_count": self.similar,
                "items": [{"number": n + 1} for n in range(self.similar)],
            }
        if self.delegated and path.startswith(API + "/pulls/") and "/999" not in path:
            number = int(path.split("/pulls/")[1].split("/")[0])
            if path.endswith("/files"):
                name = PROOF if number == 201 and self.competitor else PROOF.replace("H1", "H10")
                return [{"filename": name, "status": "added"}]
            return {
                "number": number,
                "state": "open",
                "merged": False,
                "base": {"ref": "main"},
                "head": {"sha": TIP},
                "changed_files": 1,
            }
        if path == "/graphql":
            assert body and not self.delegated
            nums = re.findall(r"pullRequest\(number:(\d+)\)", body["query"])
            assert 0 < len(nums) <= 15
            prs = {}
            for n in nums:
                name = PROOF if n == "201" and self.competitor else PROOF.replace("H1", "H10")
                prs["p" + n] = {
                    "state": "OPEN",
                    "number": int(n),
                    "baseRefName": "main",
                    "changedFiles": 2 if self.partial else 1,
                    "files": {"nodes": [{"path": name, "changeType": "ADDED"}]},
                }
            return {"data": {"repository": prs}}
        fork = "/repos/" + FORK
        if path == fork:
            return {
                "fork": True,
                "owner": {"login": OWNER},
                "parent": {"full_name": UPSTREAM},
                "permissions": {"push": True},
            }
        if path.startswith(fork + "/git/ref/heads/"):
            return {"object": {"sha": self.head}} if self.head else None
        if path == API + "/pulls" and not body:
            assert query and query["state"] == "all"
            return [self.pr] if self.pr else []
        if path == fork + "/commits/" + TIP:
            return {"sha": TIP, "parents": [{"sha": BASE}], "files": self.changes}
        if path == API + "/pulls/999":
            return {"number": 999, "state": "open", "merged": False, "changed_files": 1, **self.pr}
        if path == API + "/pulls/999/files":
            return self.changes
        assert body and SECRET not in str(body)
        self.sent.append(path)
        if path == fork + "/git/refs":
            assert body["sha"] == BASE
            self.head = BASE
            return {}
        if path == fork + "/contents/" + PROOF:
            assert (
                method == "PUT"
                and self.head == BASE
                and base64.b64decode(body["content"]) == SOURCE
            )
            self.head = TIP
            return {"commit": {"sha": TIP}}
        assert path == API + "/pulls" and "Uses: #42" in body["body"]
        self.pr = {
            "number": 999,
            "head": {"sha": TIP, "ref": body["head"].split(":")[1], "repo": {"full_name": FORK}},
            "base": {"ref": "main", "repo": {"full_name": UPSTREAM}},
        }
        if self.timeout:
            raise TimeoutError
        return self.pr


@pytest.fixture
def context(tmp_path: Path) -> tuple[Desk, Fake]:
    repo = tmp_path / "oma"
    (repo / "reductions").mkdir(parents=True)
    (repo / "proofs").mkdir()
    (repo / PARENT).write_bytes(b"parent")
    api = Fake(tmp_path)
    return Desk(api, repo, "test-model"), api


def start(desk: Desk) -> None:
    with desk.store.transaction():
        ticket = desk.inspect(PROBLEM, "step")
        assert len(ticket["checked_prs"]) == 50
        result = desk.acquire(ticket["ticket"], LIT, ROUTE)
        assert SECRET not in json.dumps(result)
        assert next_step(desk, Runner())["next"] == "lts_note PLAN"
        desk.record(
            "start",
            {
                "plan_before": ROUTE,
                "forecast_success": 0.5,
                "forecast_minutes": 20,
                "prompt": "test",
            },
        )
        desk.note("PLAN: inspect the exact identity first.")


@pytest.mark.parametrize("mode", ["direct", "timeout", "client"])
def test_full_cycle(context: tuple[Desk, Fake], mode: str) -> None:
    desk, api = context
    if mode == "client":
        api.profile_id = 77
        api.competitor = True
        with api.store.transaction(), pytest.raises(ValueError, match="Competing proof"):
            desk.inspect(PROBLEM, "step")
        api.competitor = False
    start(desk)
    root = desk.screen.root
    (root / PROOF).write_bytes(SOURCE)
    checker = Path(__file__).with_name("verdict_fixture.py")
    runner = Runner()
    with desk.store.transaction():
        job = check_proof(desk, runner, str(checker), digest(checker.read_bytes()), "", 10)
    for _ in range(200):
        if runner.status(job["job"])["status"] != "running":
            break
        time.sleep(0.05)
    runner.close()
    assert runner.status()["status"] == "succeeded", runner.status()
    resumed = Desk(api, root, "test-model")
    submit = Publication(resumed)
    with api.store.transaction():
        assert resumed.status()["active"]["checked"]["sha256"] == digest(SOURCE)
        assert "lts_preview" in next_step(resumed, runner)["next"]
        preview = submit.preview()
        assert preview["uses"] == [42]
        (root / PROOF).write_bytes(SOURCE + b"changed")
        with pytest.raises(ValueError, match="changed"):
            submit.publish(preview["sha256"], BASE)
        (root / PROOF).write_bytes(SOURCE)
        if mode == "client":
            before = api.sent.copy()
            plan = submit.publish(preview["sha256"], BASE)
            assert plan["stage"] == "awaiting-client" and api.sent == before
            assert plan["parent"] == BASE and plan["blob"] == blob(SOURCE) and plan["path"] == PROOF
            assert SECRET not in json.dumps(plan) and "Uses: #42" in plan["body"]
            assert submit.recover()["stage"] == "no-branch"
            with pytest.raises(ValueError, match="PR outcome"):
                resumed.release("submitted")
            api.head = TIP
            api.pr = {
                "number": 999,
                "head": {"sha": TIP, "ref": plan["branch"], "repo": {"full_name": FORK}},
                "base": {"ref": "main", "repo": {"full_name": UPSTREAM}},
            }
            api.changes[0]["sha"] = BASE
            with pytest.raises(ValueError, match="verified proof"):
                submit.recover()
            api.changes[0]["sha"] = blob(SOURCE)
            outcome = submit.recover()
        elif mode == "timeout":
            api.timeout = True
            with pytest.raises(TimeoutError):
                submit.publish(preview["sha256"], BASE)
            assert resumed.status()["active"]["pending"]["operation"] == "publish"
            assert next_step(resumed, runner)["next"] == "lts_recover_pr"
            outcome = submit.recover()
        else:
            outcome = submit.publish(preview["sha256"], BASE)
        assert outcome["pr"]["head"] == TIP
        assert api.sent.count(API + "/pulls") == (0 if mode == "client" else 1)
        assert next_step(resumed, runner)["next"] == "lts_record finish"
        resumed.record(
            "finish",
            {
                "outcome": "submitted",
                "minutes": 3,
                "compiles": 1,
                "plan_after": ROUTE,
                "self_review": "checked",
            },
        )
        assert next_step(resumed, runner)["next"] == "lts_release"
        assert not resumed.release("submitted")["active"]
        assert next_step(resumed, runner)["next"] == "lts_queue"
    with api.store.transaction():
        assert desk.status()["last"]["pr"]["number"] == 999
        assert desk.screen.queue()["clear"]


def test_preflight_failures(context: tuple[Desk, Fake]) -> None:
    desk, api = context
    with api.store.transaction():
        api.rejected = True
        with pytest.raises(ValueError, match="rejections"):
            desk.inspect(PROBLEM, "step")
        api.rejected = False
        api.detail.pop("solution")
        with pytest.raises(ValueError, match="unavailable"):
            desk.inspect(PROBLEM, "step")
        api.detail.update(solved=False, pending=False)
        api.partial = True
        with pytest.raises(ValueError, match="Incomplete PR"):
            desk.inspect(PROBLEM, "step")
        api.partial = False
        screen = desk.inspect(PROBLEM, "step")
        api.competitor = True
        with pytest.raises(ValueError, match="Competing proof"):
            desk.acquire(screen["ticket"], LIT, ROUTE)
        api.competitor = False
        (desk.screen.root / PARENT).write_bytes(b"drift")
        with pytest.raises(ValueError, match="differs"):
            desk.acquire(screen["ticket"], LIT, ROUTE)
        assert not api.sent


def test_notes_and_stop(context: tuple[Desk, Fake]) -> None:
    desk, api = context
    start(desk)
    with api.store.transaction():
        with pytest.raises(ValueError, match="private"):
            desk.note("PLAN: do not include " + SECRET)
        api.beat.update(notes=[{"id": 410, "note": "new evidence"}])
        review = desk.beat()["active"]
        assert review["status"] == "review"
        with pytest.raises(ValueError, match="review"):
            desk.active()
        desk.reconcile(review["review"], "Read the latest notes and checked my role.")
        api.expired = True
        with pytest.raises(ServiceError):
            desk.beat()
    with api.store.transaction():
        assert desk.status()["active"]["status"] == "stopped"
        with pytest.raises(ValueError):
            desk.release("other")
        assert "/api/desk/release" not in api.sent


def test_public_links_and_private_paths() -> None:
    url = "https://github.com/example/project/pull/123"
    assert public_text(url, SECRET) == url
    for path in [r"C:\work\notes", "C:/work/notes", "/Users/person/test", "/home/person"]:
        with pytest.raises(ValueError, match="private"):
            public_text(json.dumps({"text": path}), SECRET)


def test_private_attempt_and_release(context: tuple[Desk, Fake]) -> None:
    desk, api = context
    with api.store.transaction():
        ticket = desk.inspect(PROBLEM, "step")
        desk.acquire(ticket["ticket"], LIT, ROUTE)
        sent = api.sent.copy()
        result = desk.record(
            "start",
            {
                "forecast_success": 0.3,
                "plan_before": ROUTE,
                "forecast_minutes": 10,
                "prompt": "test",
            },
            send=False,
        )
        assert not result["sent"] and desk.status()["active"]["deferred"] == 1
        fields: Report = {
            "outcome": "released",
            "plan_after": ROUTE,
            "minutes": 4,
            "compiles": 0,
            "self_review": "No proof",
            "dead_end": {},
        }
        with pytest.raises(ValueError, match="structured"):
            desk.record("finish", fields, send=False)
        fields["dead_end"] = {
            "kind": "other",
            "strategy": ROUTE,
            "breaks_at": "boundary",
            "salvage": "none",
        }
        desk.record("finish", fields, send=False)
        assert len(desk.active()["local_records"]) == 2 and api.sent == sent
        with pytest.raises(ValueError, match="PR outcome"):
            desk.release("submitted")
        desk.release("other")
        assert api.sent == [*sent, "/api/desk/release"]


def test_recovery_pages_and_holds(context: tuple[Desk, Fake]) -> None:
    desk, api = context
    runner = Runner()
    start(desk)
    with api.store.transaction():
        task = desk.active()
        task["skeleton"] = "x" * 4999 + SECRET + "end"
        task["last_beat"] -= 365
        task["pending"] = {"operation": "wiki-repair", "ref": "saved"}
        task["unsent"] = {"broken": "original"}
    resumed = Desk(api, desk.screen.root, desk.model)
    with api.store.transaction():
        before = api.sent.copy()
        assert next_step(resumed, runner)["next"] == "lts_beat"
        first = assignment(resumed, "skeleton", 0)
        last = assignment(resumed, "skeleton", first["next"])
        assert last["next"] is None and first["data"] + last["data"] == "x" * 4999 + "[redacted]end"
        assert api.sent == before
        resumed.beat()
        assert "Verify" in next_step(resumed, runner)["next"]
        with pytest.raises(ValueError, match="pending"):
            resumed.record(
                "repair", dict.fromkeys(["broken", "error", "fixed", "explanation"], "new")
            )
        assert resumed.active()["unsent"]["broken"] == "original"
        resumed.reconcile("saved", "Checked wiki history for this exact attempt.")
        assert "lts_check" in next_step(resumed, runner)["next"]
        api.beat.update(notes=[{"id": 100, "text": "re-check"}])
        resumed.beat()
        assert "lts_review" in next_step(resumed, runner)["next"]
        assert "re-check" in assignment(resumed, "notes", 0)["data"]
