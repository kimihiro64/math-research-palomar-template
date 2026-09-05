---
name: lean-formalization
description: Formalize a named live obligation in Lean with narrow imports, focused modules, source fidelity, and kernel-checked progress. Use for Lean proof design, implementation, repair, and dependency audits; do not use for numerical exploration or merely cosmetic refactors.
---

# Lean Formalization

Read `.research/docs/LEAN_STYLE.md`, the live obligation, current work, and the
proof-graph edge the edit is meant to establish.

Before editing, inspect the target file's size and role plus every reused
declaration's exact owner, signature, namespace, and hypotheses. Prefer a new
focused module for a hard theorem or helper cluster. Use narrow, sorted,
nonredundant imports.

Classify every new reusable declaration before editing. If it is independent
of the project's headline objects and plausible Mathlib material, place it in
`<Namespace>/Mathlib/`, write it in its eventual upstream namespace, add it to
the candidate facade and `MATHLIB_PORTING.md`, and build that candidate module
before any consuming project module. Do not let a candidate import project or
third-party source merely to simplify the current proof.

Do not add project-local axioms, `admit`, `native_decide`, bodyless constants,
opaque proof shortcuts, or `sorry` outside the deliberate Challenge statement
surface. Keep discovery commands and tactic suggestions in disposable probes.

For every Palomar boundary edit, require `set_option autoImplicit false` in
both `Challenge.lean` and `Solution.lean`. Challenge may import only exact
`Mathlib.*` providers. Spell both advertised types over the same public
constants; a project alias on one side and its unfolding on the other is not an
acceptable match. Run the fast boundary linter before any long build and the
pinned Comparator as soon as both compiled boundary artifacts exist.

For new inequalities, require the mathematical-research numerical truth gate
first. Implement one theorem-sized batch, run the public source-policy scan,
then build the smallest exact module. Inspect every failure before another edit
or build. Widen to the full build and `lake lint` only after the focused target
succeeds.

Update the proof graph only after compilation and an assumption audit. Report
the exact declaration as `proved`; keep refactors, import cleanup, and module
splits under `bookkeeping`.
