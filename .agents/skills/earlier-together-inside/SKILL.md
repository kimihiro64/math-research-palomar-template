---
name: earlier-together-inside
description: "Use when a signed bound, asymptotic constant, counting argument or correlation stalls. Trace the first lossy step and try moving the estimate earlier, treating terms together or putting a constraint inside the sum. Use before optimizing a surrogate."
---

# Earlier, Together, Inside

Start with the last exact expression and the inequality that the final theorem
needs. Preserve the quantifiers, support, endpoints, normalizations and
direction. Name the free parameters and when they must be chosen. Write out
the entire substitution into the conclusion before improving a component.

If a proposed repair works only in one range, apply the
[full-proof check](../mathematical-research/SKILL.md#cover-the-whole-claim).
Name the argument on the complementary range and check that both
bounds feed the same conclusion before improving either one.

## Locate the first loss

1. Write the current end-to-end inequality. Mark each input as proved,
   conditional, diagnostic or unknown. Expand signs and cancel identical terms.
   Identify the surviving positive contribution and what can consume it.
   A bound $P\ge -E$ with $E>0$ remains insufficient for positivity, however
   small $E$ becomes.
2. Replay each estimate backwards to the first strict relaxation that matters
   at the target scale. For a lower bound $F\ge B$, express its slack $F-B$.
   Look for discarded signs, changed cutoffs, independent extrema, erased
   congruences, or one physical object counted under several labels. Preserve
   the strongest prior bound as a fallback.
3. Identify what an extremizer of the relaxed problem would need to do. Can
   the same object realize all those choices? Test admissibility before
   arguing that the original method fails.

## Delay a numerical floor until cancellation is complete

Suppose $P=A+B-E$, where $A\ge F+a$, $B\ge b$ and $E\le F+e$ on the
same domain. Keep the same $F$ throughout. Substitution gives
$P\ge a+b-e$. The net contribution of $F$ is zero. Replacing $F$ by a
lower bound $c\le F$ only on the positive side instead gives

$$
P\ge a+b-e-(F-c).
$$

The lost margin is exactly $F-c$. Replacing $F$ on the negative side
by that same lower bound would reverse the required inequality. Check the
index ranges, weights and phases of both occurrences before cancelling.
For unequal supports, retain the two unmatched parts with their original
signs. Apply numerical bounds only to the surviving terms. The
[proof review](../mathematical-research/references/proof-review.md) shows
how the remaining strict inequality enters a theorem.

## Try three changes on that same expression

| Move | Operation | Proof obligation |
| --- | --- | --- |
| Earlier | Pair before an absolute value, factor before estimating coefficients, compare before a limit or average before taking a maximum. | Prove the rearrangement, uniformity and range. A parameter chosen after seeing a term may need to be common to all terms. |
| Together | Keep shared variables in one signed sum, joint quadratic form or paired kernel. Replace separate worst cases with one joint optimization. | Exhibit the exact identity and the feasible joint domain. A termwise inequality may only be sufficient. |
| Inside | Put ownership, support, phase, congruence, a weight or a local constraint into the summand, measure or tensor before relaxing. | Prove recovery of the original quantity. Charge exceptional sets, multiplicities, new denominators and boundary terms. |

Try a combination when one move alone loses the same information. For a
finite sieve, retain exact endpoint counts and the disjoint owner predicate
until shared corrections cancel. For a tensor, retain a shared label on all
its legs until contraction. For a family of estimates, allow shared witnesses
only where the quantifier order permits them.

## Worked example — a moving average

For every integer $N\ge1$, $1\le h\le N$ and real $|a_j|\le1$ on
$1\le j\le N+h$, let

$$
P=N-\sum_{i=1}^{N}(a_i-a_{i+h}).
$$

Bounding the two sums separately gives $P\ge-N$. To prove $P>0$, merely
shrinking a positive error on a bound of the form $P\ge-E$ would not suffice.

**Earlier.** Shift the second index before taking absolute values. Both sums
use $a_{h+1},\ldots,a_N$ with opposite signs. **Together.** Use one
coefficient for each $j$ in the common support. **Inside.** Write
$c_j=\mathbf1_{1\le j\le N}-\mathbf1_{h+1\le j\le N+h}$. The interior
coefficient is zero. Therefore

$$
P=N-\sum_{j=1}^{h}a_j+\sum_{j=N+1}^{N+h}a_j\ \ge\ N-2h.
$$

The precise slack over the old lower bound is at least $2(N-h)$. The new
bound guarantees positivity for $2h<N$. Assigning $+1$ on the first strip
and $-1$ on the last attains equality in the bound. At $2h=N$ the universal
strict claim fails. At $h=N$ there is no overlap to recover.

**Transfer test.** With real weights $w_i$ on $1\le i\le N$, extended by
zero to every other integer, the new coefficient is $w_j-w_{j-h}$. The
worst possible loss is exactly $\sum_{j=1}^{N+h}|w_j-w_{j-h}|$ by choosing
the signs independently. For $w_i=(-1)^i$ on $1\le i\le N$ and odd $h$,
the $N-h$ interior coefficients have magnitude two and the $2h$ boundary
coefficients have magnitude one. The total loss is $2(N-h)+2h=2N$.
Scaling the weights by $1/2$ halves that loss. With extra constraints on
the $a_j$, prove that the optimizing signs are feasible before claiming
sharpness. A support overlap alone cannot certify cancellation.

## Return to the theorem

- State the new exact inequality, prove its hypotheses on the original domain
  and substitute it through all remaining sums. Compare the old and new
  raw signed bounds at the same scale, including lower-order terms and the
  first nonpositive case. If a needed estimate is open, leave it symbolic.
- Before any experiment put the universal statement and tested domain side by
  side. If claiming a first failure, cover consecutive inputs and include zero
  as failure for a strict positivity target. Keep exact evaluations separate
  from the analytic bound.
- A counterexample rejects the tested implication. Record the dropped
  constraint and return to the last valid identity. If continued research
  is authorized, try a different operation on it. Name the next inequality
  and its consumer. Formalize the verified reduction before expanding a
  library of auxiliary lemmas.
