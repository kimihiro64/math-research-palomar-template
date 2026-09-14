---
name: lean-eval-submission
description: Package, validate, diagnose, and release self-contained LeanEval submission overlays with correct vendoring and evaluator-compatible build structure.
---

# LeanEval Submission

Use this skill for preparing or repairing a LeanEval submission, especially
when the proof imports project modules, external Lean packages, generated
certificates, or custom tactics.

Read references/workflow.md before changing a submission. Treat the official
problem statement, current submission form, and evaluator-generated workspace
as authoritative. Accepted submissions are useful compatibility evidence, not
a source of restrictions that the evaluator does not impose.

## Establish the contract

1. Inspect the exact Challenge declaration and reproduce its statement and
   namespace exactly.
2. Inspect the evaluator workspace or completed run log. Determine which
   modules are provided by the pristine benchmark and which exist only in the
   source repository.
3. Assume the submitted project lakefile and local package cache will not be
   transported. The portable surface is Submission.lean plus Lean sources
   beneath Submission/.
4. Treat every shipped Lean file as a build root. A source can fail even when
   Submission.lean does not import it.
5. Record the exact source commit, canonical repository identity, and actual
   repository visibility before producing metadata.

## Package the overlay

Resolve scripts/structure_submission.py from this skill directory. Resolve one
Python executable before invoking it. Start with the non-mutating plan:

    python structure_submission.py plan \
      --entry path/to/authored/Submission.lean \
      --source-root path/to/project-root \
      --source-root path/to/dependency-checkout \
      --authored Helpers=path/to/Helpers.lean \
      --destination path/to/lean-eval/problem

The packager computes the recursive local import closure, rewrites local import
tokens to Submission-prefixed modules, copies each module to its matching path,
and prepares deterministic vendored and source-audit manifests. It recognizes
ordinary imports, public imports, multiple modules in one command, and
indented multiline import commands. Unsupported syntax fails closed.

Inspect the plan before using the write command. Writing stages and validates a
new overlay before an atomic rename. An existing destination is never replaced
unless --replace-existing is explicit; the old directory becomes a timestamped
backup and is not deleted.

Validate any existing overlay independently:

    python structure_submission.py validate \
      --workspace path/to/lean-eval/problem \
      --authored-module Helpers

Add a platform prefix only after verifying that the pristine evaluator really
provides it. Never classify a missing local dependency as platform merely to
make the closure check pass.

## Adapt vendored sources

- Preserve dependency namespaces and declaration APIs. Rewrite import module
  tokens only; do not run arbitrary textual replacement over source bodies.
- The evaluator may set autoImplicit to false. Repair upstream free identifiers
  with typed implicit binders that preserve existing positional call shape.
- Vendor compatibility modules for required elaborator APIs only when they are
  genuinely reachable. Prefer small kernel-compatible replacements for
  tactic-only dependencies.
- Keep source-token audits separate from theorem axiom audits. A warning in an
  unrelated declaration is not automatically a comparator failure, while a
  placeholder reachable from the advertised theorem is unacceptable.

## Make expensive proofs portable

Local low-job settings do not control evaluator parallelism. If certificate
families or generated proofs exceed memory when scheduled together, encode an
acyclic source-level import ladder through every heavy sibling family. Mirror
the same ladder in maintained source and the submission overlay.

Finish source changes, packaging, and cheap structural checks before starting
long certificate builds. Do not interrupt a healthy long build. Ensure both
the producer and every comparator or consumer job have timeouts above the
observed cold runtime. If CI expects independent Challenge and Solution oleans,
make both explicit default roots.

## Diagnose evaluator failures

Read the entire completed log. Inventory every failed target, every error, and
every submission-origin warning before editing. Do not stop at the first error
or interpret a long silent interval as failure without evidence.

For an unknown identifier in vendored code, infer the binder that upstream
auto-implicit supplied and check every consumer before patching. For an unknown
module prefix, locate every import from that prefix and either vendor its exact
closure or replace the dependency. Warnings emitted during error recovery may
disappear after the actual source error is fixed.

Distinguish deterministic source diagnostics from infrastructure failures.
Internal server errors and externally terminated jobs require a fresh run once
the service is healthy; source errors require a new immutable commit and a new
submission attempt.

## Hard stops

- Never delete vendored files using a one-line import regular expression.
- Never mutate the destination until closure planning and validation succeed.
- Never ship unresolved local imports or unrewritten local module prefixes.
- Never claim evaluator success from an import graph alone.
- Never patch only the newest heavy family when the project depended on a
  global low-job build.
- Never submit metadata whose repository URL, commit, or visibility differs
  from GitHub.
