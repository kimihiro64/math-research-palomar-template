---
name: proof-architecture
description: Design or review Lean and Python module boundaries, dependency direction, helper extraction, file sizes, and rebuild blast radius. Use before implementing a substantial proof branch, when files are growing, or when one edit invalidates too much of the project; do not use for the mathematical proof itself.
---

# Proof Architecture

Read `.research/docs/PROOF_ARCHITECTURE.md` and run the public architecture
report before changing module structure.

For a proof by cases, apply the [full-proof check](../mathematical-research/SKILL.md#cover-the-whole-claim)
before creating branch modules. Map the condition and its complement
to the declarations that handle them and name their common consumer.

Design dependencies inward to outward:

```text
Mathlib candidates -> Definitions -> Helpers -> independent Proof branches -> Assembly -> public root
```

The `<Namespace>/Mathlib/` layer contains only project-independent declarations
maintained for eventual upstreaming. It may import narrow Mathlib/Core modules
or sibling candidates, never any project layer or third-party project library;
its files use their intended upstream namespaces and mirror proposed Mathlib
paths after the project prefix is removed. Stable definitions and reusable
helpers must not import proof or assembly modules. Proof branches must not
import sibling branches; shared facts move inward to `Helpers/`. Assembly
modules compose branches but contain little new mathematics. `Challenge.lean`
remains independent of project proof source.

One public definition has one owner across the complete dependency graph.
Before adding or importing a sibling repository, inventory overlapping fully
qualified names and select the canonical provider. Consumers may keep proved
compatibility theorems, but must not redeclare the owned definition. A narrow
statement-vocabulary module is appropriate for internal consumers only when it
does not violate the Palomar Challenge rule; Challenge itself must state its
type directly over exact Mathlib constants.

Before adding code, choose the declaration owner. Put a theorem/function in the
Mathlib candidate layer when it is independent of the project and suitable for
an upstream library; record its proposed destination and readiness in
`MATHLIB_PORTING.md`. Put project-reusable but headline-specific code in a
helper module. Keep route-specific lemmas with their proof branch. Do not place
reusable utilities in the final assembly or public facade.

Aim below 500 lines per Lean module and 300 lines per Python module. The public
architecture check hard-fails at 900 Lean lines and 450 Python lines. Split
earlier when a file mixes roles, imports unrelated branches, or makes focused
builds expensive.

Check the source size, role and import fan-out before a nontrivial edit.
If a result is likely to need several helpers, isolate the cluster from the
start. Avoid adding exploratory families to a central bridge. If an import
cycle appears to require an exception, draw the cycle and look for a shared
definition that can move inward. Never bypass the project's hard limits.

If a focused build times out, inspect the failing phase, reduce the import
closure or split the new proof further before adding more work. Keep
recursive axiom inspection in a separate audit target. Where reproducibility
matters, distinguish a cached run from a clean build.

Use the dependency report to minimize transitive dependents of volatile proof
modules. A high-fanout stable helper is acceptable only when its interface is
small and deliberately stable. Record any necessary layer exception and add a
test preventing accidental expansion.

After restructuring, build affected leaves first, then their assembly modules,
then the full project. Report architecture changes as bookkeeping unless they
also compile a new proof-graph edge.
