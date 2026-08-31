---
name: proof-architecture
description: Design or review Lean and Python module boundaries, dependency direction, helper extraction, file sizes, and rebuild blast radius. Use before implementing a substantial proof branch, when files are growing, or when one edit invalidates too much of the project; do not use for the mathematical proof itself.
---

# Proof Architecture

Read `.research/docs/PROOF_ARCHITECTURE.md` and run the public architecture
report before changing module structure.

Design dependencies inward to outward:

```text
Definitions -> Helpers -> independent Proof branches -> Assembly -> public root
```

Stable definitions and reusable helpers must not import proof or assembly
modules. Proof branches must not import sibling branches; shared facts move
inward to `Helpers/`. Assembly modules compose branches but contain little new
mathematics. `Challenge.lean` remains independent of project proof source.

Before adding code, choose the declaration owner. Put a theorem/function in a
helper module when it is reusable, conceptually independent of the current
headline theorem, or already needed by more than one module. Keep route-specific
lemmas with their proof branch. Do not place reusable utilities in the final
assembly or public facade.

Aim below 500 lines per Lean module and 300 lines per Python module. The public
architecture check hard-fails at 900 Lean lines and 450 Python lines. Split
earlier when a file mixes roles, imports unrelated branches, or makes focused
builds expensive.

Use the dependency report to minimize transitive dependents of volatile proof
modules. A high-fanout stable helper is acceptable only when its interface is
small and deliberately stable. Record any necessary layer exception and add a
test preventing accidental expansion.

After restructuring, build affected leaves first, then their assembly modules,
then the full project. Report architecture changes as bookkeeping unless they
also compile a new proof-graph edge.
