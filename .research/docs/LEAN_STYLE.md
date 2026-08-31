# Lean authoring and review

## Preflight

Before a Lean edit, name the hard theorem reduced by the change. Inspect the
exact owner module, declaration signature, namespace, universe parameters,
implicit arguments, and hypotheses for every nontrivial reused fact.

Use narrow imports. Keep imports sorted, unique, resolvable, and nonredundant.
Do not import an umbrella module merely to discover names or gain tactics.

## Source policy

- No project-local `axiom`, `admit`, `native_decide`, bodyless `constant`, or
  `opaque` proof shortcut.
- Keep discovery commands and tactic suggestions out of committed sources:
  `#check`, `#print`, `#eval`, `#reduce`, `exact?`, `apply?`, `simp?`, `rw?`,
  `aesop?`, and `library_search` belong in disposable probes.
- The only release-time `sorry`s are the deliberate Challenge statement holes.
- Prefer explicit types at coercion boundaries and explicit constructors for
  nested existentials, conjunctions, subtypes, and products.
- Generated certificates require a mathematical finite-cutoff theorem, a
  documented generator, exact coverage, and kernel verification.

## Module shape

Prefer one focused module per hard source theorem or tightly related cluster.
Do not grow a central or import-heavy file for exploratory work. If a proof
needs several helpers, create the focused module before the file becomes a
bottleneck.

## Verification loop

1. run the public Lean source policy scan;
2. build the smallest changed module;
3. scan the changed dependency closure for forbidden placeholders and axioms;
4. update the proof graph only after the build succeeds;
5. run the full build before a checkpoint or release.

A successful build does not prove statement fidelity, absence of assumptions in
dependencies, or mathematical significance. Audit those separately.
