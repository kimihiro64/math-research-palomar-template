---
name: palomar-submission
description: Prepare and audit an exact public commit for Palomar submission, including Challenge/Solution alignment, metadata, trust surface, paper, Comparator, NanoDa, and privacy checks. Use only when headline theorems are proved or for a release-readiness audit.
---

# Palomar Submission

Read `.research/docs/PALOMAR_CHECKLIST.md`. Refresh the current Palomar policy,
canonical template, submission instructions, and `llms.txt` before an actual
submission; do not rely only on the pinned baseline in the template.

For a research-only project, first confirm that a release is in scope.
Use `.research/PROJECT.palomar.example.json` to extend the existing project
record, moving its sources into `palomar.sources`. Preserve the original
statement and source history. Record release requirements separately if
they were outside the original immutable proof goal.

Require a clean public Git repository at one exact full SHA. Audit that no
private path is tracked anywhere in the submitted tree. Check repository size,
toolchain and dependency pins, Challenge size/trust surface, Comparator schema,
permitted axioms, source relationships, metadata truthfulness, licence,
citation, paper, and honest automation/review disclosure.

Run the public release profile, complete Lean build, documentation/paper build,
Comparator, and NanoDa replay on supported infrastructure. Compare every
advertised declaration against its informal account and cited source.

Before the long build, enumerate every declaration named by `comparator.json`,
run the source boundary audit, require `set_option autoImplicit false` on both
sides, and require Challenge imports to be exact `Mathlib.*` modules. For every
non-core constant in an advertised type, use the same public constant and its
exact direct Mathlib provider on both sides. Run `lake lint` with the full build
and run Comparator at the first stage where the two boundary artifacts exist;
matching text or a green build alone is insufficient.
When the workflow owns that sequence explicitly, set both `build: false` and
`lint: false` on every Lean Action setup invocation; `build: false` alone does
not prevent the action from auto-running lint before project objects exist.

Fetch verifier tools by exact commit with bounded shallow fetches and verify
each checkout's `HEAD`. Run Landrun and its working paths on a native Linux
filesystem. Reuse an immutable verified tool cache where available rather than
rebuilding unchanged verifier revisions.

Require exactly one conventional root licence file, Apache-2.0 metadata
alignment, the public licensing-scope statement, paper dual-licence notice,
and prepared third-party notices in generated documentation. The official
release must consume same-run paper, Lean-build, and documentation artifacts,
include licensing inside the two archives, verify exactly three uploaded
assets, and publish only after every gate succeeds.

Do not claim that green mechanical checks establish novelty, significance,
source fidelity, or expert review. Submission and registration are distinct
external actions; obtain the user's explicit authorization immediately before
either one.
