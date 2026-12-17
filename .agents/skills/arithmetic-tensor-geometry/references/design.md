# Designing and checking a tensor search

## Identify the theorem being used

Trace one argument from input to conclusion in the pinned source. Record
the field, sites, alphabets, entry formula, legal local maps, normalization
and order of choices. Keep [ordinary and modular bounds](costs.md) separate
from [simultaneous height and approximation theorems](places.md).

For a formalization, start with the [foundational definitions](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex).
Choose a direction for restriction and test it on a projection. Prove
identity and composition on entries, then compatibility with grouped
product and direct sum. Pass to mutual restriction only after proving
the operations respect it. Check the empty alphabet and the scalar unit.
State the minimum site count separately for each claim. A spectral point on this
semiring, existence of a point with specified prices, and an arithmetic
comparison for such points are distinct obligations. Inspect the types
and dependencies of imported declarations. A structure field giving an
obstruction is still an assumption until a construction supplies it.

## Check the site count before using a spectral point

The [source normalization](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L591-L618)
uses at least two sites. A full shared label on $q$ symbols is a direct
sum of $q$ scalar units. Every unital semiring homomorphism therefore
assigns it $q$ in the target semiring. To bound a tensor by a full label,
use one symbol for each coordinate assignment, put the coefficient at one
chosen site and check the corresponding symbol at each site. Over a field,
selecting a nonzero entry and inverting it at one site recovers the unit.
For any monotone homomorphism these constructions bound a nonzero tensor
between one and its rank.

Test the one-site case separately. A single local column sends the unit
to the vector $(1,1)$, which is the full two-symbol label. Monotonicity
and additivity would force $2\le1$ in the nonnegative reals. Thus the
pointwise bounds alone can hold vacuously. Check nonemptiness before
taking extrema or claiming a strictly positive witness.

Check that this obstruction applies to the **target** you actually
use. Test whether the natural map $n\mapsto n\cdot 1$ preserves order.
On one site the reverse restriction selects a coordinate, so the two
labels represent the same class. Their images must be equal even in a
preorder. An output with $1+1=1$ passes that test. For example, over a
field the map sending zero to false and every nonzero tensor to true
respects direct sum as OR and tensor product as AND. It cannot distinguish
any two positive widths. Require a separate witness for a strict gain.

When pulling back a witness through a coefficient map, check its kernel.
Reduction modulo a prime sends the nonzero integer entry $p$ to zero
at that prime. Monotonicity survives, while a lower bound requiring a
nonzero image needs its own check.

## Construct a witness before searching for prescribed prices

For ordinary restrictions over a field choose a bipartition with at least
one site on **each** side. Flatten the tensor to a matrix, indexing rows
and columns by the complete assignments on the respective sides. Matrix
rank gives a spectral point. Check all three laws on the same partition.

- A local restriction multiplies the matrix on the left and right by
  the grouped maps, transposing the map on the column side.
- A grouped product reindexes a Kronecker product. To check rank
  multiplicativity without assuming square or invertible matrices,
  factor each matrix through the identity on its image dimension.
  Split the image inclusion and the surjection onto it to get the
  reverse factorization. Tensor both factorizations.
- In a direct sum, rows mixing different block tags are zero. The same
  holds for mixed columns. Write the flattening as $L D R^\mathsf{T}$
  with $D$ block diagonal and $L,R$ the coordinate inclusions for constant
  tags. Verify $L^\mathsf{T}L=I$ and $R^\mathsf{T}R=I$ to recover $D$.
  The tag can be distinguished because each side contains a reader.

For a nonempty shared label with $q\ge1$ symbols the value is $q$ when
the cut separates readers and one otherwise. A single cut gives a joint
assignment for every label in the test. A failed cut excludes only that
witness. Changing the cut between labels requires an independent
compatibility argument.

## Check existence when the coefficients change

Ask for one monotone unital homomorphism to the nonnegative reals on
the entire semiring. A statement beginning with an arbitrary such map
can be vacuous. Check the one-site control above and the case $0=1$
in the coefficients, where preserving both constants is impossible.

Outside fields, try the following checks before using a comparison
theorem in place of a cut rank construction.

1. Check that zero is least, addition and multiplication preserve the
   preorder and each object has a natural upper bound. The bound may
   depend on the object.
2. Check the induced order on natural multiples of the unit. To test a
   proposed compression of a full diagonal, separate one site from the
   others. Read the same output symbol at all remaining sites. Write
   the resulting identity matrix as a product through the input alphabet
   and justify the dimension comparison over the actual coefficients.
   Both sides must have a reader.
3. Verify that the comparison theorem gives existence with these
   hypotheses. Some versions also require a lower bound by the unit
   up to multiplication. Test this on the tensor with sole entry $2$
   over the naturals. Even after tensoring with any other tensor over
   the naturals, every entry remains even under all local linear maps.
   The unit cannot be recovered. A theorem requiring that recovery
   would exclude this case.

Even a successful existence proof leaves prescribed prices and
compatibility across places to be proved separately.

## Check which sites read the output

Use the [placement and sum laws](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L657-L691)
with a finite nonempty list of indices. Group coincident indices and record
the occupied set $P$. Test the shared binary label on $P$ before dividing
by its price $\delta(P)$. For a positive scale use the source normalization
$2^{H/\delta(P)}$ and justify additivity for the grouped direct sum. At zero
price keep the collapsed case separate. Preserve $H(0)=-\infty$.

Ask which evaluation the argument requires. A fixed point can fail this
test even when a different point works. If several tests require one
ambient point, keep that choice fixed across them and prove simultaneous
feasibility before optimizing.

For a control over a field take three sites $A,B,C$ and output indices
at $A,A,B$. The cut isolating $C$ gives the occupied binary label value
one. The cut isolating $A$ gives it value two. Keep the second cut and
move all indices to $A$ to recover the first value.

### Check what an extension preserves

For a new point on a segment, see the [first exact extension assertion](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/prices.tex#L281-L295).
Use the same old spectral point on **every** old tensor with the new
trivial leg. Record the logarithm base and scale. If two upper distance
bounds sum to the old distance, the triangle inequality forces both
to be equalities. Handle distance zero directly before dividing by it.
For several new sites, check that each extension preserves all the
earlier ones and their joint tensor evaluations.

When combining candidate points, a weighted geometric mean of values
preserves multiplication. Check addition separately. On three sites
use the cuts isolating the first and last sites. The two binary labels
on adjacent pairs have values $(2,1)$ and $(1,2)$ at those cuts.
The equal-weight geometric mean prices their direct sum at $3$,
while the sum of the two mean values is $2\sqrt{2}$. To use the mean
as a cap, prove that one spectral point meets every required cap
simultaneously. A witness chosen separately for each tensor cannot
justify a shared evaluation.

### Compare placements on the same finite set

Start with the [definition of a spectral space](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L659-L678).
Choose a finite set containing the occupied sites. To check independence
of this choice, compare two candidate sets in their union using their
respective scales. Keep repeated slots in the tensor. A slot that moves
to an already occupied site still changes the grouping.

Test a zero tensor, a nonzero scalar, a placement supported at one point
and a trivial factor added at a new point. A nonzero tensor concentrated
at one site has geometric price zero. There is no need to manufacture an
ordinary one-site spectral point. Keep the zero tensor at bottom.

For a joint law, include every possible endpoint before evaluating the
samples. Use the same point on this finite set for the whole comparison.
For dilation limits, distinguish convergence of each price from realizing
all the limits by compatible ordinary points at positive scales.

### Extend overlapping placements together

When changing fields, check the [simultaneous extension step](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L1441-L1454).
List the ground evaluations to preserve and the compatibility equations
for all tensors over the larger field. Verify on coefficients that
changing fields commutes with grouping. Recover the scale on the
occupied sites from a shared binary label. Compare prices at their
own scales and handle a vanishing scale separately.

For each finite list of tests, lift once on a common larger placement.
Check that restricting through an intermediate placement agrees with
restricting directly. For an infinite family, identify the compact
space of allowed lifts and verify that every compatibility condition
is closed. Check the behavior at zero before invoking continuity of
a logarithmic coordinate. Distinguish an auxiliary real coordinate
from the price assigned to a zero tensor.

Record where the original compatible points come from. A construction
that preserves them across fields still needs that input.

### Price one center across several requests

Use the [weighted star identity](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/prices.tex#L296-L393)
with its hypotheses. For an ordinary spectral point on finite sites
over a field, record the integer weights, the base-two normalization
and which tensor values stay fixed. At positive power $k$ the leaf
dimensions are $2^{k w_i}$. The center reads a **complete tuple**.
Its covector can be an arbitrary table on that tuple. Restricting to
products of rows omits legitimate arrays. Check zero weights, zero
arrays and the positive domain of any logarithm separately.

The minimizing extension can depend on the weights. If a design needs
one center, test sums of the requested profiles with repetitions.
At a fixed center the costs add. If the minimum for an aggregate
exceeds its total budget, reject the proposed common budget. Divide
that deficit by the number of requests, counting repetitions, for a
lower bound on the uniform increase needed. Keep the direction of
this test clear. Certifying success requires a common construction
or a proved converse covering the whole family. A bounded search for
a failing aggregate cannot do that alone.

Check two unit requests at endpoints a distance $d$ apart. The
separate minima are both zero. A common center costs at least $d$
in total by the triangle inequality. The midpoint realizes this
total and the smallest possible maximum cost $d/2$. Both answers
vanish for coincident endpoints. Keep total cost, worst-case cost
and any arithmetic normalization distinct.

### Certify a search over request frequencies

Write down the uniform budget shift being optimized and the sign that
proves success. At a fixed positive denominator, include every allowed
multiplicity vector of that total, including zeros and repetitions.
Justify any restriction on the support. Keep two sources of error
separate.

* **Evaluating an aggregate.** A single low-cost extension gives an
  upper bound on its minimum. A valid obstruction gives a lower bound.
  Subtract the total budget and normalize both bounds in the same units.
  One positive lower bound can exclude the budget. For feasibility,
  cover the entire search and account for any missed frequencies.
* **Approximating frequencies.** For a rounding argument, check that
  each row preserves total mass and that averaging restores each
  original frequency. Test each rounded optimizer against the original
  objective. Average before taking absolute values so that fixed
  signed offsets cancel. A common shift of every cost in a row drops
  out if the discrepancies sum to zero. Bound the remaining spread
  uniformly over the extensions used.

Test equal endpoint budgets with odd and even total multiplicities.
Check whether the balanced split is actually available. Then test
coincident endpoints and a budget difference large enough for a single
endpoint to determine the optimum. A bound on rounding cannot replace
an upper bound on the aggregate cost.

## Optimize the joint endpoint law

Use [joint convexity of placement](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/prices.tex#L494-L582)
for ordinary spectral prices over a field. Keep one tensor and one
evaluation. For each moving index check that the proposed site exists
and has distances $td,(1-t)d$ to its two endpoints, where $d$ is their
distance and $0\le t\le1$. A distance comparison between existing
sites does not construct an intermediate site. Verify any extension
theorem separately.

Give all endpoint choices one sample space. Minimize the expected
upper price of the complete endpoint configurations subject to
nonnegative probabilities summing to one and the prescribed marginals.
Keep the same law across every term that shares the decision. Check
whether the price theorem permits this operation at the places in use.

For two bits with probabilities $s,t$ of one, put $w=P(11)$. The four
weights in order $00,01,10,11$ are $1-s-t+w,t-w,s-w,w$. Nonnegativity
gives $\max(0,s+t-1)\le w\le\min(s,t)$. For costs $C_{ij}$ the slope
is $C_{00}+C_{11}-C_{01}-C_{10}$. Choose the lower endpoint for a
positive slope, the upper for a negative slope and either for zero.
Check the marginals again after optimization.

Test a binary wire whose ends follow the same segment at fraction $t$.
Independent bits charge $2t(1-t)d$. Identical bits charge zero. Both
costs vanish at $t=0,1$ or $d=0$. For the opposite slope use a table
charging only matching bits. Track any saving through the complete
arithmetic comparison before declaring a gain.

## Keep unequal summand prices

For an ordinary sum in common output spaces use the
[ordinary sum law](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/prices.tex#L117-L132)
at the occupied scale $d=\delta(P)$. Include the cost of constructing
each summand before removing its auxiliary slots. With one common
ordinary point, individual upper prices $C_j$ and $d>0$, use

$$
H\left(\sum_{j=1}^{\ell} T_j\right)
\le d\log_2\left(\sum_{j=1}^{\ell}2^{C_j/d}\right).
$$

A zero term contributes zero inside the logarithm. If all terms vanish,
the total price is $-\infty$. For $d=0$ skip division and check whether
the result vanishes. A nonzero result then has price zero.

Test two cases before rejecting a candidate. Equal finite prices $M$
give the uniform bound $M+d\log_2\ell$ for $\ell\ge1$. With one price
$M$ and $m\ge1$ others at most $M-d\log_2 m$, the other contributions
sum to at most $2^{M/d}$, so the bound is at most $M+d$. These are
direct consequences of the formula. Check disjoint blocks and a pair
of opposite arrays to see why actual overlap matters. For any stronger
claim specify the available coordinates, the shared maps or a proved
cancellation. Check [adelic hypotheses](places.md) separately.

## Test simultaneous existence before optimizing prices

One price per tensor class must satisfy all product, direct sum and
restriction laws together. Work with nonlogarithmic values for polynomial
tests. Bound each variable by its own rank interval. Translate any fixed
logarithmic price back using its actual base and a positive width. A zero
width needs a separate argument.

For a proposed assignment, retain both signs of each equality and orient
the inequalities as nonnegative expressions. A finite derivation of $-1$
using addition, multiplication, squares and nonnegative coefficients
rejects the assignment. Verify the identity exactly. Missing certificates
at a fixed search depth leave the test open. To infer existence, prove the
converse for the full system, including the bounds on every variable. A
consistent finite subsystem alone need not extend.

As a control take two binary labels on $AB$ and $BC$ over a field. Each
can have value one at a cut that isolates the unused site. For the product,
site $B$ can test the two symbols for equality. This gives a restriction
to the full binary label, forcing $xy\ge2$ for the two values under a
common spectral point. The conflicting requests $x=y=1$ give

$$
(xy-2)+(1-x)y+(1-y)=-1.
$$

For a strictly positive polynomial margin, impose a positive rational
lower bound shared by every required test. Separate feasible choices with
margins tending to zero do not give a uniform gain. An ordinary spectral
point still needs additional arguments to provide prescribed geometry,
valuation laws or simultaneous expectations.

### Preserve exact prices when adding resources

Mark each quote as an equality or an upper bound. Use the ordinary
values before taking logs. If an expression in the resources restricts
to a product of exactly priced inputs, the product of their prices
cannot exceed the quoted cost of the expression. Include multiplicities
on both sides. A cap on a recovered input supplies no lower bound.
A failed comparison rejects the request. To certify success, justify
a converse for the full test family and cover its entire domain.

For example, on two or more sites over a field, give the full binary
label two names. Its value is two. An exact request of two and a cap
of one fail by the identity restriction. An exact request of two and
a cap of three work at a nontrivial cut. If both quotes are only caps,
use the actual value two as a lower bound when available. Never turn
the looser cap of three into that lower bound.

When adding a site, test the proposed inclusion on a tagged direct
sum. The new site may see the summand tag in a sum of extended arrays
and see no tag in an extended sum. Verify both restrictions before
treating the inclusion as additive. When a covector contracts a
product of resources, allow arbitrary joint coefficients on the
whole new site unless a factorization has been proved.

## Separate existence, attainment and strict gain

Start with a common feasible point. Over a field with a finite nonempty
site set, the one-site obstruction and the cut construction above give
the exact site condition for unrestricted existence. Check any extra
prices on that same point or construct another point meeting all of them.

For an infinite search, distinguish two compactness arguments.

- **Space of choices.** The [ordinary spectrum](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L619-L635)
  is compact in the pointwise topology. To justify a maximum, keep a
  closed admissible subset and a nonempty family of continuous real
  gains. Supply a real floor achieved by one choice across all tests.
  Bound the threshold above by the maximum of any single gain. The
  feasible pairs of choice and threshold in this closed interval form
  a compact set. Maximize the threshold there. For each higher proposed
  threshold, the open failure sets cover the admissible choices. Extract
  a finite subcover. The required tests can depend on the threshold.
- **Space of tests.** To turn positive gains at a fixed choice into one
  positive lower bound, take the minimum over a nonempty compact test
  space when the gain is continuous in the test. Check every limiting
  test. A limit where the gain vanishes rules out this inference.

Use $g_j=1/(j+1)$ for $j=0,1,\ldots$ as a control. Every finite prefix
through $N$ has optimum $1/(N+1)$, while the full family has optimum
zero. For $g_j=-j$ there is no common real floor at all. Compactness
of the choices cannot fix either issue. Include all charges before
applying these checks.

### Check the cost of passing to a dilation limit

Read the [translation and dilation argument](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L793-L806).
Identify the system you start with, the parameter that moves and the
quantities held fixed. When dividing by a scale, specify the positive
domain and check the origin separately. Use the full binary diagonal
to track normalization. Verify the pair distances after rescaling and
check the limiting values on all tensors at once. Compactness alone
does not justify extracting a common subsequence from an arbitrary
product.

Keep the limiting slope separate from the finite-scale remainder.
As a scalar control, compare $f(t)=\max(0,t-1)$ and $g(t)=t$ on
$t>0$. The costs are strictly ordered at every positive scale, yet
both normalized slopes tend to one. To transfer a strict gain, give
a positive lower bound on the normalized gap in the required domain
or retain and estimate the finite-scale remainder explicitly. This
control tests an inference about limits. It does not construct a
spectral system.

### Test an allowance at every starting placement

Distinguish the price at a displacement from the maximum increase
caused by that displacement. For $f(t)=\max(0,t-1)$ a unit step
costs zero at $t=0$ and one at $t=1$. When a proposed allowance is
uniform in the starting point, repeat the move and telescope to get
a necessary bound. Check that every intermediate placement is legal.
For sufficiency, use a convex secant and compare the far endpoint
with the displaced configuration from the origin. Show that the
cost of this comparison divided by the scale tends to zero. A
bound on the limiting slope alone does not justify this step.

### Check whether limiting prices fit together

Write down which entries must come from one point. As a control, let
the only feasible tables be $(0,1)$ and $(1,0)$. Each coordinate can
be zero, but no admissible table gives $(0,0)$. If a limit argument
needs values outside the valid parameter range, fill all entries with
one admissible table and prove the replacement eventually disappears.

Check compatibility on each common range. For example, if the first
$n$ requests are valid for $0<h<1/n$ for every positive integer $n$,
two finite lists of lengths $m,n$ can be compared for
$0<h<1/\max(m,n)$. No fixed positive $h$ works for all lengths. Verify
that restricting the larger table gives the smaller one on the overlap
and justify passage through the restriction map. After constructing a
common system, prove its proposed price formula separately.

### Check a Euclidean shared-label price

Before using the [flat diagonal law](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L819-L826),
identify the spectral system, the common label and the convex
Euclidean region on which the placement preserves distances. Three
pairwise distances may determine a Euclidean triangle. They do not
supply an isometric image of its filled hull in the spectral space.
A proof that a price would have a given value in such a system
leaves existence and compatibility with arithmetic errors to check.

Use a segment to check the measure and the units. For a standard
real Gaussian, the positive part has expectation $1/\sqrt{2\pi}$.
The [mean width formula](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/ew.tex#L120-L158)
therefore prices a shared bit on a unit segment at one. Using the
absolute projection with the same factor would give two. A single
four-valued label costs two in bit units. Check the logarithm base
before comparing the result with a height or an error exponent.

When a configuration has empty interior in the ambient space,
identify its finite affine span and choose an origin in the relative
interior of the hull. Restrict each projection along the inclusion
and account for its translation term. For a pair of opposite
directions the terms cancel. For a one-sided average prove centering
or reflection invariance before dropping them.

In a density argument write down the operations available on each
space. A closed linear span need not contain products. For example,
the affine functions on the unit interval contain the coordinate
but omit its square. Prove inclusion of the generated algebra, or
supply a different density argument, before applying Stone-Weierstrass.

## Verify a joint price optimum

For a finite matrix of margins, let each column be a permitted choice
and each row a required test. Subtract every known charge first. If
the model permits all convex mixtures of columns, two checks certify
the best worst-case margin.

1. Give one nonnegative column mixture of total weight one. Recompute
   every row and take the minimum.
2. Give nonnegative integer row weights with positive sum. For each
   column compute its weighted average over the rows. The largest of
   these averages bounds the optimum from above. Require agreement
   with the first check before calling the value optimal.

Check both inequalities independently of the optimizer. A negative
upper bound rejects every allowed choice even if mixtures are only a
relaxation. A feasible mixture requires a realization argument before
it gives a tensor witness. Averaging two homomorphisms can break the
product law. When testing upper prices, allow sums of products as
potential obstructions. Passing a list of individual monomial tests
does not establish joint feasibility.

For a synthetic test let $0\le t\le1$ and use margins $2t-c$ and
$3(1-t)-c$ in bits, with a common charge $c\ge0$. The choice $t=3/5$
gives both margins $6/5-c$. Row weights $(3,2)$ give that same average
at both endpoints. Test charges $1$, $6/5$ and $7/5$ for a gain, a
tie and a loss. Corrupt a weight and require the replay to detect the
gap. Use exact fractions when possible and retain unresolved signs
when bounds overlap.

## Build candidates from shared information

1. Generate factorizations, changes of basis, local decoders, placements
   and weights. Write the allowed dependencies of each choice. A common
   parameter must work for all tests that quantify over it.
2. Recover the actual entries, including signs, collisions and zeroes.
   For example, if two records are $(z,r)$ and $(z,s)$ for independent
   bits $z,r,s$, expose $z$ once and keep $r,s$ separate. A third site
   needing both records then needs three independent bits. Two independent
   two-bit labels would also allow inconsistent copies of $z$. Verify that
   each required regrouping is local and retain any residual constraint.
3. Record a lower price and a constructive upper price under the same
   law. Charge selectors, errors, exceptional cases, denominators, height
   and any recovery maps. Substitute into the signed conclusion. Mark an
   unresolved cost as unknown. Prune only when a proved optimistic bound
   for the **whole class being discarded** cannot give a strict gap.
4. Save a witness for a successful candidate. For a claimed optimum also
   give a matching inequality or dual certificate over the stated domain.
   A finite grid certifies only its enumerated choices. Label failure of
   one representation separately from failure of a larger family.

### Audit a weight selection before pricing it

For a [copying construction](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/ew.tex#L47-L117),
record exactly which labels each site can read. Separate the cost
of enforcing the support equation from the cost of selecting a layer
on that support. Check the sign of the total deviation on every
nonzero coefficient. Local weights may have different signs.

Test two copies first. If deviations of $-1$ and $1$ are both allowed,
their sum can vanish without either copy having zero deviation. For
a minimum layer, verify that every deviation is nonnegative and that
the layer of the tensor power is exactly the power of the layer.
Count the possible local weight tuples at each power before taking
a limit. Verify that the number of sites and the weight bounds used
for the original tensor stay fixed during this argument.

Keep the conclusion in its proved form. A comparison of spectral
evaluations alone does not supply exact local maps for one copy.

### Compare layer selection with transmitting a check value

When collisions prevent decoding, let each reader propose its own
output label. Write out every agreement check and test whether an
inconsistent tuple can pass. Two labels with the same local
observations are an immediate test for any claimed local inverse.

Try restricting to a layer and, separately, retaining the labels
and sending the layer index where it is needed. Charge the latter
on each affected wire. For two independent product alphabets enlarged
by a factor $q\ge1$ each, with fixed log-price weights $c_1,c_2\ge0$,
the additional charge is $(c_1+c_2)\log q$. It vanishes at $q=1$.
A lower charge for shared information needs its own construction.
Recheck decoding after any tag is removed.

### Price a shared selector and its output together

For the [shared evaluation step](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/build/ew.tex#L47-L117),
write one product of local columns before summing. Every reader
uses the same node. Put the interpolation coefficient at one reader
only. Putting it at two readers squares it. Verify the degree bound
on the actual nonzero input support and count distinct nodes in
the field. A field extension needs an explicit transfer argument.

Before subtracting the price of a returned label, check the full
product identity. With two binary symbols, the pairs 00 and 11
give both correct projections but miss 01 and 10. Test coefficients
as well as support. Verify fixed padding at sites outside each
reader set. Both sides must use the same spectral point.

Keep these two ways to remove a cost separate.

- For cancellation, identify the same tensor on both sides and
  prove its evaluated value is positive. A zero factor gives no
  comparison.
- For a fixed multiplicative overhead, prove that the construction
  works on all repeated squares, including the local regroupings.
  Take the corresponding roots. An overhead of two paid once
  tends to one after taking roots. A factor of two per copy stays
  two. If the reference value vanishes, use the original inequality
  directly before dividing.

## Test dimensions before searching for matrix entries

If local maps must reproduce an identity on every letter, restrict both
indices of that identity to the same subset. Keep the maps and all other
alphabets fixed. Try both assignments of the free indices to rows and
columns. Write an explicit matrix product in each orientation. Count the
intermediate coordinates, including any ordered pairs needed to carry
indices across the cut. Compare with the size of the surviving identity
using a rank theorem valid over the actual coefficients.

Maximize the deficit over all permitted subset sizes. For a concave
quadratic check the nearest integers to its vertex, clipped to the
allowed interval. As a control, $1-(d-3)^2$ is negative at $d=1,5$
and positive at $d=3$. Checking only the smallest and largest subsets
would miss the violation.

Keep the conclusions distinct.

- A dimension violation rules out the stated factorization. Passing
  the test leaves the entry equations to solve.
- A failure after adding the separate price bounds rules out that use
  of those bounds. For example, two relative masses of $3/4$ each
  cost $3/2$ together under addition, despite each being below one.
- A joint estimate can use additional cancellation. Keep that question
  open unless the proof also controls the actual combined array.

When readers coincide, check the product of their local coefficients
at that site and count each summed symbol once. Recover the original
entry, including its multiplicity, before pricing the wires.

## Test the search without supplying the answer

Keep a known construction out of the generator inputs. Require recovery
of its defining identities, price and final implication. Record whether
the output was generated, selected from a supplied list or merely replayed.
Run these small controls before scaling up.

- **One placement.** For three planar sites write their pair distances
  as $a+b,b+c,c+a$ with $a,b,c\ge0$, $a+b+c=1$. The arms are the half
  detours obtained by subtracting the opposite side from the sum of the
  adjacent sides and dividing by two. The three test margins $3a,3b,3c$
  have common minimum at most their average, one. Equal arms attain one.
  Optimizing each separately would incorrectly return three for the joint
  test. These are synthetic margins, measured in bits.
- **Choice versus addition.** At width one, take three implementation
  costs $C-3a,C-3b,C-3c$ for a common target price $C\ge3$. If all three
  blocks must be paid for, the margin using the direct sum is
  $-\log_2(2^{-3a}+2^{-3b}+2^{-3c})$. Its maximum is $1-\log_2 3<0$
  by arithmetic-geometric mean, attained at equal arms. This rejects that
  cost estimate. An ordinary sum could admit a cheaper joint construction.
- **Geometry.** In the [matrix multiplication argument](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/build/intro.tex#L141-L200),
  divide the perimeter by the three-way shared-label rate. A nondegenerate
  Euclidean triangle gives two. For a unit-arm tripod with rate $8/3$
  the ratio is $6/(8/3)=9/4$. The rate is a substantive hypothesis in
  this calculation. The distances alone do not establish it. Require a
  separate proof before accepting a new geometry.
- **Adelic normalization.** For $T=\operatorname{diag}(1,p^m)$ with
  $p$ prime, integer $m\ge1$, and two sites at distance one, use the
  [direct sum and scalar laws](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L151-L244). In natural logs the
  loss at $p$ divided by $\lambda>0$ is
  $(\log 2-\log(1+p^{-\lambda m}))/\lambda\le m\log p/2$ by
  arithmetic-geometric mean. Other primes contribute zero. The height
  $\log(1+p^{2m})/2$ exceeds that bound. A large local valuation in this
  example cannot by itself contradict the height inequality.
