# Research paper workflow

The paper is a mathematical account, not a development diary or module tour.
Its public claims must come from the verified proof graph, exact theorem
surface, and source ledger.

## Evidence packet before drafting

Read the project description, proof graph, literature ledger, Challenge,
Solution, headline source definitions, provenance records, and Palomar
alignment metadata. Prepare a theorem-status ledger with one row for every
displayed or materially used result:

- paper label and exact mathematical statement;
- Lean declaration and module;
- status: proved, open, conjectural, or computation-only;
- implementation class: project-local proof, imported theorem, compatibility
  wrapper, standard formalization, project-original argument, or exact
  certificate;
- mathematical source and any later reconstruction source;
- actual axiom and dependency closure for advertised results;
- fidelity notes for coercions, normalizations, endpoints, or reformulations.

Determine these fields from the declaration body, imports, source record, and
proof closure, not from filenames or keyword searches. A theorem present in a
dependency checkout is not an input unless the advertised proof actually uses
it.

## Mathematical narrative

Use the following shape unless the mathematics calls for something better:

- concise abstract stating the exact result, formalization scope, and limits;
- introduction with significance, audience, source history, and repository;
- precise definitions and headline theorem statements;
- proof architecture in mathematically meaningful stages;
- detailed proofs of the hardest or least standard arguments;
- computation or certificate methodology and coverage, when present;
- proofs of the headline results;
- one formalization, reproducibility, and trust-boundary section;
- attribution, limitations, automation disclosure, review status, and complete
  bibliography.

The main body should read as mathematics. Keep implementation detail in one
formalization section by default. Do not replace a difficult proof with a list
of module names, tactics, or phrases such as "exact estimates show." For every
critical step, give the mechanism, intermediate identities, sign or convergence
arguments, explicit constants, and the bridge to the next proposition. A
specialist should be able to assess the mathematical logic without opening
Lean, while code links make deeper audit convenient.

Before release, ask whether the paper itself answers:

1. What exact formal definition is used for each named standard conjecture or
   major object, and why is it the conventional one?
2. Which hard lemmas were proved in this repository, which were imported, and
   which are wrappers around more general library results?
3. What exact numerical inequalities close every advertised strict gap?
4. How does the densest analytic or converse argument work step by step?
5. What does one complete finite certificate record contain, and where is the
   full data set?

If any answer exists only in source code, strengthen the manuscript.

## Statement and source fidelity

Map every displayed theorem to a proved Lean declaration or label it informal,
conjectural, or evidence-only. Synchronize notation, quantifiers, hypotheses,
endpoints, strictness, exceptional ranges, coercions, zero multiplicities, and
normalization conventions across paper, Challenge, Solution, and definitions.

Expand important library predicates in ordinary mathematics. Explain any
equivalence between the library formulation and a familiar alternative. Do not
repeat an internal helper hypothesis in prose when it follows immediately from
the paper's stated assumptions; document the derivation instead. Conversely,
never omit a material Lean hypothesis merely to make the theorem look stronger.

When translating a named formal term, inspect its full definition before
describing its scope: a combined correction or error term must not be labelled
as only one of its summands. Check publication chronology before saying that an
author cited or used another source. Distinguish original references from later
sources used by the reconstruction.

## Numerical and certificate disclosure

For a critical numerical comparison, state the rational bounds actually used,
including the signs that determine whether upper or lower substitution is
valid. Avoid decimal-only evidence when the formal proof uses exact arithmetic.

For a certificate proof, include:

- the semantic soundness theorem for one record;
- the coverage argument, endpoints, strictness, and gap-free condition;
- one complete representative record with every field and exact value;
- the arithmetic interpretation of those fields;
- a public link to the full table or machine-readable records;
- a statement of whether kernel reduction, reflection, or an external oracle
  checks each field.

Recompute every stated count of modules, declarations, rows, blocks, files, or
pages from its current authoritative inventory. Never carry a count forward
from an earlier draft or build.

## Repository navigation

Include the public repository URL near the introduction and direct links in the
formalization section to:

- Challenge and Solution;
- headline assembly and the principal hard-proof modules;
- provenance and source-alignment records;
- certificate data or supplementary tables;
- build and release instructions when they are not obvious.

Use only public URLs and verify every repository-relative target exists with
the exact filename and case. Prefer an immutable release or reviewed commit for
evidence. Branch links may be used for convenient browsing when the paper says
that they are mutable and the release page records the exact archived commit.
Never expose local absolute paths.

## Trust boundary and review status

State positively what the kernel verifies: proof terms inhabit the advertised
types under the reported logical principles. Also state what this does not
establish by itself: source fidelity, adequacy of definitions, attribution,
novelty, significance, or expert acceptance. Explain how Comparator, replay,
axiom audits, and exact certificates address their narrower risks.

Do not imply independent scrutiny from mechanical verification or anonymous
feedback. Report self-review and external expert review separately, naming
reviewers only with permission.

## Build and editorial gate

Build reproducibly with a fixed source date. Fail on undefined references,
undefined citations, rerun warnings, missing output, or a nonpositive page
count. Resolve overfull boxes and visually harmful underfull boxes. Render every
page of the final PDF and inspect equations, tables, links, headers, footers,
page breaks, and bibliography. Extract text from each newly edited headline
display and reject leaked LaTeX control words or missing mathematical symbols;
a successful compiler exit is not sufficient evidence of correct rendering.

Finally, compare the abstract and every headline theorem against Challenge,
Solution, submission metadata, and the theorem-status ledger. Run a prose pass
specifically for redundant hypotheses, undefined notation, sign errors,
chronologically impossible attribution, stale counts, and claims that exceed
the verified proof state.
