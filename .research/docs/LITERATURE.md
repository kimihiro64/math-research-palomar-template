# Literature workflow

Use primary mathematical sources whenever possible. Record stable identifiers,
edition/version, theorem or equation location, exact hypotheses, notation
translation, and the project node that uses each claim.

For every material source claim:

1. read the surrounding definitions and scope qualifications;
2. write a faithful paraphrase before translating it to project notation;
3. distinguish quotation, paraphrase, reconstruction, adaptation, and new work;
4. compare quantifiers, endpoints, regularity assumptions, normalization,
   multiplicity conventions, and exceptional cases;
5. record unresolved ambiguity as open rather than silently choosing a reading.

For a proposed improvement, maintain two lists. One records comparisons
with the strongest known results. The other contains admissible proof inputs
and their dependencies. Label conditional theorems explicitly. Before using
an estimate in an independent proof, trace its source through intermediate
bounds to rule out a circular dependency. Recheck any theorem reused across
a change of field, range, dimension or normalization.

In a generated project, source files supplied by the user remain under `.research/literature/` and are
ignored. Commit only lawful, relevant public source material when its licence
and repository-size impact have been reviewed. Bibliographic facts and the
eventual public source account belong in the paper and `formalization.yaml`.
