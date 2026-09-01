# Mathematical research method

## Intake

Translate the problem into five separate records before proposing a route:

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

## Numerical truth gate

Before formalizing a proposed inequality, write:

```text
Theorem quantifiers: ...
Evaluator domain:    ...
Included families:   ...
Omitted tail proof:  ... or none
```

Test boundary cases, transitions, suspected extrema, degenerate parameters,
and a regime large enough to reveal asymptotic failure. Record the first
counterexample or worst case and the exact code revision. If the tested domain
does not match the theorem, the experiment cannot support it.

## Proof progress

An action is `proved` only when it adds a verified theorem edge, improves a
constant used by the live route, or discharges a live hypothesis without adding
a new assumption. Computation is `evidence`. Definitions, refactors, exact
rewrites, infrastructure, and state updates are `bookkeeping`.

Stop when the current objects cannot establish the next theorem without a new
mathematical fact. Name that fact precisely rather than building plumbing around
it.
