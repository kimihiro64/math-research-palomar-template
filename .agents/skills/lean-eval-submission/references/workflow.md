# LeanEval submission workflow

## Evaluator model

The practical portability boundary is the generated evaluation workspace:

- Submission.lean is the authored entry point.
- Submission/**/*.lean is overlaid as a submission library.
- The benchmark supplies the challenge interface and its own dependency set.
- The submitter's lakefile may identify the problem during ingestion, but it
  does not make arbitrary local packages available during evaluation.
- Lake can compile every Lean source under the declared submission library.
  Therefore all shipped files must be valid in the pristine environment, not
  only files reachable from the entry theorem.

An empty Helpers.lean in another accepted repository proves only that its
wrapper needed no helper declarations. It does not imply that project-local
imports are magically present, nor does it imply that imports are forbidden.

## Closure and layout

For every local module A.B.C, place the copied file at
Submission/A/B/C.lean and rewrite imports of A.B.C to
Submission.A.B.C. Keep Mathlib, Lean, Std, ChallengeDeps, and other verified
platform imports unchanged.

The packager uses these invariants:

1. Every import is classified as platform, authored, or vendored.
2. Every vendored import resolves to exactly one regular UTF-8 source.
3. Module names and destination paths have no exact or case-folded collisions.
4. Imports are rewritten only at parsed source spans.
5. The recursive entry closure contains every emitted Lean module.
6. Validation scans every emitted Lean file as an independent build root.
7. VENDORED_MODULES.txt exactly equals emitted Lean modules minus explicitly
   authored helpers.
8. Planning is read-only. Writing uses a validated staging directory and a
   recoverable backup for explicit replacement.

The import reader covers the forms that caused real packaging failures:

- import A.B
- import A.B C.D
- public import A.B
- an import keyword followed by indented module lines

It masks nested block comments, line comments, and strings before parsing.
Unknown syntax or an unknown prefix stops the package operation.

Do not prune a pre-existing overlay when local execution is prohibited. Repair
the reported file directly, preserve the shipped set, and defer pruning until
the complete parser and validation workflow can run.

## Vendored dependency compatibility

Pristine evaluator settings can be stricter than upstream packages. A common
difference is autoImplicit=false. When a vendored declaration contains a free
type or expression identifier that upstream inferred:

1. Determine the inferred binder's type and implicitness from the declaration
   and its consumers.
2. Add the equivalent typed implicit binder.
3. Preserve all existing explicit positional arguments.
4. Search every consumer and confirm its call shape remains unchanged.

Examples of the failure class include a free type parameter in diagnostic
helpers, a free Expr parameter in an error constructor, and a misspelled or
implicitly inferred depth parameter. Do not repair these by making a new
explicit positional argument unless every caller is intentionally migrated.

Elaboration-time packages can also leak through tactics or attributes. An
unknown Architect-like prefix is not solved by deleting random sources. Find
all reachable imports from the prefix, identify the declarations actually
used, and vendor the exact compatible provider or remove the tactic dependency
from the proof. Keep compatibility declarations small and API-shaped.

## Placeholder and source policy

Separate three questions:

1. Does a source file contain a token such as sorry, admit, or axiom?
2. Does Lean warn about an unproved declaration?
3. Is that declaration in the advertised theorem's axiom closure?

The source audit answers only the first question and is intentionally
diagnostic. Error recovery can emit a placeholder warning even when no literal
placeholder exists at that line. Conversely, an unrelated vendored declaration
can compile with a warning without contaminating the submitted theorem. The
final comparator or explicit axiom audit decides theorem closure.

Do not invent ASCII-only, no-import, or no-umbrella-import rules from isolated
examples. Apply only requirements verified in the current evaluator.

## Resource control

If the maintained project succeeds only under a low Lake job count, assume the
evaluator can expose the same memory pressure. Submitters generally cannot
force the evaluator's global job count. Make the dependency graph itself safe:

1. Enumerate all expensive sibling module families in the submitted closure.
2. Measure or use existing cold-build evidence to classify them.
3. Add an acyclic import chain so family N+1 depends on family N.
4. Keep aggregator imports topologically consistent.
5. Mirror this serialization in both maintained and vendored source.
6. Remove local low-job forcing only after the source graph provides the needed
   ordering and local CI remains valid.

Serialization can increase critical-path time. Set timeouts from actual cold
runs. Raise every job that independently elaborates the heavy closure,
including comparators; increasing only the producer leaves the pipeline broken.

Long certificate jobs can produce no console output for extended periods. A
shift in the displayed task number after vendoring extra modules is expected.
Treat exit 143 at an exact service limit as timeout or termination evidence;
use surrounding logs to distinguish it from a compiler diagnostic.

## Challenge, Solution, and repository integration

For repositories using Challenge.lean and Solution.lean:

- Challenge.lean imports only Mathlib modules, states the public theorem over
  Mathlib primitives, and contains the deliberate challenge placeholder.
- Solution.lean imports the maintained implementation and proves the exact same
  declaration without placeholders.
- Add every new headline theorem to both surfaces.
- Ensure default Lake roots produce every olean later CI jobs assert exists.
- Keep source ledgers, provenance records, release versions, and research-paper
  exposition synchronized when repository policy requires them.
- Write the paper in completed mathematical voice; keep submission mechanics
  and transient status out of the manuscript.

Repository linters should either deliberately include the overlay in their
schema or deliberately exclude it. Do not leave a generated submission tree in
an accidental half-policy state. If a ledger covers maintained Lean sources,
add new maintained theorem modules to it; a generated overlay may have its own
exact vendored manifest.

## Full-log triage

For every completed evaluator run:

1. Save the complete job log.
2. Extract every failed build target.
3. Extract every error row and every warning originating in Submission/.
4. Assign each diagnostic an exact file and disposition.
5. Compare the log against the current immutable source commit.
6. Repair all independent source errors in one new commit when practical.
7. Repackage and validate the complete overlay.
8. Submit the new commit rather than trying to mutate or reopen an immutable
   failed attempt.

Do not rely on the tail of a log. A run can contain several independent
auto-implicit failures hundreds of lines apart. Do not treat downstream modules
as verified when an earlier provider failed to build.

An internal server error with no source diagnostic is an infrastructure event.
Check whether the service or dispatcher has recovered, then create a fresh
submission if the system does not expose a supported rerun action. A bot may
retry infrastructure failures, but do not assume that it will.

## Metadata

Before posting production metadata:

- Use the canonical GitHub repository URL format accepted by the form.
- Use the exact immutable commit containing the submitted overlay.
- Declare public or private visibility exactly as GitHub reports it.
- Use the exact problem identifier from the official problem page.
- Do not include a branch name where a commit SHA is required.
- Confirm the source repository and commit are accessible to the evaluator.

A canonical-repository rejection is a metadata error, not a proof error. A
visibility-mismatch rejection means the declared visibility and GitHub's actual
state disagree.

## Final sequence

1. Freeze proof and compatibility edits.
2. Run the packager in plan mode.
3. Inspect module counts, prefixes, and authored-module classification.
4. Write to a new destination or use explicit recoverable replacement.
5. Validate the emitted overlay and exact manifest.
6. Run cheap source, statement, and boundary checks.
7. Run the smallest representative Lean checks.
8. Start the full build and comparator only after code is complete.
9. Read the entire completed log.
10. Commit an immutable passing source state.
11. Verify canonical metadata and visibility.
12. Submit that exact commit.
