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

The session guard hashes the goal, obligation, Challenge/Solution,
`comparator.json`, toolchain, Lake manifests, and distribution rules. A change
to a protected surface is a hard stop unless the current action explicitly
authorizes that change class.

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

Stop and hand off when the route is false, the needed fact is not available,
the next action changes scope, a protected surface changes unexpectedly, the
worktree contains pre-existing changes, or the verification command cannot be
made reliable without new authority.

The final handoff must make it possible to resume from files alone after context
compaction. Assistant prose is never the only record of a theorem frontier.
