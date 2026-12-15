# Worked transfer and failure drills

## A modular matching table

**Question.** Can a table of cyclic matches be produced by a short sum of
local pairwise networks? Let $d\ge2$, $h$ be a residue modulo $d$, and
$x,y,z$ run over $\mathbb Z/d\mathbb Z$. Define
$T_h(x,y,z)=\mathbf1_{y=x+h}\mathbf1_{z=x+2h}$. Use complex coefficients,
one site per variable and the unit equilateral triangle.

**Reconstruct.** For fixed $x$ there is exactly one allowed pair. Thus

$$
T_h=\sum_{j\in\mathbb Z/d\mathbb Z}
 e_j\otimes e_{j+h}\otimes e_{j+2h}.
$$

Undo the last two translations separately. This is a diagonal up to local
permutations, with no division by two even for even $d$. The same
permutations preserve the integral lattice and Frobenius norm. There are
$d^3$ entries but only $d$ ones. The cost is $\tfrac32\log_2 d$. Each
nontrivial flattening sees only $\log_2 d$ bits of rank.

**Test a representation.** Suppose each of $m$ summands is a local
restriction of a single pairwise wire of dimension at most $d$, with a
constant vector at the remaining site. Different summands may use different
pairs. The [sum estimate](costs.md) gives

$$
\tfrac32\log_2 d \le \log_2 d + \tfrac32\log_2 m,
\qquad m\ge d^{1/3}.
$$

For $n$ independent copies grouped at the same three sites, the identical
argument with wire dimension at most $d^n$ gives $m\ge d^{n/3}$. This
excludes subexponentially many such summands for fixed $d$. It makes no claim
about the optimal number, algorithms using larger networks, or a sum with
extra uncharged shared randomness.

**Approximate version.** Undo the permutations before applying the
two-error theorem to the bare diagonal power. Use $D_n=d^{3n}$,
$\|Y_n\|_F=d^{n/2}$, diameter one and $\Delta=3/2$. For the error number
$e_n<1$ in the worksheet, a necessary condition is

$$
(1-e_n)(\tfrac12 n\log_2 d-\tfrac32\log_2 m)
\le 3e_n n\log_2 d + \tfrac32\log_2 3.
$$

When $e_n\to0$ and $\log_2 m=o(n)$ the two sides have incompatible growth.
For a constant error, compare coefficients again. The leading test with a
subexponential number of summands needs $e<1/7$. Equality gives no strict
margin by this calculation.

**Change the task.** If the output is $A=\sum_h T_h$ and $h$ is erased, the
old recovery map depends on an unavailable parameter. Indeed $A$ tests
$x+z=2y$ in the residue ring. When $d$ is even, the $y$ rows indexed by
$y$ and $y+d/2$ agree, so the corresponding flattening has rank at most
$d/2$. A local recovery of a $d$-diagonal from $A$ is impossible. If the
original task supplies a selector leg, project to a fixed $h$ before erasing
it. Otherwise price a new argument. This distinguishes a failed readout
from a limitation on all possible bounds.

**Odd $d$ offers a different readout.** Put $f_j(t)=\exp(2\pi ijt/d)$.
By orthogonality of characters,

$$
A=\frac1d\sum_{j\in\mathbb Z/d\mathbb Z} f_j\otimes f_{-2j}\otimes f_j.
$$

When $d$ is odd, multiplication by $-2$ permutes the residue classes.
Each list is a basis, so invertible local complex maps recover the diagonal.
The exact lower bound for the single-wire model follows even after erasure.
The Fourier maps introduce roots of unity and inverse factors of $d$.
Recheck lattices, norms and denominators before claiming a dyadic result.

## Three tests for proposed shortcuts

**Independent copies or one selector?** For two tensors $A,B$ compare
$(A+B)^{\otimes 2}$ with $A^{\otimes2}+B^{\otimes2}$. The former includes
$A\otimes B$ and $B\otimes A$. If one choice is made for the whole block,
the mixed terms are absent. If chosen per coordinate, pay for all surviving
words or prove a compression. A direct sum also requires separate blocks
at every site.

**Can an old valuation be cancelled?** For
$M=[1\ \ 2]$ and $D=\operatorname{diag}(4,1)$ the minimum 2-adic valuation
of a nonzero maximal minor is $0,1,1$ for $M,MD,MD^2$ respectively.
The minimizing column changes. By contrast, the determinant of a square
invertible matrix scales by a common factor. Identify the relevant minor or
basis before subtracting two optimized quantities. This toy example tests a
valuation argument, not a formula for a spectral functional.

**Can a catalyst be removed?** For one multiplicative functional with finite
logarithmic values, a proved restriction $A\otimes C\to B\otimes C$ implies
$H(A)\ge H(B)$. It gives no linear map $A\to B$ by cancellation. For a
supremum of several functionals, additivity itself needs checking. In the
arithmetic setting, also check whether pinning the catalyst introduces
division by a nonunit or destroys the required precision.
