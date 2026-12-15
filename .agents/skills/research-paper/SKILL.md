---
name: research-paper
description: Write or revise the public mathematical paper from verified proof state and source-alignment records. Use for abstracts, theorem exposition, proof architecture, bibliography, automation disclosure, and rendered-paper review; do not promote open or numerical claims to proved prose.
---

# Research Paper

Read `.research/docs/PAPER_WRITING.md`, the project description, proof graph,
literature ledger, and Palomar alignment records.

Build the narrative from proved nodes. Mark conjectures, proposed lemmas, and
computational evidence explicitly. Map every public theorem to a Lean
declaration and every borrowed mathematical ingredient to a precise source.
Before final prose, prepare the theorem-status ledger required by the writing
guide: identify project-local proofs, imported results, compatibility wrappers,
standard facts, project-original arguments, and exact certificates. Never
infer this classification from filenames or keywords.

Write primarily as a mathematics paper. Keep implementation discussion in one
formalization and reproducibility section unless the subject itself requires a
different structure. Give the hardest mathematical steps enough intermediate
equations and logical detail that a specialist can assess the argument without
reading Lean. An outline of module names is not a substitute for exposition.

Keep notation, quantifiers, hypotheses, endpoints, strictness, exceptional
ranges, and multiplicity conventions synchronized across the paper, Challenge,
and source definitions. Disclose reconstruction, adaptation, original work,
automation, computation, finite certificates, known gaps, and actual review
status.

State the mathematical meaning of important library predicates such as a
standard conjecture, and explain why that formal definition matches the
conventional statement. For critical numerical arguments, print the rational
bounds actually used. For certificate proofs, explain soundness and coverage,
include at least one complete representative record, and link the full data.

Include the public repository URL and navigable links to the Challenge,
Solution, principal proof modules, provenance ledger, and certificate or
supplementary data. Use public URLs only; distinguish convenient branch links
from immutable release or commit evidence.

Verify each citation against the actual edition, theorem or page used.
Cite both the original result and any reconstruction you relied on.
Check permissions and captions for borrowed figures, quotations and data
using the [literature workflow](../../../.research/docs/LITERATURE.md).
Identify material excluded from the paper's license grant. Check that
`CITATION.cff` accurately credits the project and that the bibliography
credits its external sources.

Build the PDF reproducibly, fail on undefined references/citations, render and
inspect it, and cross-check the final abstract and main theorem against the
submission metadata before calling the paper complete.

Keep the project-authored paper source and rendered PDF explicitly
dual-licensed as `Apache-2.0 OR CC-BY-4.0`: retain SPDX comments in the source
and a visible copyright and licence-choice notice in the rendered paper. This
does not change the repository's Apache-2.0 default.

The public template source is not itself a render target while replacement
tokens remain. Generate an audited disposable child, require zero unresolved
tokens in its paper source, and build and inspect that instantiated PDF when
validating template paper changes.
