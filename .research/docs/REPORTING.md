# Progress and handoff reporting

Use four categories and keep them separate:

- `proved`: exact Lean declarations and the build/audit that established them;
- `evidence`: numerical or paper calculations, domain, worst case, and limits;
- `bookkeeping`: definitions, refactors, state updates, scripts, and packaging;
- `open`: the exact remaining theorem, inequality, source question, or error.

Every checkpoint records the branch, HEAD, dirty paths, session id, live
obligation, last verified module, proof-graph delta, failed routes, and single
next action. Never imply the final problem is solved unless every completion
requirement in `GOAL.json` is verified.

## Quantitative comparison

Use the same target, normalization and domain before and after the change.
Record the established baseline, new bound, each surviving signed term,
proved input and range, independent actuals if known, and first nonpositive
input for a strict positivity claim. Give raw values before rounding or
clipping. Mark an unestimated term and the resulting total as unavailable.
A calculation using actual counts for a missing estimate is a diagnostic.

To claim a first failure, cover consecutive inputs from the stated start,
count zero as failure for strict positivity, and preserve the last completed
endpoint and source revision. If none occurs, report the checked interval.
Retain established sample points when rerunning a comparison. A partial run
must not erase a longer verified interval.

When resuming, check the recorded command result and the identity of the
object it verified. Distinguish a running process, a failed process, a failed
proof and a counterexample. Resume the earliest unfinished step.

## A useful proof handoff

For a proof change, record the exact caller, the previous unproved input,
what now supplies it and the hypotheses that remain. Include the relevant
verification command, exit status and revision. If a check is pending, say
so. Preserve the distinction between a local theorem, a checked application
and a completed headline result.

When blocked, give the failing expression or type, the shortest useful
diagnostic, and whether the issue is elaboration, a missing local lemma, an
unavailable import, a runtime problem or a mathematical gap. A useful
[review of the proof step](../../.agents/skills/mathematical-research/references/proof-review.md)
explains why the new argument no longer needs a specific assumption, or
why it still does.
