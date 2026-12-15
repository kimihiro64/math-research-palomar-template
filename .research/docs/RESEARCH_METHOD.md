# Mathematical research method

## Intake

Before proposing a route, identify the following in the existing records.

1. exact informal statement with every quantifier and hypothesis;
2. notation and definition registry;
3. source-alignment status and known divergences;
4. completion test and strongest explicitly excluded claim;
5. one live obstruction that would strictly reduce the final goal.

For an existing source, read the theorem, definitions, proof dependencies, and
nearby qualifications. Do not infer a result from an abstract, filename, search
snippet, or secondary paraphrase when the primary source is available.

If an intermediate displayed estimate appears incompatible with the final
theorem, trace backward through every case reduction, range restriction, and
“may suppose” step before changing routes. Record inherited hypotheses beside
the formal obligation and model any omitted outer case as a separate proof
node; never generalize an isolated display beyond its source range.

## Choose the first proof step

Trace the required conclusion back to its first unproved mathematical
input. In a generated project, `python .research/tools/research_state.py target`
shows the recorded dependencies. Inspect the actual declaration, definitions,
implicit assumptions and use sites. The [proof review](../../.agents/skills/mathematical-research/references/proof-review.md)
illustrates how to detect a circular argument and account for a real reduction.

For a full proof use the [coverage check](../../.agents/skills/mathematical-research/SKILL.md#cover-the-whole-claim)
before selecting a family. Keep the original domain in view and test
the hardest missing step across it. If cases are needed, record how
every branch will be handled and how to recover the conclusion.
A special case by itself can test an idea without advancing the proof.

## Choose a contribution

Use [research triage](../../.agents/skills/research-triage/SKILL.md) to
compare prior work, mathematical interest and the concrete use of a proposed
result. Preserve the distinction between original mathematics and new formal
coverage of a known result. For desk work, read the
[Left to Solve workflow](../../.agents/skills/left-to-solve/SKILL.md) before
requesting an assignment.

## Brainstorming

Generate genuinely different proof mechanisms, not cosmetic rewrites. For each
route record:

- its proposed invariant or monotone quantity;
- the precise lemma it would need;
- how that lemma enters the forward proof graph;
- its likely worst cases;
- a falsification test;
- the stopping condition.

Rank routes by mathematical leverage, source fidelity, falsifiability, and the
distance from existing library lemmas. Keep speculative branches separate from
the one active route.

## When an estimate stalls

Write the complete signed conclusion with each input substituted. Cancel
identical terms and find the first relaxation that loses the required scale.
[Earlier, Together, Inside](../../.agents/skills/earlier-together-inside/SKILL.md)
shows how to change the order of the argument, preserve joint structure,
or enforce a constraint in the counting object. For a proposal involving
shared arithmetic labels, use the [tensor guide](../../.agents/skills/arithmetic-tensor-geometry/SKILL.md)
to test the representation and quantify its cost.

## Numerical truth gate

Before formalizing a proposed inequality, write:

```text
Theorem quantifiers: ...
Evaluator domain:    ...
Included families:   ...
Omitted tail proof:  ... or none
```

Test boundary cases, transitions, suspected extrema, degenerate parameters,
and representative large inputs. A finite search cannot establish asymptotics.
Test every admitted layer or justify any omitted contribution by a proved
tail estimate. A partial diagnostic can still help find a counterexample
if checked against the original expression. Record the first
counterexample or worst case and the exact code revision. If the hypotheses differ,
repeat the test on the correct domain before drawing a conclusion.

## Proof progress

An action is `proved` only when it adds a verified theorem edge, improves a
constant used by the live route, or discharges a live hypothesis without adding
a new assumption. Computation is `evidence`. Definitions, refactors, exact
rewrites, infrastructure, and state updates are `bookkeeping`.

Name the exact missing fact and the proof step that would use it. When
continued work is authorized, return to the last valid comparison and test
another mechanism. A failed relaxation only rules out that relaxation.
After a genuine reduction, formalize the edge or record the concrete
formalization blocker before accumulating more diagnostics.
