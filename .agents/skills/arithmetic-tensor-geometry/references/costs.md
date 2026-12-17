# Planar costs and the two-error test

Source for the formulas below — [Arithmetic tensor geometry, introduction,
“Planar spectral functionals and the two-error bound” and “Lower bound per
copy”](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L217-L300).
Use binary logarithms throughout this sheet. The reference switches to
natural logarithms in some later applications.

## Exact lower and upper bounds

Fix a nonempty finite set $S$ in the Euclidean plane. At a site, group
all its tensor factors. For $\varnothing\ne I\subseteq S$ let $\Delta(I)$
be half the perimeter of its convex hull, the segment length for collinear
points, and zero for one point. For a positive integer $d$ define

$$
D_I(d)=\sum_{j=1}^d\bigotimes_{x\in I}e_{x,j}.
$$

Use unit factors outside $I$. For a product $Y$ of independent such
diagonals, the common logarithmic value for the reference's compatible
complex spectral systems is

$$
w(Y)=\sum_{\nu=1}^r\Delta(I_\nu)\log_2 d_\nu .
$$

For a wire between two sites use the distance between them. For the ordinary
trivial valuation a nonzero scalar has zero cost. A zero tensor has logarithmic value $-\infty$.
Never assign the diagonal formula to a general array just because it uses
the same indices. Prove a restriction **from the array to the diagonal** for
a lower bound, or **from a wire product to the array** for an upper bound.

Suppose $Z$ is an ordinary sum of $m\ge1$ local restrictions of wire
products. For summand $k$ let $C_k$ be the sum over its wires of distance
times log dimension. The supremum $\mathcal P$ in the source satisfies

$$
\mathcal P(Z)\le U=W\log_2\left(\sum_{k=1}^m 2^{C_k/W}\right)
\le\max_{1\le k\le m} C_k+W\log_2 m,\qquad W=\Delta(S)>0.
$$

For $W=0$ take $U=\max_k C_k$. Group coincident sites first. At one
functional the middle expression with the actual block prices gives the
exact price of the direct sum with disjoint blocks at **every** site.
Local maps add the blocks at the common output. This proves the upper
bound for an ordinary sum, even if summands cancel. To assert equality
give a reverse restriction or a matching lower bound. Apply the formula
before maximizing if the same functional has to serve several blocks. A sum of powers with a selector common to all
copies pays once for that selector. Independent selectors can cost linearly
in the number of copies.

## Simultaneous errors

Check an entrywise identity $Y=Z+G+L$ in the same format and bases. Here
$Z$ has entries in $2^{-b}\mathbb Z$ and $G$ in $2^q\mathbb Z$, for integers
$b\ge0$ and $q\ge1$. Bound the Frobenius norm of $L$ in that identity.
A small residual in one entry or an average signed residual does not give
this bound. Write $D$ for the product of the ambient dimensions, including
zero entries, and $s=\operatorname{diam}(S)$. Put

$$
e=\log_2(1+3\|L\|_F/\|Y\|_F)+\frac{b}{b+q}.
$$

Require $e<1$. In this notation the cited theorem gives
$(1-e)(w(Y)-\mathcal P(Z))\le e\,s\log_2 D+\Delta(S)\log_2 3$.
Substituting the upper bound gives the following **incompatibility test**.

$$
(1-e)(w(Y)-U)-e\,s\log_2 D-\Delta(S)\log_2 3>0 .
$$

A positive result rules out the proposed representation. A zero or negative
result is inconclusive. In the exact case $Z=Y$, use monotonicity directly
to avoid the additive constant.

For a fixed $Y$ powered $n$ times, the target cost is $nw(Y)$, the format
has $D^n$ entries, and its norm is $\|Y\|_F^n$. If $b_n/q_n\to0$,
$\|L_n\|_F/\|Y\|_F^n\to0$ and $\log_2 m_n=o(n)$, the largest wire cost
must be at least $nw(Y)-o(n)$. Recheck every term if the base tensor,
placement, or dimensions change with $n$. In particular, $e_n\to0$ alone
need not control $e_n\log_2 D_n$ for a growing base format.

## Retain the two errors separately

Use the [modular approximation theorem](https://github.com/openai/math/blob/d8a83e95f2784780115951f4e26343f0de305676/preprints/Arithmetic-tensor-geometry-December-11-2026/build/main.tex#L2030-L2065)
when the two residuals have different costs. Assume existence of a modular
spectral $k$-flat. If proving existence inductively, check the dimension
already available. Use a shared-label product in that flat and take
$\mathcal P_k$ over the **whole** flat for the chosen real or complex field.
Write $M$ for the even radix, $M\ge2$, to avoid confusion with entry count.
Require the same decomposition with lattices $M^{-b}\mathbb Z$ and
$M^q\mathbb Z$ respectively. Set $\alpha=\log_2(1+3\|L\|_F/\|Y\|_F)$,
$\beta=b/(b+q)$, $\theta=1-\alpha-\beta>0$ and
$K_A=\max(0,\mathcal P_k(A)-w(Y))$, with $K_0=0$. Then

$$
\theta(w(Y)-\mathcal P_k(Z))
\le\alpha K_L+\beta K_G+\Delta(S) H_2(\theta,\alpha,\beta).
$$

Here $H_2$ is Shannon entropy in bits, with $0\log_2 0=0$. Upper-bound
each price uniformly before testing for a contradiction. If $b=0$ and
$L=0$, the entire right side vanishes, even with nonzero $G$. In particular
an integral lift modulo two has price at least $w(Y)$. For $G=0$ the
source also allows arbitrary $Z,L$ over the field with $\beta=0$.

## Entries to include in a calculation

| Quantity | How to audit it |
| --- | --- |
| $D$ and $\|Y\|_F^2$ | Count all entries separately from the sum of their squared magnitudes. |
| $b,q$ | Check every reduced denominator and the minimum divisibility across the actual residual. |
| $\|L\|_F$ | Square, sum over the full array and take the square root. Bound amplification by local operators. |
| $m,\max C_k$ | Count all actual summands and the most expensive one, including corrections. |
| Final margin | Round the target down, costs and errors up. Use an upper error endpoint only after verifying a positive cost gap. |
