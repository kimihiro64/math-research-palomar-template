---
name: mathematical-research
description: Investigate a mathematical claim, trace an argument to its first unproved input and test a route before formalization. Use for proof planning, difficult estimates, counterexamples and numerical checks.
---

# Mathematical Research

State the live target in one sentence. Include the quantifiers, hypotheses,
domain and conclusion. If a proof already exists in part, name its exact
declaration and owner. For an open choice of problem start with
[research triage](../research-triage/SKILL.md).

## Start with the actual problem

Confirm the intended repository, working tree, build root and proof branch.
A nested directory may belong to the parent build or be an independent
experiment. Keep the user's chosen boundary. Read the current handoff,
statement and necessary definitions first. Preserve unrelated edits.

In a generated project, run `python .research/tools/research_state.py target`
from its root. Check the active branch, live statement and planned use against
the actual sources. The report follows recorded dependencies. It cannot
discover an assumption hidden in a definition. Outside the template, work
directly from the theorem and its proof.

## Record sources as you use them

Follow the [literature workflow](../../../.research/docs/LITERATURE.md).
Record the author, stable identifier, version and exact theorem or page.
State which step uses it and what you changed. Distinguish the original
result from later expositions and implementations. Before copying text,
code, figures or data, check the applicable license or permission and
retain required notices. If reuse rights are unclear, cite the source
without redistributing the material.

## Hard-theorem gate

Before a proof edit, follow the desired conclusion back to the first
unproved mathematical input. Expand definitions, hypotheses, structure
fields and instance arguments. Ask **what would this edit let the caller
prove without assuming it?**

- Write the exact missing implication and its first use. Identify which
  hypotheses the original objects actually supply.
- Prefer proving that implication, deriving one of its necessary inputs, or
  establishing a strictly stronger bound on the required range. A useful
  intermediate theorem has a named caller and leaves a smaller explicit gap.
- Test for circularity by expanding any new assumptions. If the same missing
  estimate comes back as a field, a new predicate, an imported assumption or
  an equivalent reformulation, it remains open. A final composition counts
  only when its inputs have independent proofs.
- Distinguish a new exact decomposition that exposes a route from evidence
  that the decisive inequality improved. See the
  [worked proof review](references/proof-review.md).

## Test the mathematics before coding

For a published result, read the theorem, definitions, proof dependencies
and nearby qualifications. Carry earlier case splits and reductions into
every later display. Account separately for excluded outer cases. Preserve
the strongest applicable verified bounds when comparing alternatives.

Before formalizing a new inequality, cutoff, monotonicity claim, endpoint
family, density estimate or asymptotic objective, try to break it. Use a
direct computation, exact rational comparison or independent algebraic
check appropriate to the claim. Numerical exploration needs no Lean edit.

1. Put the theorem's quantifiers beside the evaluator's domain. Include
   admissibility predicates, first legal values, transitions, equality
   cases and likely extrema. Check the direction and normalization.
2. Include every layer admitted by the actual threshold. To omit a tail from
   a sign test, prove its bound and compare it with the available margin.
   Otherwise label the calculation partial. A runtime limit has no bearing
   on theorem scope.
3. Record the command or derivation, revision, tested range and worst case
   or first counterexample. A fixed choice of a hypothetical first failure
   cannot prove a universal contradiction. Search for a rule uniform in that
   parameter. Use [finite certificates](../finite-certificates/SKILL.md)
   only after establishing the finite domain.
4. If a legal input refutes a proposed lemma, preserve that witness and
   withdraw the lemma. Recheck a replacement against the original goal.
   If the test used different hypotheses, fix the test first. Keep
   experiments, cache data and search limits out of proof hypotheses.

## When the next step fails

For a stalled bound use [Earlier, Together, Inside](../earlier-together-inside/SKILL.md).
For constraints on shared arithmetic labels, test
[arithmetic tensor geometry](../arithmetic-tensor-geometry/SKILL.md).
For each distinct route, name the mechanism, its hardest implication, a
falsification test and the condition for abandoning that route. Pursue one
at a time.

Stop using an unsupported step. State the missing lemma, the evidence
available and what the caller needs. Continue authorized research from the
last valid comparison. Avoid building interfaces or convenient helper
families around an unproved source. After a real reduction, move the
[proof into Lean](../lean-formalization/SKILL.md) or identify the specific
formalization blocker.

Use existing project checks. Do not invent new locks, manifests or tracking
systems to handle a mathematical difficulty. Correct a stale record within
scope and return to the proof. Keep maintenance separate from progress.

When a substantive mistake changes the argument, record the trigger,
the check that would have caught it, the invalid move and its replacement
in the existing project notes. For repeated failures add a small regression
or a decisive check at the point of use. Return to the affected step.
