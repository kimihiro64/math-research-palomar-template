# Proof and code architecture

## Dependency direction

Organize the project as a directed acyclic graph with stable, reusable modules
inward and volatile theorem assembly outward:

```text
Mathlib candidates
    ↓
Definitions
    ↓
Helpers
    ↓
Proof/<independent branch>
    ↓
Assembly
    ↓
public library root → Solution
```

- `<Namespace>/Mathlib/` owns project-independent mathematics maintained for
  eventual upstreaming. Removing the `<Namespace>/` prefix should leave the
  proposed Mathlib path. Candidate modules import only narrow Mathlib/Core
  modules or sibling candidates, use their eventual upstream namespaces, and
  never depend on project definitions, helpers, proofs, assembly, statement
  surfaces, or third-party project libraries. `<Namespace>/Mathlib.lean` is the
  candidate facade; `MATHLIB_PORTING.md` records destination and readiness.
- `Definitions/` owns mathematical objects, predicates, notation, and minimal
  structural facts. It imports no project helper or proof layer.
- `Helpers/` owns reusable mathematics and code independent of one headline
  proof route. It imports definitions, never proof or assembly.
- `Proof/<Branch>/` owns one logical route or hard theorem cluster. A branch may
  import stable inner layers but not a sibling branch.
- `Assembly/` composes proved branches into headline results. It should contain
  little new low-level mathematics.
- The root library is a thin export surface. `Challenge.lean` imports only the
  accepted statement trust surface; `Solution.lean` connects the root proof to
  the advertised declarations.

If two proof branches need the same declaration, move that declaration inward
to `Helpers/` after verifying that its statement is genuinely route-independent.
Do not solve sharing by importing one volatile branch into another.

Across project dependencies, each fully qualified definition has one canonical
owner. Before adding a sibling dependency, inventory collisions and decide
which package owns each shared object. Remove duplicate local definitions and
retain only narrow compatibility theorems when an older consumer API must be
preserved. Do not make an umbrella facade the owner merely because it is a
convenient import.

An internal statement-vocabulary module may provide a small stable interface
to several consumers. It must remain inward of proof branches and contain no
proof implementation. It cannot be imported by a Palomar Challenge: the
Challenge signature is written directly over exact Mathlib primitives, while
Solution duplicates that exact public type and connects it to the project
proof. Comparator, not source-text inspection, certifies the exported match.

## Declaration ownership

Choose the owner before coding:

- project-independent theorem/function suitable for a general library →
  `<Namespace>/Mathlib/`;
- reusable but project-specific theorem/function → `Helpers/`;
- core definition or notation → `Definitions/`;
- route-specific lemma → the smallest relevant `Proof/<Branch>/` module;
- theorem that merely combines already proved branches → `Assembly/`;
- public aliases and exports only → root facade or `Solution.lean`.

Avoid grab-bag files named `Utils`, `Misc`, or `Common` without a mathematical
role. Group helpers by concept and keep their interfaces narrow.

## Size and cohesion

Targets:

- Lean: split proactively around 500 lines; hard limit 900 lines.
- Python: split proactively around 300 lines; hard limit 450 lines.
- One hard theorem or tightly coupled theorem cluster per module.

Split earlier when a file mixes definitions, reusable helpers, branch logic, and
assembly; when unrelated imports appear; or when a focused build becomes slow.
Line count is a guardrail, not permission for an 899-line monolith.

## Rebuild blast radius

Run `python scripts/import_graph.py`. Review direct fan-in/fan-out and transitive
dependents. High transitive impact is acceptable for small, stable foundational
interfaces; it is a design smell for volatile proof modules.

Before editing a high-impact module, consider:

- moving the new theorem to a narrower outward module;
- splitting independent concepts;
- introducing a small stable interface module;
- importing exact owner modules instead of umbrella facades;
- keeping experimental work off the shared dependency spine.

After a dependency change, build leaf modules in topological order and confirm
that no cycle or sibling-branch import was introduced.

For a Mathlib candidate, build the candidate first and review it as if the
project did not exist: verify the proposed destination, imports, namespace,
generality, documentation, tests, naming, and licence header before building
the consuming project layer.
