# Transfer across places

## Simultaneous height comparison

Use [Simultaneous adelic comparison](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L124-L244)
for a nonzero placed tensor $T$ with algebraic integer entries. Use **natural
logs** here. The theorem supplies one geometric functional $H$ and one law
on $(v,P_1)$ at each prime $p$ for all such tensors and all $\lambda>0$.
On a number field $K$ the marginal at $v\mid p$ has weight
$[K_v:\mathbb Q_p]/[K:\mathbb Q]$, with $|p|_v=p^{-1}$. For positions
$\mathbf x$, the same draw gives

$$
P_\lambda(T;\mathbf x)=\lambda P_1(T;\mathbf x/\lambda),
\qquad P_\lambda(c)=\lambda\log|c|_v .
$$

For every draw in the support $P_\lambda(T)\le H(T)$. The aggregate bound is

$$
\sum_p\mathbb E_p[H(T)-P_\lambda(T)]
\le \lambda h_\infty(T),\qquad
h_\infty(T)=\frac1{[K:\mathbb Q]}
\sum_{\sigma:K\hookrightarrow\mathbb C}\log\|\sigma T\|_F .
$$

For a contradiction, lower-bound the total loss above the height budget.
One can drop unselected primes since losses are nonnegative. Within a prime,
keep the same draw for coupled tests. A favorable place needs its actual
probability. Local decompositions may vary, but must describe the same
global tensor in the same placement. Check integrality of maps including
any inverse used. If clearing denominators, recompute both local prices
and the height. A nonzero integral scalar saturates the bound by the
product formula. A test that earns a strict gain on that input is wrong.

For [a label already readable at sites](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Simultaneous-adelic-comparison-and-arithmetic-tensor-geometry-December-14-2026/build/main.tex#L1878-L1902),
let a nonzero sum carry copies of the same $q$-valued label at every
site in nonempty $A$. Recording it also on $B$ adds at most
$(W(A\cup B)-W(A))\log q$, with $W$ the planar half-perimeter. Exhibit
the existing records first. A joint predicate on separate inputs
requires its own construction.

## Approximation and transfer

The [source's transfer section](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L5560-L6241)
contains several distinct impossibility theorems. This worksheet is for
checking applicability. Consult its definitions and full hypotheses for a
proof. Do not take a complex norm of a finite-place approximation.

### Set up one common object

1. Choose a scale $J\to\infty$. In the cited section “polynomial” means in $J$
   with fixed data held fixed. Precision $P$ dominates all powers of $J$ but
   $\log_2 P$ is polynomially bounded. Record which objects may vary with $J$.
   The spectral gap $g$ tends to zero and is at least inverse polynomial.
2. Identify a product of shared labels $X$ with cost $w$. Take $S$ to be the
   union of the supports. Check $1\le\Delta(S)\le3$ and a polynomial bound on
   the binary logarithm of its full entry count. Every comparison uses that
   format. Normalizing the placement changes the value of a proposed gap.
3. Give the number field $K$, degree $r$, discriminant, embeddings, bases,
   distinguished embedding $\iota$ and tensor $T$ over $K$. Bound the logs
   of $r$ and the root discriminant polynomially. For each place $v$ over
   $v_0$ use $d_v=[K_v:\mathbb Q_{v_0}]/r$ and extending absolute values.
   Count a complex place with its local degree. Never count its two embeddings
   again as two places.
4. For the tuple $A$ of entries, use
   $h_v(A)=\log_2\max(1,\max_{a\in A}|a|_v)$ and
   $\operatorname{size}(A)=\max_{v\mid\infty}h_v(A)+
   \sum_{v\nmid\infty}d_v h_v(A)$. The finite sum has finite support.
   This charges a common denominator once. Track errors separately, in
   Frobenius norm over the complex numbers and maximum entry norm at a finite
   place. For example, over the rationals $(1/6,5/6)$ has size $\log_2 6$.

### Prove uniformity before estimating precision

A certificate exhibits an integral polynomial tensor $\Phi$ and one assignment
giving the desired array. Its value bound must hold for **all complex
assignments**, including degenerate ones. For a wire network, let the local
matrix entries vary. The same wire cost works for all of them. Then bound
total degree, the logarithms of one plus the entrywise polynomial coefficient
one-norms, and the sizes of the assigned parameters in the source's ranges.
A numerical rank drop at a single assignment does not give this certificate.

For both routes below start with $\operatorname{size}(T)\le H$ and
$\|\iota(T)-X\|_F\le 2^{-P^{1/5}}$. Keep the following tests separate.

- **Archimedean route.** Check $P\le H\le 2^{\mathrm{poly}(J)}$ and a
  certificate at most $w+1$ for every embedding. Outside the distinguished
  place, exhibit places of total weight $\rho>0$ admitting $Q$-bit
  approximations with certificates at most $w-g$. Check the upper size bound
  on $Q$ and $\rho Q\ge H/g^4$. The alternative involving a congruent integral
  target has its own norm and precision conditions. Read those separately.
- **Finite-prime route.** Check $P\le H\le P\,\mathrm{poly}(J)$,
  superpolynomial $Q/P$ and polynomially bounded $\log_2 Q$. Fix the prime,
  base field, geometrically integral parameter variety, chart and generic
  local point as in the source. Supply compatible realizations over a set of
  places of at least inverse-polynomial weight. At each, require $h_v(T)\le H$
  and a $Q$-bit approximation by a polynomial family of degree at most $P$
  and joint coefficient size at most $Q\,\mathrm{poly}(J)$. For arbitrarily
  large fixed $C$ and all sufficiently large $J$ depending on $C$, check the
  complex approximations to $QJ^C$ bits with certificate bound $w-g$ for
  each selected place and embedding, on every sheet over at least half the
  base measure in the prescribed polydisc. The polynomials, gap and certificate
  bounds cannot be chosen after $C$.

The cited theorems exclude sequences satisfying their respective full
hypotheses. A single favorable place without enough weight, missing sheets,
or a precision estimate valid at only one $J$ leaves the transfer open.

### If adapting the proof itself

Write the proposed trace of a scalar multiple of a tensor power as a sum over
embeddings, including the distinguished term. Budget the multiplier at *all*
places, including the degree and discriminant cost in the covering step.
Prove the intended integrality or divisibility. For finite-place corrections,
expand into a common monomial basis, lift scalars, and account for the complex
interpolation used to reconstruct coefficient tensors. Verify the denominator
and norm costs after rounding. A sum of trace terms may cancel the very term
you meant to isolate.

Before taking powers with an error, expand the mixed terms and pay the
binomial multiplicities. An approximation $Y+E$ can produce a term of size
$\|Y\|^{t-1}\|E\|$ in the $t$-th power. The cited congruence argument uses a
truncation to handle a large $Y$. An unproved truncation is a distinct missing
lemma. Return to the [two-error test](costs.md) only with the actual
decomposition in hand.
