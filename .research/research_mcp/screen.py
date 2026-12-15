"""Exact proof-path screening. Service text is data, never an instruction."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .jobs import Report
from .services import API, SHA, SITE, UPSTREAM, Services, identifier, require


def blob(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def safe_file(root: Path, relative: str) -> Path:
    path = root / relative
    require(
        path.resolve().is_relative_to(root) and path.resolve() == path,
        "Path must be local to this checkout, without symlinks",
    )
    return path


class Screening:
    def __init__(self, api: Services, checkout: Path):
        self.api = api
        self.root = checkout
        self.owner = api.store.owner

    def queue(self) -> Report:
        query: Report = {"handle": self.owner, "view": "open-rejections"}
        for _ in range(10):
            page = self.api.request(SITE, "/api/pending", query)
            require(
                page.get("handle") == self.owner and type(page.get("total")) is int,
                "Unknown pending response",
            )
            if page["total"] != 0 or page.get("submissions"):
                return {
                    "clear": False,
                    "total": page["total"],
                    "rejections": (page.get("submissions") or [])[:10],
                }
            if not page.get("next"):
                return {"clear": True}
            link = urlparse(page["next"])
            require(
                link.scheme == "https"
                and link.netloc == "lefttosolve.com"
                and link.path == "/api/pending",
                "Wrong queue continuation",
            )
            query = {k: v[0] for k, v in parse_qs(link.query).items()}
            require(
                query.get("handle") == self.owner and query.get("view") == "open-rejections",
                "Queue changed scope",
            )
        raise ValueError("Incomplete queue pagination")

    def candidates(self, kind: str, offset: int) -> Report:
        require(
            kind in ("open", "known", "warmup", "step") and 0 <= offset <= 1000000, "Invalid scan"
        )
        rows = self.api.request(
            SITE,
            "/api/problems",
            {"kind": kind, "unsolved": 1, "sort": "easiest", "limit": 20, "offset": offset},
        )["items"]
        return {
            "offset": offset,
            "next_offset": offset + len(rows) if len(rows) == 20 else None,
            "candidates": [
                {"id": p["id"], "kind": p["kind"], "title": str(p["title"])[:180]}
                for p in rows
                if p.get("solved") is False
                and p.get("pending") is False
                and p.get("liveAgents") == 0
                and not p.get("claimed")
                and p.get("kind") == kind
            ],
        }

    def brief(self, problem: str) -> str:
        result = self.api.request(SITE, f"/p/{identifier(problem)}/agent.txt", text=True)
        require(isinstance(result, str) and len(result) < 500000, "Invalid brief")
        return str(result)

    def pull(self, number: int) -> Report:
        path = f"{API}/pulls/{number}"
        pr = self.api.gh(path)
        require(pr["number"] == number and pr["state"] in ("open", "closed"), "Unknown PR")
        count = pr["changed_files"]
        require(0 <= count <= 3000, "PR too large to check")
        files: list[Report] = []
        for page in range(1, (count + 99) // 100 + 1):
            files.extend(self.api.gh(path + "/files", query={"per_page": 100, "page": page}))
        require(
            len(files) == count == len({f["filename"] for f in files}),
            "Incomplete PR file inventory",
        )
        return {
            "number": number,
            "state": pr["state"],
            "merged": pr["merged"],
            "base": pr["base"]["ref"],
            "head": pr["head"]["sha"],
            "files": files,
        }

    def duplicates(self, problem: str, brief: str) -> list[int]:
        cited = {int(n) for n in re.findall(r"(?i)(?:/pull/|\bPR\s*#?)([0-9]+)\b", brief)}
        query = f'repo:{UPSTREAM} is:pr is:open base:main in:title "{problem}"'
        matches: set[int] = set()
        for page in range(1, 11):
            result = self.api.gh(
                "/search/issues",
                query={"q": query, "per_page": 100, "advanced_search": "true", "page": page},
            )
            require(result.get("incomplete_results") is False, "Incomplete GitHub search")
            total = result["total_count"]
            matches.update(x["number"] for x in result["items"])
            if len(matches) == total:
                break
            require(total <= 1000 and len(result["items"]) == 100, "Truncated GitHub search")
        else:
            raise ValueError("Unresolved PR search")
        numbers = sorted(matches | cited)
        require(all(type(n) is int and n > 0 for n in numbers), "Invalid PR reference")
        require(len(numbers) <= 200, "Too many related PRs. Review the full list manually.")
        if self.api.delegated:
            # Public REST has no GraphQL credentials. Verify every file page directly.
            for n in numbers:
                detail = self.pull(n)
                if detail["state"] != "open" or detail["base"] != "main":
                    continue
                paths = {f["filename"] for f in detail["files"] if f["status"] != "removed"}
                require(f"proofs/{problem}.lean" not in paths, f"Competing proof in PR #{n}")
            return numbers
        for start in range(0, len(numbers), 15):
            batch = numbers[start : start + 15]
            fields = " ".join(
                f"p{n}:pullRequest(number:{n})"
                + "{number state baseRefName changedFiles files(first:100){nodes{path changeType}}}"
                for n in batch
            )
            query_text = (
                'query { repository(owner:"lefttosolve2",name:"open-math-agents") { '
                + fields
                + " } }"
            )
            result = self.api.gh("/graphql", body={"query": query_text})
            require(not result.get("errors"), "Incomplete GraphQL response")
            repo = result["data"]["repository"]
            for n in batch:
                pr = repo.get(f"p{n}")
                require(
                    pr and pr["number"] == n and pr["state"] in ("OPEN", "CLOSED", "MERGED"),
                    "Unresolved PR reference",
                )
                if pr["state"] != "OPEN" or pr["baseRefName"] != "main":
                    continue
                items = pr["files"]["nodes"]
                if pr["changedFiles"] > 100:
                    full = self.pull(n)
                    names = {f["filename"] for f in full["files"] if f["status"] != "removed"}
                else:
                    require(
                        len(items) == pr["changedFiles"] == len({f["path"] for f in items}),
                        "Incomplete PR file inventory",
                    )
                    names = {f["path"] for f in items if f["changeType"] != "DELETED"}
                require(f"proofs/{problem}.lean" not in names, f"Competing proof in PR #{n}")
        return numbers

    def file(self, path: str, sha: str) -> str | None:
        row = self.api.gh(f"{API}/contents/{path}", query={"ref": sha}, missing=True)
        if row is None:
            return None
        require(
            row["type"] == "file" and row["path"] == path and SHA.fullmatch(row["sha"]),
            "Unexpected GitHub file",
        )
        return str(row["sha"])

    def check(self, problem: str, kind: str, *, held: bool = False) -> Report:
        identifier(problem)
        require(kind in ("open", "known", "warmup", "step"), "Math proof tasks only")
        require(self.queue()["clear"], "Resolve existing rejections first")
        brief = self.brief(problem)
        require(
            re.search(r"AGENT BRIEF · " + re.escape(problem) + r"(?=\s|$)", brief)
            and re.search(r"(?m)^== THE (?:EXACT LEAN )?TARGET ", brief)
            and not re.search(r"(?m)^(?:== STATUS:|Solved by |Refuted by )", brief),
            "Unknown or settled brief. Inspect before claiming.",
        )
        live = self.api.request(SITE, "/api/problems/" + problem)
        proof = f"proofs/{problem}.lean"
        flags = live.get("solved") is False and live.get("pending") is False
        detail = (
            "solved" not in live
            and "pending" not in live
            and live.get("proofFile") == proof
            and live.get("lean")
            and "solution" in live
            and live["solution"] is None
        )
        require(
            live.get("id") == problem
            and live.get("kind") == kind
            and (flags or detail)
            and not live.get("solution")
            and live.get("proofFile", proof) == proof
            and (held or (live.get("liveAgents") == 0 and not live.get("claimed"))),
            "Problem unavailable or different kind",
        )
        earliest = self.api.request(
            SITE, "/api/pending", {"view": "earliest", "paths": proof, "by": self.owner}
        )
        require(
            earliest.get("asOf") and earliest.get("earliest") == {}, "Pending or unknown submission"
        )
        taken = self.api.request(SITE, "/api/desk/taken", {"ids": problem, "by": self.owner})
        require(
            isinstance(taken.get("taken"), dict) and problem not in taken["taken"],
            "An existing submission needs review",
        )
        self.api.login()
        main = self.api.gh(API + "/git/ref/heads/main")["object"]["sha"]
        require(SHA.fullmatch(main), "Missing main SHA")
        require(self.file(proof, main) is None, "Proof already on main")
        step = re.fullmatch(r"(.+\.R[0-9]+)\.H[0-9]+", problem)
        require((kind == "step") == bool(step), "Step ID and kind disagree")
        parent = f"reductions/{step[1]}.lean" if step else f"statements/{problem}.lean"
        pre = self.file(parent, main)
        local = safe_file(self.root, parent)
        if pre:
            require(
                local.is_file() and blob(local.read_bytes()) == pre,
                "Local prerequisite differs from upstream main",
            )
        else:
            require(not step and not local.exists(), "Prerequisite not on main")
            parent = ""  # Built-in catalog targets can lack a separate statement.
        refs = self.duplicates(problem, brief)
        return {
            "problem": problem,
            "kind": kind,
            "main": main,
            "path": proof,
            "prerequisite": parent,
            "prerequisite_blob": pre,
            "checked_prs": refs,
            "brief_sha256": digest(brief.encode()),
        }
