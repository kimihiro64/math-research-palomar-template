---
name: arithmetic-tensor-geometry
description: "Use to study or formalize arithmetic tensor geometry, design and optimize tensor representations, or compare shared indices, local restrictions, wire costs, dyadic errors and adelic prices. Excludes routine tensor programming and generic numerical linear algebra."
---

# Arithmetic Tensor Geometry

Use this as a method for proving a **specific implication**. The aim is to
make a hypothetical failure produce a tensor that is expensive by a lower
bound and cheap by an independently constructed upper bound. Sometimes the
result is only a lower bound on a representation. Say so.

The mathematical reference is the December 11, 2026 preprint
[Arithmetic tensor geometry](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf)
([pinned source](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex)).
Read the actual theorem and standing conventions before citing a transfer.
The examples here illustrate how to work with the method. They do not certify
the preprint or any open problem. If the project requires an independent proof,
trace every imported input and isolate any inadmissible comparison.

For foundations, search or optimization, start with the
[design and proof checks](references/design.md). Record what the construction
must recover, which choices are shared and how an independent test could
reject it. For a direct theorem, replace the failure implication below with
the actual reduction.

## 1. Work backwards from failure

Write the theorem, its logical negation, the parameter tending to infinity and
the desired strict gap. Which choices can depend on which variables? A failure
at one parameter need not recur at arbitrarily large scales. If taking tensor
powers of one counterexample, prove that the cheap construction survives
powering, with the required error and number of summands.

Apply the [full-proof check](../mathematical-research/SKILL.md#cover-the-whole-claim)
before specializing. If the estimate fixes a dimension or lets a
parameter grow, account for varying dimension and bounded values in
the original domain. A statement for each fixed dimension need not be
uniform when dimension grows. Test that dependence before working on
the fixed case.

Draw two arrows before calculating any functional.

- From a failure to a representation of a **specified target** with a proposed
  cost ceiling. Exhibit the map, congruence or approximation that proves this.
- From every such representation to a lower cost floor. Identify the exact
  theorem, format, place and normalization. Show that the floor exceeds the
  ceiling after every correction. If the first arrow is missing, the result
  concerns a model, even if the second arrow is sharp.

Start with one finite instance on paper. Expand a typical nonzero entry, a
forbidden entry and a boundary entry. Check the reconstructed target by an
independent count or contraction. A choice of coordinates that makes both
arrows tautological has explained no gain.

## 2. Build the tensor from actual dependencies

| Source object | Encoding | Check before using it |
| --- | --- | --- |
| One label read at several sites | One diagonal on exactly those sites | Same label, same range and basis after local recoding |
| Independent labels | Tensor product, grouped by site | Cartesian support and multiplicities really factor |
| Alternative cases | Ordinary sum, or a direct sum with separate blocks at every site | Pay the cost of summation. Recover the output by local maps |
| Congruence or incidence | Indicator in the coefficient or a local test with explicit input wires | A joint mask is not automatically a local map |
| Signed weight | Coefficient with its actual sign, valuation and denominator | Summing over a fiber may cancel. Support alone loses this |
| Readout | Local linear map at each site, or an explicitly costed network | A map accessing two sites jointly needs justification |

Fix the field, integral lattice or chosen bases, finite label sets, sites,
dimensions and all nontrivial scalars. Give a formula for every entry. List
which variables are free, identified, summed out or fixed. Distinguish a
variable shared by all copies from independent choices at each copy.
For example, one common selector gives a sum of powers. A power of a sum
also contains every mixed word. They have different costs.

## 3. Choose the weakest sufficient lower bound

1. Flatten across each promising bipartition. Rank cannot increase under local
   linear maps over one field. A product of independent diagonals has cut rank
   equal to the product of dimensions of the diagonals crossing that cut.
   Exhibit a nonzero minor or a left inverse for a claimed rank lower bound.
   Check the field again after reduction modulo a prime.
2. If the cuts lose simultaneous sharing, place sites in a plane. Put expensive
   shared labels far apart while keeping the proposed implementation cheap.
   Try a segment and then a noncollinear triangle. Optimize the **difference**
   of lower and upper costs for the same placement. Normalize the
   diameter to one only for a positive diameter and homogeneous costs of
   the same degree. With valuations, audit the coefficient scale as well.
3. For exact restrictions or simultaneous dyadic and norm errors, use the
   [cost and error worksheet](references/costs.md). For arithmetic information
   at different places, first read [transfer across places](references/places.md).
   Choose between the simultaneous height inequality and the approximation
   theorems by their hypotheses. Do not change the prime in a dyadic theorem.

## 4. Construct the cheap side explicitly

Expand the proposed representation as a sum of restrictions. For each
summand list its wires, dimensions and sites. Show how the output entries
are obtained with maps acting separately at the sites. If a weight factors
locally, write the factors. Otherwise retain the joint variable or bound its
cost. Count the summands **after** expanding all selectors, exceptional sets
and interpolation nodes. Use one functional on one placement throughout a
comparison. When taking a supremum, prove the upper estimate uniformly for
every admissible functional.

If the costs tie, locate the first loss. Move the comparison before
specialization, retain overlapping reads together, or put the original
constraint inside a coefficient. See
[Earlier, Together, Inside](../earlier-together-inside/SKILL.md).
Recalculate both sides. A new wire, extra precision or enlarged ambient space
may consume the improvement.

## 5. Stress-test and report

Use the [worked transfer and failure drills](references/examples.md) before
generalizing. Try a rank-one input, a singular specialization, coincident
sites, a zero coefficient, a shared selector, bad primes and an extremal
boundary. Verify signs under a basis change. Include its inverse if recovery
requires it. Nonintegral basis changes can destroy congruence information.

Return a short record with the original target, failure implication, exact
entry formula, choice of sites and field, legal maps, lower and upper costs,
error budget, net gap, quantifiers and remaining lemma. Label each source
theorem, ordinary deduction, computation and unproved assumption. In a proof
assistant, first check the index sets, reconstruction and local map identities.
Then prove the bound and its actual consumer. A successful test of an
encoding alone does not settle a number-theoretic claim.
