---
name: palomar-submission
description: Prepare and audit an exact public commit for Palomar submission, including Challenge/Solution alignment, metadata, trust surface, paper, Comparator, NanoDa, and privacy checks. Use only when headline theorems are proved or for a release-readiness audit.
---

# Palomar Submission

Read `.research/docs/PALOMAR_CHECKLIST.md`. Refresh the current Palomar policy,
canonical template, submission instructions, and `llms.txt` before an actual
submission; do not rely only on the pinned baseline in the private parent.

Require a clean public Git repository at one exact full SHA. Audit that no
private path is tracked anywhere in the submitted tree. Check repository size,
toolchain and dependency pins, Challenge size/trust surface, Comparator schema,
permitted axioms, source relationships, metadata truthfulness, licence,
citation, paper, and honest automation/review disclosure.

Run the public release profile, complete Lean build, documentation/paper build,
Comparator, and NanoDa replay on supported infrastructure. Compare every
advertised declaration against its informal account and cited source.

Do not claim that green mechanical checks establish novelty, significance,
source fidelity, or expert review. Submission and registration are distinct
external actions; obtain the user's explicit authorization immediately before
either one.
