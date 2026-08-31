# Proof and code architecture

## Dependency direction

Organize the project as a directed acyclic graph with stable, reusable modules
inward and volatile theorem assembly outward:

```text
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

## Declaration ownership

Choose the owner before coding:

- reusable or conceptually general theorem/function → `Helpers/`;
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
