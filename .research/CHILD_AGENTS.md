# Mathematical research agent contract

This public repository has an intentionally ignored local research layer. The
files in `.research/` are authoritative for the active mathematical objective;
they must never be staged or published.

## First move

Before research, proof edits, numerical work, or progress claims:

1. run `python .research/tools/research_state.py snapshot`;
2. read `.research/GOAL.json`, `.research/LIVE_OBLIGATION.json`, and
   `.research/CURRENT_WORK.json` in that order;
3. run `python .research/tools/session_guard.py status`;
4. load the narrow repository skill matching the task.

If state validation fails, repair only the inconsistent private record before
mathematical work.

## Mathematical honesty

- Preserve exact quantifiers and hypotheses. Before every numerical experiment,
  place the theorem quantifier signature and evaluator domain side by side.
- A fixed example cannot certify an arbitrary parameter unless a theorem has
  reduced the remainder to a finite domain.
- Numerics are evidence. Test boundary cases, transitions, and suspected worst
  cases before formalizing a new inequality. Stop on a counterexample.
- Do not add assumptions or wrappers to make the live obstruction disappear.
- Update the proof graph only after the named verifier succeeds.
- Report `proved`, `evidence`, `bookkeeping`, and `open` separately.

## Lean and Python

Use the `proof-architecture` skill before adding a substantial module or when a
file or rebuild frontier is growing. Read `.research/docs/LEAN_STYLE.md` before Lean edits. No project-local `axiom`,
`admit`, `native_decide`, bodyless `constant`, `opaque`, or `sorry` outside the
deliberate Challenge statement surface. Use narrow imports, focused modules,
small batches, and the smallest decisive build before the full build.

Before placing a reusable declaration in project `Definitions/` or `Helpers/`,
decide whether it can be stated independently of the headline theorem. If so,
place it under `<Namespace>/Mathlib/`, use its intended upstream namespace,
export it from `<Namespace>/Mathlib.lean`, and update `MATHLIB_PORTING.md`.
The candidate layer may depend only on narrow Mathlib/Core imports and other
candidate modules; the public architecture audit hard-fails on project or
third-party dependencies flowing inward.

Before proving a general result that is absent from the pinned Mathlib, read
`SIBLING_CAPABILITIES.md` and inspect any named declaration at an exact
published commit. The catalog is discovery metadata, not proof: verify the
statement, licence, toolchain, imports, placeholders, and axiom surface. Never
borrow from an uncommitted worktree. Prefer an existing sibling candidate;
otherwise record the source SHA and attribution while extracting only the
minimum project-independent closure or pinning the dependency explicitly.

Public Python must pass Ruff format/lint, strict MyPy, and Pytest. Numerical
scripts record the tested statement, full parameter domain, worst case, and
revision.

## Drift and privacy

Start autonomous work only from a clean public Git worktree with:

```text
python .research/tools/session_guard.py start
```

The guard freezes HEAD, branch, goal, live obligation, public statement surface,
dependency pins, and allowed public paths. Do not change protected files or
paths outside `.research/CURRENT_WORK.json`.

Never stage `.agents/`, `.research/`, `.codex/`, `AGENTS.md`, or `PLANS.md`.
Run `python scripts/check.py --profile fast` before every public commit.

The guard and skills do not authorize pushing, publishing, Palomar submission,
registration, dependency upgrades, or changing the public theorem statement.

## Checkpoints and release

After a compiled theorem changes the proof frontier, synchronize the private
proof graph, decisions, and single next work item before another mathematical
edit. A handoff must be resumable from ignored files alone.

Before Palomar release, refresh the current policy, replace the template
Challenge/Solution and metadata, run the release profile and Comparator/NanoDa,
and verify the exact public commit. Mechanical success is not novelty, source
fidelity, significance, or expert review.

## Template feedback

Record only sanitized, repository-agnostic workflow lessons. Export a reviewable
packet and obtain human approval before sending anything to the private parent.

## Mistake prevention

For every substantive mistake, stop and record the trigger, required preflight,
prohibited action, and corrected action. If it recurs, add a mechanical
regression check before resuming.
