# __PROJECT_NAME__

[![CI](https://github.com/__REPOSITORY_SLUG__/actions/workflows/ci.yml/badge.svg)](https://github.com/__REPOSITORY_SLUG__/actions/workflows/ci.yml)

__PROJECT_DESCRIPTION__

## Problem

**__PROBLEM_TITLE__**

__INFORMAL_STATEMENT__

## Current status

This repository begins in research mode. `Challenge.lean` and `Solution.lean`
initially contain a clearly marked, project-specific research placeholder so
that Lean, documentation, and Comparator CI run from the first public commit.
It is not the project's advertised mathematical result. Replace it with the
exact headline declarations only after those statements have been audited and
the proved Solution declarations exist.

The release state is visible mechanically:

- while `formalization.yaml` contains the canonical `TEMPLATE:` sentinels, CI
  validates the starter surface but the repository is not submission-ready;
- after the real metadata and Challenge/Solution surface replace every
  sentinel, CI enforces the ordinary Palomar metadata contract.

## Repository map

- `Challenge.lean` — small human-auditable statement surface.
- `Solution.lean` — corresponding proved declarations.
- `__LEAN_NAMESPACE__/` — proof development.
- `__LEAN_NAMESPACE__/Mathlib/` — project-independent, Mathlib-oriented
  candidate modules behind a mechanically enforced one-way import boundary.
- `MATHLIB_PORTING.md` — proposed upstream paths and readiness for reusable
  candidate modules.
- `SIBLING_CAPABILITIES.md` — declaration-level index of reusable results in
  known sibling formalizations and the exact revisions reviewed.
- `comparator.json` — exact Challenge/Solution declarations and axiom boundary.
- `formalization.yaml` — Palomar/community metadata, sources, fidelity, and
  review disclosure.
- `paper/` — public research paper source.
- `scripts/` — reproducible build, lint, experiment, certificate, and Palomar
  verification tools.
- `data/` — only reasonably sized data that is relevant and reproducible.

## Working locally with Codex

If you generated this project with the [Math Research Template](https://github.com/kimihiro64/math-research-template),
open the generated folder as a Codex project and start a new chat there.
Try asking “What is the first unproved step, and which theorem needs it?”
The local project instructions direct Codex to read the relevant skills as
the task changes. You can ask to resume, investigate a failed estimate or
review a Lean proof without naming a skill.

In the original generated workspace, run
`python .research/tools/research_state.py snapshot` to see the saved action
and suggested guides. Use `python3` if needed. The ignored instructions,
skills and research records are absent from a public clone. They are optional
for building and checking the published source. To resume private research
on a different machine, restore your own local workspace from a trusted backup.

## Reuse before reproof

Before developing a general result that is absent from the pinned Mathlib,
consult [`SIBLING_CAPABILITIES.md`](SIBLING_CAPABILITIES.md). It distinguishes
complete headline theorems from independently proved leaves in active projects
and names stable modules or declarations to inspect. Borrow only from an exact
published commit after checking its licence, hypotheses, imports, placeholders,
axiom surface, and toolchain; then record the source and attribution locally.

## Build and checks

Install Git, Python 3.11+, Ruby, and `elan`, then run:

```text
python scripts/check.py --profile research
```

That checks the public-file boundary, Lean source policy, Python formatting,
lint, strict typing, tests, Palomar metadata mode, Mathlib-candidate isolation,
and the Lean build.

Before release, run:

```text
python scripts/check.py --profile release
./scripts/verify-comparator.sh
```

The Comparator command requires a supported Linux host with Git, Go, Ruby,
Rust/Cargo, Python, and Landrun. GitHub CI runs the pinned verifier stack.
It pins the reviewed upstream `leanprover/lean4export` v4.34.0 source and
compiles that source unchanged with the generated repository's exact Lean
v4.34.0 toolchain via `ELAN_TOOLCHAIN`. This keeps the exporter aligned with the repository's
`.olean` format without a fork or machine-local patch.

## Releases

`RELEASE_VERSION` contains the semantic version for the next completed
release. CI checks its format and tag collision before the long Lean build.
Research-mode repositories containing `TEMPLATE:` metadata never publish a
release. Once the real metadata and theorem surface are complete, a successful
`main` run publishes exactly three assets after every gate passes: the paper
PDF, a Linux `.lake/build` archive with project licensing, and an offline API
documentation ZIP with Lean and pinned-dependency notices. Reruns verify an
existing release at the same commit instead of duplicating it.

## Paper

The paper should state the exact mathematical result, its significance, source
relationship, proof architecture, formalization trust boundary, computation or
certificate coverage, limitations, automation disclosure, and actual review
status. Every theorem presented as proved must map to a kernel-checked Lean
declaration.

Its project-authored source and rendered PDF are dual-licensed under
Apache-2.0 or CC-BY-4.0, at the recipient's option. The repository's default
metadata licence remains Apache-2.0.

## Palomar

Development may begin in this public repository so GitHub CI is available from
the outset. Submit only after the full release profile passes at a clean commit,
that exact 40-character SHA is pushed, and the current
[Palomar submission policy](https://github.com/PalomarRegistry/PalomarPolicy/blob/main/CONTRIBUTING.md)
has been reviewed. Use the
[Palomar submission form](https://submit.palomar-registry.org/) only for the
verified commit.

A successful Lean build, Comparator check, NanoDa replay, or automated review
does not by itself establish novelty, source fidelity, mathematical
significance, or independent expert review.

## Licence

The repository's original material is licensed under
[Apache License 2.0](LICENSE) by default. The research paper is additionally
available under CC-BY-4.0, at the recipient's option. Mathematical provenance,
cited papers, supplied literature, dependencies, and generated archives are
covered by [LICENSING.md](LICENSING.md); this project does not claim ownership
of mathematical results or relicense third-party material.
