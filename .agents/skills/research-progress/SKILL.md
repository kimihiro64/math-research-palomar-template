---
name: research-progress
description: Validate research state, checkpoint a verified theorem frontier, and produce resumable progress or handoff reports. Use after meaningful work, before context compaction, or when diagnosing drift; do not count governance or bookkeeping as proof progress.
---

# Research Progress

Read `.research/docs/REPORTING.md` and `.research/docs/AUTONOMY.md`.

Run the state validator and session guard. Reconcile the goal id, live
obligation id, proof-graph nodes, branch status, and current work. Do not update
a node to proved without the named build or audit evidence.

After a verified proof-frontier change, append the factual decision, update the
proof graph, and replace current work with one next action before more
mathematical editing. Preserve failed routes and counterexamples.

Report exactly four sections: `proved`, `evidence`, `bookkeeping`, and `open`.
Include branch/HEAD, dirty paths, protected-surface status, last verified module,
and the next single theorem or source question. The handoff must be resumable
from ignored files alone.
