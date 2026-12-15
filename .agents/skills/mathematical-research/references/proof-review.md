# Review one proof step

Use this before a long proof attempt or to review a diff. It works with
pencil and paper. A generated project also provides a read-only view of the
recorded statements, owners and dependencies.

## Trace the implication

Start with the theorem the user cares about and follow its proof backwards.
Write one short line for each of the following.

| Question | Evidence to inspect |
| --- | --- |
| Where does the proof live? | Repository root, build target, module, declaration and the intended branch or experiment |
| What does the caller need? | Exact type after expanding the relevant definitions, including ranges and implicit instances |
| Which fact comes first? | An unproved input with no earlier unresolved prerequisite on this route |
| What is actually known? | Independent lemmas and fields supplied by the original data, including their hypotheses |
| What would change? | One removed assumption, proved implication or improved bound and its first use |
| What would refute it? | A legal boundary case, an incompatible quantifier or a concrete missing field |

In a generated project run `python .research/tools/research_state.py target`.
Edges of kind `required-by` go from prerequisite to consumer. The tool starts
at the active branch's target, visits recorded prerequisites first and shows
direct consumers. It lists an input for inspection if its status is not
`proved` or it lacks verification details. A recorded success still requires
inspection of the exact proof. A planned edge remains a plan. Check the live
statement against the selected node, especially after switching branches.

Follow the suggested order only after checking the declarations. An absent
field may indicate a genuinely new mathematical obligation. A missing
record may simply mean the graph needs updating. If two nodes depend on
each other, find an independent argument for one direction before claiming
either result.

## Check a case split

Suppose the claim is that every integer $n$ satisfies $n^2\ge n$.
Checking $n\ge 2$ leaves every negative integer as well as 0 and 1.
Adding more positive examples cannot repair the argument.

A complete plan splits at $n\ge 1$. For $n\ge 1$, both $n$ and $n-1$
are nonnegative. For $n<1$, integrality gives $n\le 0$, so both are
nonpositive. In each case $n(n-1)\ge 0$ gives the desired conclusion.
Test the two endpoints 0 and 1. Changing the domain to reals would
invalidate the second step, as $n=1/2$ shows.

For a proof by cases in a generated project, record the split on its
parent node in `.research/PROOF_GRAPH.json`. The following is a fragment
of that node. Use the project's own node IDs.

```json
{
  "case_split": {
    "condition": "n >= 1",
    "when_true": "POSITIVE",
    "when_false": "NONPOSITIVE",
    "recombine": "Apply the two sign lemmas by cases on n >= 1 and expand n(n-1)."
  }
}
```

Each referenced node needs a `method` giving the argument, its precise
obligation in its label and a `required-by` edge to the parent. For
example the second method uses integrality to turn $n<1$ into $n\le 0$
before multiplying two nonpositive factors. Use nested splits for more
cases. Leave direct proofs unchanged. Keep planned edges and open nodes
distinct from verified results.

Set `action_class` in `.research/CURRENT_WORK.json` to `proof-by-cases`
when planning the split. Run `python .research/tools/research_state.py target`.
This action requires a split connected to the active target. The reader
checks all declared splits for missing sides, blank methods and broken
links. Review the actual declarations yourself. The checker cannot tell
whether a condition is the right one, whether the second lemma covers
its whole negation, or whether a proposed method works. If a branch
would need an unproved assumption, test that gap first.

## Example — a positive margin

Suppose a library proves that a positive margin implies a desired conclusion.
The original data give real numbers $A,B,E$ and the required input is
$A+B>E$. A proposed patch creates a structure containing a proof of
$A+B>E$ and applies the library theorem to that field.

**First review.** Where is an instance of the structure constructed from
the original data? If the constructor requires the inequality, the edit
only relocates the obligation. The same issue occurs if an abbreviation
hides it or a theorem takes the desired conclusion as an extra hypothesis.
The proof can compile without giving an unconditional result.

**A useful reduction.** Suppose the data independently imply
$A\ge F+a$, $B\ge b$ and $E\le F+e$. Then

$$
A+B-E\ge (F+a)+b-(F+e)=a+b-e.
$$

Prove this comparison on the original domain. Identify the declaration
that supplies each estimate. The remaining sufficient condition is
$a+b>e$. Record it as open until proved. If $a+b=e$, the comparison alone
guarantees only a nonnegative margin. This test distinguishes a missing
strict inequality from a failed route to the original conclusion.

**Check the change.** If the old proof already had these bounds, composing
them again does not improve the result. If a new proof establishes one
previously assumed estimate from the data, name that estimate and show
the updated caller. A conditional reduction may be worth saving even
when the final result is still open.

## Before reporting

Compare the old and new statements, proof bodies, actual arguments at the
call site, and any new definitions or dependencies. Check staged, unstaged
and new files separately. Do not use proof length, declaration count or
keyword matching to decide mathematical substance. See the
[Lean review loop](../../lean-formalization/SKILL.md) and
[handoff guide](../../research-progress/SKILL.md).
