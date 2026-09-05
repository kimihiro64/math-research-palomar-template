# Lean authoring and review

## Preflight

Before a Lean edit, name the hard theorem reduced by the change. Inspect the
exact owner module, declaration signature, namespace, universe parameters,
implicit arguments, and hypotheses for every nontrivial reused fact.

Use narrow imports. Keep imports sorted, unique, resolvable, and nonredundant.
Do not import an umbrella module merely to discover names or gain tactics.

Before creating a project helper, ask whether its statement mentions any
headline-project object. If not and it has general library value, maintain it
as a Mathlib candidate under `<Namespace>/Mathlib/`. Candidate files mirror
their proposed upstream paths, use upstream namespaces rather than the project
namespace, carry Mathlib-style copyright/licence/author and module docs, and
import only narrow Mathlib/Core modules or other candidates. Record every real
candidate in `MATHLIB_PORTING.md`.

## Source policy

- No project-local `axiom`, `admit`, `native_decide`, bodyless `constant`, or
  `opaque` proof shortcut.
- Keep discovery commands and tactic suggestions out of committed sources:
  `#check`, `#print`, `#eval`, `#reduce`, `exact?`, `apply?`, `simp?`, `rw?`,
  `aesop?`, and `library_search` belong in disposable probes.
- The only release-time `sorry`s are the deliberate Challenge statement holes.
- Both Challenge and Solution set `autoImplicit` to false. Challenge imports
  only exact Mathlib modules, and both advertised signatures use the same
  public constants supplied by exact direct providers.
- Prefer explicit types at coercion boundaries and explicit constructors for
  nested existentials, conjunctions, subtypes, and products.
- Generated certificates require a mathematical finite-cutoff theorem, a
  documented generator, exact coverage, and kernel verification.

## Module shape

Prefer one focused module per hard source theorem or tightly related cluster.
Do not grow a central or import-heavy file for exploratory work. If a proof
needs several helpers, create the focused module before the file becomes a
bottleneck.

## Linter migration and CI ordering

A new child starts with zero lint debt and should fix findings directly. When
enabling Batteries linting on a mature child, classify every existing finding
before accepting a declaration-level `scripts/nolints.json` migration baseline.
Require nonempty two-string rows, unique linter/declaration pairs, and an
explicitly reviewed linter-class set; never disable a useful linter globally.
The pinned update driver writes the current module's baseline before reporting
that module's findings as failure, so do not run update across multiple default
targets and assume it aggregated later modules.

Once `lintDriver` exists, Lean Action's auto-configuration may run `lake lint`
even when `build: false`. Setup-only invocations must set both `build: false`
and `lint: false`. The build job owns the fail-fast order: dependencies ready,
boundary audit, complete `lake build`, then `lake lint`. A clean linter exit is
admissible only for the intended project-owned modules.

## Verification loop

1. run the public Lean source policy scan;
2. build a changed Mathlib candidate independently, then the smallest consuming
   project module;
3. scan the changed dependency closure for forbidden placeholders and axioms;
4. update the proof graph only after the build succeeds;
5. run the full build and `lake lint` before a checkpoint or release;
6. run the pinned Comparator when a boundary declaration or type-affecting
   import changed.

A successful build does not prove statement fidelity, absence of assumptions in
dependencies, or mathematical significance. Audit those separately.
