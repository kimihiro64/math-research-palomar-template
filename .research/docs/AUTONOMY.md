# Autonomous work contract

Autonomy means sustained work inside an agreed mathematical and repository
boundary. It does not authorize publishing, submitting, changing the public
claim, weakening hypotheses, adding assumptions, updating dependency pins, or
exposing private state.

## Start gate

- Git worktree is clean.
- Branch and HEAD are recorded.
- Goal, live obligation, and current work validate.
- `CURRENT_WORK.json` contains one action, expected delta, allowed paths,
  protected paths, and decisive checks.
- Public/private distribution audit passes.

Run `python .research/tools/session_guard.py start` in a generated project.
The guard records the branch, revision, allowed paths, goal and obligation IDs.
It hashes the goal, obligation, Challenge/Solution, `comparator.json`,
`formalization.yaml`, `lean-toolchain`, `lakefile.toml` and `lake-manifest.json`.
It compares protected-file changes against the recorded path permissions.
Review the authorized scope independently. A passing check grants no authority.

Use `status` to inspect a session, `verify` to check the working tree and
`close` to save the final local report. Close the session before changing
the revision or the live obligation ID. Keep other people's edits intact.
A stale record, timeout or missing executable is an operational problem.
Diagnose it separately from the mathematical result.

## Work loop

1. pursue the single authorized action;
2. use the numerical truth gate before new inequalities;
3. edit in small batches;
4. run the smallest decisive verifier;
5. on success, synchronize proof graph, decisions, and next work before another
   mathematical edit;
6. on failure, record the exact counterexample, Lean error, missing lemma, or
   missing mathematics.

## Stop conditions

Stop using an invalid implication. Record the missing lemma or counterexample
and continue authorized research on the original goal. A blocked route is
different from a completed task. Stop the affected action when it changes scope,
a protected surface changes unexpectedly, the worktree contains pre-existing
changes, or verification requires new authority.

The final handoff must make it possible to resume from files alone after context
compaction. Assistant prose is never the only record of a theorem frontier.
