---
name: mathematical-research
description: Investigate a live mathematical obligation through source study, proof-route design, falsification, and numerical evidence. Use for theorem research and brainstorming before or alongside formalization; do not use to claim unverified results or package a release.
---

# Mathematical Research

Read `.research/docs/RESEARCH_METHOD.md` and
`.research/docs/LITERATURE.md`, then validate the goal, live obligation, current
work, proof graph, term registry, branches, and literature ledger.

Restate the live target with its full quantifier signature. For an existing
source, read the primary theorem, definitions, proof dependencies, and scope
qualifications before proposing a route.

Generate a small number of mathematically distinct routes. Each route needs a
named invariant or mechanism, exact missing lemma, forward consumer edge,
falsification test, likely worst cases, and stopping condition. Activate only
one route at a time.

Before numerical work, record the theorem quantifiers and evaluator domain side
by side. Test boundaries and transitions. Stop on a counterexample; do not
silently weaken the theorem. Record numerics as evidence only.

Advance the proof graph only for a verified theorem edge or discharged live
hypothesis. If the next step needs genuinely new mathematics, stop with the
exact missing fact rather than producing wrappers or infrastructure.

When a published intermediate estimate appears too large for the advertised
theorem, stop before replacing the proof route. Trace every earlier case split,
range restriction, and “may suppose” reduction in the source, record the full
inherited hypothesis set beside the formal obligation, and separate any omitted
outer case into its own node. An isolated displayed inequality is never an
unrestricted theorem interface unless the source explicitly says so.
