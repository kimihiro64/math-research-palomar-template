# Research execution plan

## Objective

Restate the exact goal and completion test from `GOAL.json`.

## Context

- Live obligation:
- Full quantifier signature:
- Cited source theorem or original-result claim:
- Downstream consumer:
- Explicit exclusions:

## Baseline

- Git branch and HEAD:
- Worktree clean:
- Session id:
- Protected public surface hashes:
- Current verified proof frontier:

## Plan

Each step must name a mathematical reduction, expected delta, permitted paths,
and smallest decisive verification.

## Verification

- Numerical truth gate, if applicable:
- Focused Lean build:
- Full build:
- Python format/lint/types/tests:
- State and public/private distribution audit:
- Palomar checks, if release work:

## Handoff

- `proved`:
- `evidence`:
- `bookkeeping`:
- `open`:

End with one next theorem, expression, counterexample search, or source question.

## Authorized pending infrastructure

- **Gate disposition (2026-09-01):** The repository owner determined that the
  remaining Robin1984 submission blocker is a Palomar-side bug, so it no longer
  blocks committing template work or implementing this capability.
- **Capability:** Add reusable GitHub Release automation and propagate it to
  the active Bombieri-Vinogradov child.
- **Required behavior:** The release job waits for every required verification
  job; uses minimum `contents: write` permission; derives an appropriate
  version/tag from repository state; avoids duplicate releases; attaches the
  built research-paper PDF and a Linux archive of the completed Lean build
  artifacts; and verifies both assets exist and are downloadable before the
  capability is reported complete.
- **Current status:** Authorized but not yet implemented.

## Pending boundary-type hardening

- **Trigger:** Robin1984 demonstrated that visually identical Challenge and
  Solution source can elaborate differently when an import-pruned external
  identifier is silently replaced by an `autoImplicit` parameter.
- **Required safeguards:** Enforce `set_option autoImplicit false` in both
  boundary modules; require exact direct imports for every external constant in
  advertised theorem types; single-source narrow statement vocabulary or
  signatures while keeping declarations distinct; audit every metadata-listed
  Challenge/Solution pair's elaborated type dependencies before long builds;
  run pinned Comparator as early as artifacts permit; and compare public
  identifiers with the last known-good artifact whenever imports are pruned.
- **Scheduling:** Preserve the active Bombieri-Vinogradov large-sieve source
  audit. Implement and forward-test this hardening at the next infrastructure
  checkpoint, then propagate it to that child.
- **Release separation:** Boundary-type hardening and GitHub Release automation
  remain separate implementation units even though the former external gate is
  now lifted.
