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

## Cite the result and check the material separately

In a generated project, record the source in `.research/LITERATURE.json`
when you first use it. Keep permitted local copies under the ignored
`.research/literature/` directory. Never put private notes, access tokens
or personal filesystem paths into a public citation.

| Use | Record and check |
| --- | --- |
| A theorem used in an independently written proof | Cite the authors, title, version, stable identifier, theorem or page, hypotheses and the step that depends on it. |
| An imported library result | Record the package revision, module and declaration. Check the exact signature, assumptions and license of the version used. |
| Copied or adapted source, text, figure or dataset | Identify the exact upstream file or item, version, author, license or permission, modifications and required notices. Verify that the intended distribution is allowed. |

For example, citing a theorem in a paper and adapting someone else's Lean
proof of it involve two sources. Credit the mathematical source where the
result is used. Identify the implementation and its revision where the code
is adapted. Preserve the applicable license and attribution notices, including
relevant NOTICE material and change notices when required.

A citation alone does not grant permission to redistribute a file. If the
terms are unclear, keep that material out of the public tree and release
archives while you verify permissions. Continue independent work that
does not require the material.

Check citations against the original sources before release. Reconcile the
bibliography and public source records with the actual proof. Use
`CITATION.cff` for how to cite the project itself and `formalization.yaml`
for source relationships when preparing a Palomar submission.
