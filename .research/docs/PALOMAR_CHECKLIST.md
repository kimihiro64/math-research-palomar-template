# Palomar release checklist

Refresh the current Palomar policy and canonical template before using this
checklist. The revisions recorded by the parent are a reproducible baseline,
not permission to ignore later changes.

## Mathematical and editorial floor

- The exact Challenge result could plausibly warrant a research paper or
  serious research note.
- The account identifies a credible research area and audience.
- Famous open-problem claims receive a careful standard-conjecture comparison,
  serious literature account, and explicit gap disclosure.
- Every advertised theorem and material definition aligns with the informal
  description, sources, hypotheses, quantifiers, endpoints, and coercions.

## Repository and trust surface

- The submitted repository is public GitHub at one full 40-character commit.
- The repository root is the Lean project and the exported content is no more
  than 500 MiB, excluding `.git` and symbolic links.
- Exactly one root Lakefile exists; `lean-toolchain` is supported and every Git
  dependency is pinned in the committed manifest.
- Challenge and Solution are distinct modules inside the project.
- Both boundary modules contain `set_option autoImplicit false`.
- Challenge is under 100 KiB and 1,000 lines; aim below the 32 KiB/300-line
  warning threshold.
- Challenge imports only exact `Mathlib.*` modules. Every non-core constant in
  an advertised type has the same fully qualified spelling and an exact direct
  Mathlib provider on both boundaries. Proof-only dependencies remain on the
  Solution side.
- `comparator.json` contains only the supported keys, a nonempty theorem list,
  optional definitions, and only permitted axioms.

## Metadata and evidence

- `formalization.yaml` validates with no template sentinels and truthfully
  reports sources, licence, classifications, scope, automation, fidelity,
  review, and statement alignment.
- One source origin is selected correctly; source relationships use the
  allowed vocabulary.
- The licence file and metadata agree. Citation metadata is current.
- Challenge docstrings, README, paper, and metadata tell one consistent story.
- Generated data documents meaning, exact range, generator, and kernel check.
- No independent expert review is claimed unless it actually occurred.

## Mechanical checks

- clean clone/bootstrap succeeds;
- public source lint and Python lint/types/tests pass;
- the fast boundary audit enumerates every `comparator.json` theorem pair;
- full `lake build` and `lake lint` succeed from pinned dependencies;
- every Lean Action setup disables implicit build/lint, and the build job runs
  explicit `lake build` before explicit `lake lint` after dependencies exist;
- Challenge/Solution Comparator check succeeds;
- NanoDa replay succeeds under the pinned verifier toolchain;
- documentation and paper build without unresolved references;
- private-path audit proves no ignored research or AI file is tracked;
- worktree is clean and HEAD equals the commit to submit.

Verifier repositories are fetched at exact reviewed commits with bounded
shallow fetches, and each resulting `HEAD` is checked. Landrun executes from a
native Linux filesystem. Comparator runs at the first stage where both exact
boundary artifacts exist; neither matching theorem text nor the full Lean build
is accepted as a replacement for export comparison.

## Authorization and submission

- Submitter is a responsible author/maintainer of the substantive
  formalization or has approval from one.
- Read `https://submit.palomar-registry.org/llms.txt` before an agent's first
  submission request.
- Review what submission and later registration make public and permanent.
- Use `https://submit.palomar-registry.org/` only after the exact commit is
  pushed. Registration requires a separate informed consent decision.
