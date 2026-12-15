---
name: finite-certificates
description: Design, generate, and replay large bounded Lean certificates using compact row data and reusable kernel-checked assemblers. Use whenever a proof requires many finite witnesses, modular residues, interval rows, primality checks, or computation traces; do not use for genuinely unbounded analytic arguments.
---

# Finite Certificates

Read the live obligation, the exact consumer theorem, and the project's Lean
style and proof-architecture guidance before designing certificate output.

## Establish the finite domain first

Give the proof that every unresolved case lies in the proposed finite set.
Name the cutoff theorem, its endpoint conventions and the argument covering
the complement. For a statement already quantified over a finite set, identify
that set and prove that the enumeration covers it. Connect this reduction
to the exact consumer before designing a certificate format, generating
rows or timing an assembler.

For example, if the analytic theorem covers every integer $n>N$ and the
claim starts at $n=2$, the remaining set is $2\le n\le N$. The endpoint
$N$ still needs coverage when $N\ge2$. A search with a configured limit of
$N$ supplies no such reduction. If the cutoff is missing, return to the
[mathematical argument](../mathematical-research/SKILL.md). Preserve a
useful diagnostic separately.

## Required architecture

Build the non-generated certificate interface before generating data. Define a
small row or chunk type, its local validity predicate, composition/append
lemmas, an ordered coverage predicate, and one reusable assembler that derives
the exact consumer theorem from valid covering rows.

Generated source must primarily contain compact data plus one bounded validity
proof per row. Do not generate one file or one independent proof per witness,
repeat the same branch tree for every bounded value, or duplicate large state
literals when a list, `Fin`-indexed family, array, computable owner function,
recursive trace, or checkpointed row can be checked once and reused.

Handle exceptional expensive witnesses in shared replay rows. Prove the row
property once, derive individual consequences by membership only when an
existing consumer requires their names, and keep those wrappers cheap. Never
rerun the expensive computation independently for every wrapper.

For chained computations, store each transition input once. Assemble several
steps through a generic recursive trace and retain only enough checkpoint
states to bound elaboration memory and support CI sharding. Keep logically
independent certificate families as separately cacheable targets.

## Pre-generation gate

Generate and build one representative row before producing the full family.
Measure its source bytes, declaration count, elaboration time, peak memory, and
kernel replay behavior, then project those quantities over the full domain.
Compare at least the compact-row design against the naive per-witness design.
If the compact encoding causes quadratic lookup or reduction, change the data
structure or row size; do not fall back automatically to emitted proof
branches.

Stop and redesign before full generation when the projection implies thousands
of near-identical modules, hundreds of megabytes of repeated proof syntax, or
replay units too large for the intended CI runner. File count and chunk size
are engineering parameters, not mathematical declarations.

## Soundness and provenance

Keep the generator deterministic and test the schema, domain cardinality,
boundary rows, uniqueness, complete coverage, and semantic hash. Preserve the
source archive identity and any independently checked manifest. Generated data
is not a proof until Lean checks the row validity and the generic assembler
checks coverage.

Do not use project-local axioms, `sorry`, `admit`, `native_decide`, bodyless
constants, opaque proof shortcuts, or unchecked external residue claims. Use
kernel-replayable arithmetic and inspect the final theorem's axiom surface.

## Work and migration order

Finish reusable assemblers and all other non-certificate Lean obligations
before spending work cycles on full replay. Certificate builds may run in CI
while independent source work continues; local builds are diagnostic and must
not block source implementation.

When replacing an existing verbose certificate, preserve the old generated
family until the compact replacement exports the exact consumer declarations
and replays successfully. Switch imports first, verify coverage and axioms,
then remove the obsolete family in a separate reversible commit. Never delete
build caches to make room without explicit authorization and a verified disk
diagnosis.

Run focused row builds before family aggregation. In CI, shard by stable row or
certificate family, preserve build artifacts between stages when practical,
and run the final consumer only after every row and coverage module succeeds.
