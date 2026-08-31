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

Do not add project-local axioms, `admit`, `native_decide`, bodyless constants,
opaque proof shortcuts, or `sorry` outside the deliberate Challenge statement
surface. Keep discovery commands and tactic suggestions in disposable probes.

For new inequalities, require the mathematical-research numerical truth gate
first. Implement one theorem-sized batch, run the public source-policy scan,
then build the smallest exact module. Inspect every failure before another edit
or build. Widen to the full build only after the focused target succeeds.

Update the proof graph only after compilation and an assumption audit. Report
the exact declaration as `proved`; keep refactors, import cleanup, and module
splits under `bookkeeping`.
