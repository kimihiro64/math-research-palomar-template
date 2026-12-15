# Math research template agent contract

The template publishes reusable methods and blank starter records. A generated
project keeps the working copies of those records and skills local. Never
commit live research, credentials, lease data or unpublished feedback here.

## Choose skills from the task

When someone asks to create or configure a research project here, read
[research-bootstrap](.agents/skills/research-bootstrap/SKILL.md) automatically.
For a problem-selection request use [research-triage](.agents/skills/research-triage/SKILL.md).
For other mathematical tasks, use the task table in
[the project instructions](.research/CHILD_AGENTS.md). Resolve skill links
from the repository root. Follow the matching guide without waiting for a
skill name. Reassess the choice when the work changes. Do not run a generated
project's state commands against the template's blank records.

For template maintenance, read the [skill index](README.md#choose-a-skill)
and [contribution guide](CONTRIBUTING.md). Keep the table, skill metadata
and generated project checks aligned. Skills do not authorize external actions.

## Optional project tools

If `math_research` is connected, read [the MCP guide](.research/docs/MCP.md)
when using it. Prefer `project_status` and supervised `project_check` for
template checks. Use `github_status` for a configured repository. For desk
work read the Left to Solve skill first. Use the user's chosen GitHub
connection. Resume with `lts_status` and
`lts_next`. A recommendation never authorizes a remote write. Keep local
server settings and private desk state outside the distribution. Test server
changes with `python tools/check_template.py --mcp` in the SDK environment.

When a change targets a public workflow, start with a clean checkout and
a new user's prerequisites. Do not substitute a maintainer's local settings
for a distributable feature. Document the ordinary setup in the README and
verify the advertised tools from a fresh project without inherited credentials
or config. Separate tool availability from authority to make a live change.

When designing a public integration, check whether a user's existing
client can provide the identity and perform the action. Never require
a second login or copy a maintainer's credential provider into the public
setup. Exercise the client handoff and direct-provider paths independently.

## First move

1. For project generation validate the selected configuration. Default to
   `.research/PROJECT.json` from `.research/PROJECT.example.json`. Use the
   extended `.research/PROJECT.palomar.example.json` for a planned release.
   Template maintenance itself needs no filled project record.
2. Read `distribution.json` before changing export behavior.
3. When creating a child, run the distribution audit before and after Git
   staging. A failed denylist check is a hard stop.

## Research skill consolidation

When consolidating practices, inventory relevant installed skills as well
as repository skills, their references and helper scripts. Before calling
the consolidation complete, match each source section to a destination
and a check, or record why it is specific to the original project. Do not
infer coverage from similar skill titles or valid metadata. Resolve any
unmapped behavior and test a realistic request in a fresh project.

## Fresh project plans

When changing starter plans or local state, inspect what a fresh project
actually receives. Never carry a previous project's assignments, permissions,
release decisions or work queue into a new project. Seed a blank plan tied
to the selected goal. Test the generated plan and state for inherited tasks
before distributing changes.

## Display math and sharp constants

When editing a mathematical guide, verify the precise coefficient assumptions
for each claimed extremum and test the limiting cases. Reject an exact loss
inferred from signs alone when magnitudes also matter. Use explicit weights
or state their allowed ranges. Before patching, use literal insertion and
reject standalone single dollar signs or unmatched display delimiters.
Repeat the display check on the saved guides before distribution.

## Distribution invariant

Never use GitHub template inheritance or clone this repository’s history into a
public child. A child is a new repository built from the `public/` allowlist.
Only after the public files are present may the ignored private layer be copied
into the working tree.

The following must never be tracked by a child:

- `AGENTS.md`, `PLANS.md`, `.agents/`, or `.research/`;
- internal plans, proof-state ledgers, AI instructions, handoffs, transcripts,
  local literature, or unsanitized template feedback;
- credentials, private remote URLs, local absolute paths, or user-specific
  configuration.

Do not trust `.gitignore` alone. Inspect `git ls-files` and the staged index and
reject every denylisted path before a first commit or push.

## Mathematical workflow

The private layer is authoritative for the live goal, obligation, terms,
branches, decisions, sources, and current action. The public Challenge/Solution
surface remains a placeholder until the advertised claims are installed
and audited. Palomar registration is optional.

- Preserve exact quantifiers and hypotheses.
- Before numerical work, record the theorem’s quantifier signature beside the
  evaluator’s domain.
- Numerics are evidence, never a universal proof unless a theorem has reduced
  the remainder to a bounded finite domain.
- Track one live obligation and one current action.
- Report `proved`, `evidence`, `bookkeeping`, and `open` separately.
- Never call a wrapper, refactor, restatement, generated format, or state update
  mathematical progress.

## Lean and Python

- Use the `proof-architecture` skill before substantial module design. Keep
  Mathlib candidates innermost, definitions and project helpers inward,
  independent proof branches isolated, and final composition outward so
  volatile changes have limited blast radius.
- Use the `finite-certificates` skill before designing or generating a bounded
  certificate family. Compact row data with reusable non-generated assemblers
  is the default architecture; per-witness files and repeated generated branch
  trees require a measured prototype proving that row assembly is infeasible.
- Put every genuinely project-independent declaration intended for eventual
  upstreaming under `<Namespace>/Mathlib/`, export it through
  `<Namespace>/Mathlib.lean`, and track its proposed destination in
  `MATHLIB_PORTING.md`. Candidate modules may import only narrow Mathlib/Core
  modules or sibling candidates; they may never import project definitions,
  proof code, assembly, statement surfaces, or third-party project libraries.
  Write candidate declarations directly in their eventual upstream namespace.
- Maintain `public/SIBLING_CAPABILITIES.md` as the declaration-level inventory
  of every known direct public child. Each entry needs a public repository,
  exact reviewed commit, toolchain, honest headline status, stable modules or
  declarations, and reuse caveats. Never include private obligations or dirty
  worktree results. New children must consult it before rebuilding a general
  result absent from Mathlib, then independently verify any borrowed source.
- No project-local `axiom`, `admit`, `native_decide`, bodyless `constant`, or
  `opaque` proof shortcuts.
- `sorry` is permitted only in the deliberate public Challenge sentinel; it is
  forbidden in solution/proof sources.
- Use narrow, sorted, nonredundant imports and focused modules.
- Public scripts must pass Ruff format/lint, strict MyPy, and Pytest.
- Core setup and audit scripts remain standard-library-only.

When a Python audit returns a heterogeneous `dict[str, object]`, every field
must be narrowed to its concrete type before `len`, iteration, indexing, or
attribute access. The trigger is any new report field or report consumer; the
required preflight is inspecting the producer annotation and adding a
`TypedDict` or explicit checked `cast`. Passing an unrefined `object` to a
collection operation is prohibited. Run strict MyPy before the full verifier,
and hard-stop on any report-field type error.

## Palomar claims

A green build or Comparator/NanoDa replay establishes only the recorded formal
relationship and axiom boundary. It does not establish source fidelity,
novelty, research significance, or expert review. Submission requires a public
GitHub commit identified by its full SHA and the current Palomar policy.

## Mistake prevention

For every substantive mistake, record a rule naming the trigger, required
preflight, prohibited action, and corrected action before resuming. If it
recurs, add a mechanical regression check. General rules belong here or in
`.research/docs/MISTAKE_PREVENTION.md`; project-specific rules belong in the
child’s ignored `CURRENT_WORK.json`.

When comparing delimiter-bearing command output in PowerShell, construct the
delimiter with an explicit character value or a double-quoted escape and first
require a sentinel to contain the intended code point. The trigger is any
comparison against tab-, newline-, or carriage-return-delimited output. It is
prohibited to encode PowerShell escapes such as `` `t `` inside single-quoted
strings and treat them as control characters. Use `[char]9`, `[char]10`, or an
equivalent verified double-quoted escape, assert the sentinel, and only then
compare the external command output.

When adding a negative content assertion, first search the intended artifact
for the proposed forbidden token and classify every occurrence. It is
prohibited to ban an ordinary governance word that the document must use to
state the rule. Target concrete secret formats, absolute local-path prefixes,
private field names, or structural violations instead, and run the focused
test before the broader verifier.

When inspecting an exact Git commit across multiple repositories, map every
SHA to its owning repository and run `git cat-file -e <sha>^{commit}` there
before `show`, `grep`, or `diff`. It is prohibited to resolve a sibling's
object from the current repository merely because both worktrees are local.
Use an explicit repository path for every object command and hard-stop on a
failed ownership preflight.

After editing a Python source or test, run Ruff's formatter check on that exact
file before any broad verification command. It is prohibited to use the full
orchestrator as the first formatting probe. If the focused check reports drift,
format only the edited file, rerun its focused test, and then resume the
fail-fast verifier from its first gate.

A Lean toolchain upgrade or Comparator failure triggers a direct diff against
the current known-good Robin1984 Palomar verifier before any new compatibility
design. It is prohibited to invent a replacement policy while that reference
exists. Port its reviewed pins and exact source/project toolchain assertions;
when upstream has no exact patch-release exporter commit, build the reviewed
same-minor source unchanged with the project's exact `ELAN_TOOLCHAIN`, run the
pinned local Comparator/NanoDa path, and hard-stop before push on any mismatch.

For TOML values containing regexes or backslashes, parse the changed TOML before
running any consumer. Never place regex escapes such as `\.` in a double-quoted
TOML string without TOML-level escaping; use a literal single-quoted string or
verified doubled backslashes.

When exporting a child, enumerate regular files against the explicit allowlist
and generated-artifact exclude list. Never recursively copy the whole `public/`
tree or trust `.gitignore` to keep formatter, test, build, or document caches
out of the child.
All public size and content audits must use the audited export set or actual Git
index, never every file in the ambient working tree. Keep a regression with a
large ignored artifact so this boundary cannot silently widen again.
This applies equally to source-policy, dependency-architecture, lint, paper,
and release gates: ambient recursive traversal is prohibited. Keep a regression
with an ignored private Lean file containing a deliberate policy violation and
prove that public verification neither reads nor reports it.
For pre-commit checks, that candidate set is tracked plus nonignored untracked
paths, intersected with existing regular files. Tracked deletions, directories,
and ignored private paths are not source inputs; regressions must cover both an
ignored violating source and a tracked deleted source.
Run each documented environment/setup command against the public skeleton and
classify every artifact it creates. Python `*.egg-info` and comparable setup
metadata must be ignored and excluded explicitly from the audited export set;
they may never be copied or staged, and each artifact class needs a regression.
Distribution walks must prune excluded cache/build directories before descent.
Recursively enumerating `.lake`, caches, build outputs, or packaging metadata and
discarding their files afterward is prohibited; keep a large excluded-tree
regression that proves its contents are not visited.

Multi-gate verification must be fail-fast. Use `python tools/check_template.py`
or inspect each exit code before launching the next command; never let a later
success mask an earlier lint, type, test, build, or audit failure.
After recurrence, every shell invocation with more than one external verifier
must check `$LASTEXITCODE` immediately after each verifier and exit on nonzero;
otherwise use one tool call per verifier. A later command's success is never
evidence that an earlier check passed.
Before claiming local/CI parity, enumerate every required CI command and map it
to the local fail-fast orchestrator. Language-specific suites such as Ruby
metadata tests may not be omitted merely because the validator itself ran.
Repository lifecycle validation must be content-based; owner-specific routing
assertions are prohibited once the workflow supports research-mode children.

Lean toolchain selection is a hard preflight. Before generating, upgrading,
building, linting, or validating the template or a child, read every governed
`lean-toolchain`, verify the latest stable release from the official Lean
releases, and compare the pins with the governing Robin repositories. Do not
invoke Lake or Lean on a stale or mismatched pin unless the user has recorded
an explicit exception. Update the template, generated dependency revision, and
active children together, then restart verification from dependency resolution.

Python development setup must be executable, not merely documented. When
`pyproject.toml` or its development extras change, create a fresh local virtual
environment and run the exact documented editable install. Do not rely on
implicit flat-layout discovery in a repository containing Lean, paper, data,
or documentation directories; declare the build backend and package set
explicitly, then require lint, typing, and tests to run from that environment.

Skill-validator environments require dependency preflight. The trigger is any
invocation of a skill validator or generator that imports third-party Python
packages. Before invocation, inspect its imports and prove the selected single
Python executable provides them, for example through `python -m pip show`.
It is prohibited to infer dependency availability from the runtime path or
workspace bundle alone. Use the repository environment or an isolated
dependency installation, and hard-stop before validation when an import is
missing.

Persistent repository location is a hard boundary. Before creating or moving a
template or child, resolve the path and require its parent to be `C:\Code` on
Windows. Do not create long-lived repositories in Codex `outputs`, `work`, or
temporary directories. The child generator must reject an out-of-root target,
and relocation succeeds only after source disappearance plus matching Git
HEAD, remotes, and status at the destination have been verified.

The first child commit must be mathematically relevant. Generate without a
commit by default, inspect the staged Challenge/Solution and Comparator surface,
and reject the generic arithmetic fixture mechanically. The first history entry
may contain the exact theorem statement or a clearly project-specific research
placeholder, but never the template's `n + n = 2 * n` example or its helper
identifiers.

When replacing a complete bootstrap declaration, inspect the whole changed
file and scan for every obsolete declaration name before building or staging.
A partial body replacement that leaves an old theorem header is a hard stop;
replace the entire declaration block and require the new declaration exactly
once.

Every exported shell script must enter a generated child's Git index as mode
`100755`. The trigger is any added or copied public `*.sh` file. Before the
child's first commit, enumerate `git ls-files --stage -- '*.sh'` and reject any
other mode. It is prohibited to rely on NTFS permissions, the parent index, or
an explicit Bash invocation as the mode-preservation mechanism. The generator
must stage the audited export, apply `git update-index --chmod=+x` to every
exported shell script, and keep a regression test against the generated index.

Generated smoke-test cleanup must prove containment. The trigger is any
recursive deletion in a generated test or reusable script. Resolve the system
temporary root and run-specific target, require a strict descendant with the
expected unique name prefix, and hard-stop on any mismatch. It is prohibited
to recursively remove a concatenated, unresolved, or broadly named path.

The doc-gen4 workspace must cover the generated project's dependency closure.
The trigger is any public dependency change or documentation build. Before a
long build, compare every root Git package identity and revision against
`public/docbuild/lake-manifest.json` and require exactly one `../` path entry
for the root project. Building the docs target from the repository root or
shipping a stale auxiliary manifest is prohibited. Regenerate it from
`docbuild`, run the fast closure linter, and build the docs target there.

Reusable release PowerShell must state and test its runtime support. The
trigger is any change to public release, documentation, licensing, or generator
scripts. Run the focused smoke test under Windows PowerShell 5.1 and PowerShell
7 when both are available. Do not use modern-only .NET overloads such as
two-argument `String.Contains` in cross-version scripts; use a compatible API
and require both producer and consumer paths to pass.

Mathlib cache acquisition must be single-pass. The trigger is any workflow or
script that runs both `lake update` and `lake exe cache get`. Require
`MATHLIB_NO_CACHE_ON_UPDATE=1` on the update step, and prohibit an implicit
Mathlib cache scan immediately followed by the explicit cache command. Keep
the explicit cache acquisition as the one authoritative pass.

Public-skeleton tests have `public/` as their repository root. The trigger is
any focused invocation of a test under `public/test/` from the research template
worktree. Inspect its imports and require the working directory to expose the
public `scripts` package exactly as a generated child would. Running such a
test from the research template root and treating an import failure as a product
failure is prohibited. Run it from `public/` or from an audited disposable
child, then run the template orchestrator for distribution-level coverage.

Palomar submission routing must have local/CI parity. The trigger is any README
or CI submission-link change. Before push, the public fast profile must require
`https://submit.palomar-registry.org/` in README and reject the retired Palomar
issue-form path across public Markdown. A workflow-only assertion is
prohibited. Keep the same source-only check in generated children and require
the final staged fast profile to pass.

Git-backed checker tests require a repository fixture. The trigger is any unit
test that invokes public candidate discovery or another Git-index-based policy
check. Initialize the temporary directory as a Git repository and create the
intended tracked, ignored, or untracked state first. Calling the checker on a
plain temporary directory and treating Git's missing-repository error as
product behavior is prohibited; build the minimal repository fixture and then
assert the policy result.

Repository-root recursive diagnostics must prune before descent. The trigger is
any search across a worktree containing `.git`, `.lake`, virtual environments,
or caches. Use the Git index, bounded roots, `rg` exclusions, or a top-down walk
whose candidate count already excludes those directories. Running
`Get-ChildItem -Recurse` from the repository root and filtering excluded paths
after enumeration is prohibited.

Tracked Markdown policy scans must ignore setup artifacts. The trigger is any
CI assertion over required or retired public-document links after dependency or
tool setup. Enumerate Markdown only from the Git index, compare ASCII policy
literals as bytes, and keep a regression containing an untracked non-UTF-8
Markdown file. Ambient candidate scans and UTF-8 decoding of unrelated
generated files are prohibited for this commit-policy check.

Lean release archives require root licensing. The trigger is any generated
child build archive or release-packaging change. Create the final compressed
archive, normalize its listed entry paths after rejecting absolute paths and
parent traversal, and require exactly one root `LICENSE`, one root
`LICENSING.md`, the expected licensing bundle, and the advertised compiled
artifacts. Inferring archive contents from a staging-script success or accepting
only nested project licence copies is prohibited. Copy the canonical project
files into the build-tree root immediately before archiving and keep both a
staging regression and an archive-level CI assertion.

Palomar boundary declarations require exact elaboration controls. The trigger
is any creation, edit, import pruning, or review of `Challenge.lean`,
`Solution.lean`, or their Comparator declaration list. Before a build, parse
both boundary files, require `set_option autoImplicit false` in each, require
every Challenge import to be an exact `Mathlib.*` module, and enumerate every
Challenge/Solution declaration pair from `comparator.json`. It is prohibited
to import project or sibling modules from Challenge, rely on a transitive
provider for a constant in an advertised type, or accept visually identical
source text or a green Lean build as type-equality evidence. Import the exact
Mathlib provider directly on both boundaries wherever the public type uses it,
spell both declarations over the same public constants, run the fast boundary
linter before the long build, and run the pinned Comparator/NanoDa check at the
earliest point where both compiled boundary artifacts exist.

Direct Python entrypoints must preserve package imports after module splits.
The trigger is moving code from a script that is invoked both as
`python scripts/name.py` and as `scripts.name`. Before accepting the split, run
the exact documented direct command and import the module from the repository
root. It is prohibited to assume direct script execution places the repository
root on `sys.path`. When `__package__` is empty, add the resolved repository
root before package imports, preserve normal package imports otherwise, and
require tests for both entry modes.

Generated token replacement must preserve source ordering invariants. The
trigger is adding or sorting imports, keys, or declarations that mix fixed text
with a namespace or identifier replaced during child generation. Before
accepting the template order, generate a concrete child whose replacement
sorts on the opposite side of the fixed token and run the public linter there.
It is prohibited to assume an order valid for `PalomarTemplate` remains valid
for every generated namespace. Avoid the mixed ordering dependency where
possible; otherwise sort after replacement and require the generated-child
regression to pass.

Pure CLI unit tests must not depend on repeated nested runtime spawning. The
trigger is a test suite receiving inconsistent child-process exit statuses for
the same deterministic CLI case while isolated reruns pass. Before changing
the product, rerun the exact case and inspect its captured error stream. It is
prohibited to retain many subprocess assertions that hide their diagnostic and
make platform process startup part of a pure parser test. Call the CLI entry
function in-process with isolated argument arrays and captured output/error
streams, assert its returned status, and reserve an external process for one
separate entrypoint smoke test when needed.

Lean lint claims require an executable Lake lint driver. The trigger is adding
or retaining `lake lint` in a local or CI gate. Before treating that gate as
coverage, inspect the root Lakefile for a compatible `lintDriver` and run the
exact command under the pinned toolchain. It is prohibited to infer linting
from a successful build or from a CI action default when Lake reports builtin
linting disabled. Configure the reviewed `batteries/runLinter` driver and
project lint options, then require both `lake build` and `lake lint` to succeed.

Lean Action setup must not auto-run lint before project objects exist. The
trigger is any public workflow using `leanprover/lean-action` after a
`lintDriver` is present. Before push, inspect the pinned action's independent
`build` and `lint` inputs at every invocation. It is prohibited to assume
`build: false` disables auto-configured linting or to let the action own an
implicit build/lint order. Set `build: false` and `lint: false` everywhere,
then run explicit `lake build` followed by explicit `lake lint` in the build
job; keep a generated-child regression that checks all invocations and order.

A sibling capability pin and its regression marker are one atomic update. The
trigger is any change to a reviewed commit in `public/SIBLING_CAPABILITIES.md`.
Before editing, search tracked template source and tests for the exact old SHA
and classify every occurrence. It is prohibited to update only the catalog and
wait for the template suite to discover a stale exact-SHA fixture. Replace the
catalog row and its corresponding regression expectation in the same patch,
run the focused test, and then run the full staged template verifier.

## Supervised commands

When changing subprocess containment, test attachment on the target OS with
a worker waiting for permission to start. Use a unique local Job Object
name on Windows. Do not assume a binding accepts a null name or let a
worker run after attachment fails. Verify both a normal exit and descendant
cleanup on cancellation, timeout and server shutdown.
When testing cancellation, inspect the explicit job status, confirmed process
exit and a descendant-side signal. Do not infer success or cleanup from the
numeric exit code alone. Windows job closure can yield exit code zero.

## Math desk response shapes

When screening an assignment, compare the current catalog and detail
responses separately. Do not require list-only solved or pending flags on
a detail response or silently treat an unknown response as clear. Require
a recognized live target and identity, then check the independent pending,
taken, upstream and pull-request evidence. Test both known shapes and reject
incomplete evidence before requesting a lease.

When editing a privacy filter, test both valid remote citations and the
corresponding private path or credential before applying it to a submission.
Do not match a Windows drive letter inside a URL scheme. Check the path
boundary and replay the complete attempt record, including a public PR URL.

When editing a formatted test or tool again, refresh the whole source and
compare its SHA-256 with the current file before applying the next patch.
Matching tail context cannot show whether an earlier test was added. Reject
stale snapshots, regenerate from disk and verify the resulting hash and test
inventory before further edits.
