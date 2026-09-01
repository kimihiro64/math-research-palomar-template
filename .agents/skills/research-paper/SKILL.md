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

Keep notation, quantifiers, hypotheses, endpoints, strictness, exceptional
ranges, and multiplicity conventions synchronized across the paper, Challenge,
and source definitions. Disclose reconstruction, adaptation, original work,
automation, computation, finite certificates, known gaps, and actual review
status.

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
