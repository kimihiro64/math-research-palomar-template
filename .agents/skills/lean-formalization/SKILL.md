---
name: lean-formalization
description: Formalize a named live obligation in Lean with narrow imports, focused modules, source fidelity, and kernel-checked progress. Use for Lean proof design, implementation, repair, and dependency audits; do not use for numerical exploration or merely cosmetic refactors.
---

# Lean Formalization

When `math_research` is connected, follow the [MCP build guide](../../../.research/docs/MCP.md#check-a-module-or-project).
Use `project_status` to confirm the project. After the source and dependency
checks below, prefer `lean_build_module` for a supported tracked module.
Poll `job_status` until successful and inspect the artifact before checking
a consumer. Use the project's normal driver for full builds and audits.

## Choose a target

Use the [hard-theorem review](../mathematical-research/references/proof-review.md)
before editing. Confirm the correct build root, package, module and exact
theorem. Identify the first unproved input, the definitions and fields it
uses, and the declaration that consumes it. Preserve pre-existing changes.
Do not switch to an experimental project or add a dependency simply to
make a proof easier to import.

In a generated project, read `.research/docs/LEAN_STYLE.md` and run
`python .research/tools/research_state.py target`. Confirm which objects
actually exist. When the graph still contains a planned name, inspect the
source before treating it as a compiled theorem. For a new estimate, use
the [numerical truth check](../mathematical-research/SKILL.md) first.

Before formalizing a restricted branch of a full proof, run the
[full-proof check](../mathematical-research/SKILL.md#cover-the-whole-claim).
Compare the actual Lean hypotheses of both cases with the proposed
case distinction and identify the declaration that will combine them.
If a legal input falls between them, address that gap first.

## Reuse external proofs responsibly

For a library import, record the pinned package, module and declaration.
For copied or adapted code, also check the license at that revision,
identify the upstream author and file, retain required notices and mark
changes as required. Credit the underlying mathematical argument separately.
If redistribution rights are uncertain, leave that code out and continue
with an independent proof where possible. See the
[literature workflow](../../../.research/docs/LITERATURE.md).

## Make one proof change

Before editing, inspect the target file's size and role plus every reused
declaration's exact owner, signature, namespace, and hypotheses. Prefer a new
focused module for a hard theorem or helper cluster. Use narrow, sorted,
nonredundant imports. If several lemmas are likely, start in a dedicated
module. Use [proof architecture](../proof-architecture/SKILL.md) for file size
and dependency limits.

Classify every new reusable declaration before editing. If it is independent
of the project's headline objects and plausible Mathlib material, place it in
`<Namespace>/Mathlib/`, write it in its eventual upstream namespace, add it to
the candidate facade and `MATHLIB_PORTING.md`, and build that candidate module
before any consuming project module. Do not let a candidate import project or
third-party source merely to simplify the current proof.

Do not add project-local axioms, `admit`, `native_decide`, bodyless constants,
opaque proof shortcuts, or `sorry` outside the deliberate Challenge statement
surface. Keep discovery commands and tactic suggestions in disposable probes.

For aliases carrying order or other typeclass instances, inspect elaborated
parameters and prove the intended direction. A type ascription can leave a
different instance in use. Check namespace resolution in the destination.
After generalizing a fixed parameter, scan both the statement and the proof
for stale literals. Recheck the consumer with the actual dependency objects.

## Verify the change

1. Inspect the complete changed files for placeholders, discovery commands
   and hidden assumptions. In a generated project, run
   `python scripts/check.py --profile fast` from the root. The source check
   does not compile anything.
2. Build the smallest changed module with the project's pinned setup. For a
   Lake project this is typically `lake build MyProject.Proof.MyLemma`, with
   the actual module name substituted. Respect a project's offline build
   instructions. Check the exit status and expected output before building
   anything that depends on it.
3. Rebuild the immediate consumer. Inspect the assumptions of the exact
   result in a separate audit target. Keep recursive `#print axioms` queries
   out of proof modules. Then run the required project build, linter and
   release checks for the current scope.
4. Check both versions of the diff and any new source files. For example,
   from the project root in a shell that supports single quotes, run the
   following commands. Inspect each result before continuing.

```sh
git status --short --untracked-files=all
git diff --check
git diff --cached --check
git diff -- '*.lean'
git diff --cached -- '*.lean'
git ls-files --others --exclude-standard -- '*.lean'
```

Read the new files from the last command as well. A normal diff omits
untracked files. Compare changed theorem types, proof bodies, new structure
fields, definitions and actual arguments at call sites. A short application
of a previously proved lemma can be substantive. A long proof can still
assume the very estimate it claims to establish.

If the build times out, distinguish resource failure from a rejected proof.
Inspect imports, isolate new work and retry a focused check. A warm-cache
success alone says little about a clean build. Report the exact command
and outcome. A module split is maintenance. Credit a proof only for the
checked implication it establishes.

## Audit an advertised theorem

For every Palomar boundary edit, require `set_option autoImplicit false` in
both `Challenge.lean` and `Solution.lean`. Challenge may import only exact
`Mathlib.*` providers. Spell both advertised types over the same public
constants; a project alias on one side and its unfolding on the other is not an
acceptable match. Run the fast boundary linter before any long build and the
pinned Comparator as soon as both compiled boundary artifacts exist.

For an external Challenge, check the advertised predicate using its own
definitions and audit the exact proof's axioms. Compare reachable fixed
definitions with the pinned structural checker, including universes and binder
metadata. Reserve Comparator's definition list for intentional holes. Keep
fixed definitions out of it. Distinguish local replay from hosted verification.
