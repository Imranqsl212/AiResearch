# Necessary owner counts for 80% power

This is a stress test of any fixed-horizon procedure with uniform level 1/40.
The [draft decision rule](../registration/README.md) stays unchanged.
Let X and Y be the raw minus masked preservation and repair contrasts of one
owner. Means below average expectations equally over J independent owners,
conditional on the frozen slots and layouts. The null is X mean ≤ 0 **or**
Y mean ≤ −.05. The planning alternative has means (.05, 0).

| Scope of the 80% power requirement | Necessary even J |
| --- | ---: |
| At least one alternative law | 72 |
| Every alternative, using just the two grades with X = ±1 and Y = 0 as a witness | 3,138 |
| Every identically distributed alternative, using both null components | 3,998 |
| Every independent alternative, allowing different laws across owners | **4,046** |

The [final result](../owner_limit/README.md) identifies the uniform minimum of 4,126. The last three counts here are lower bounds. A [separate three-state construction](../power_limits/README.md) strengthens both joint lower bounds to 4,124. See the [other independent calculation](../worst_check/README.md) for the check of that result. Crossing a bound does not establish
power for the complete null family or for the draft decision. At 4,046 owners
the schedule would require 97,104 primary calls and 32,368 confirmations,
with a cap of 149,151,744 generated tokens. These numbers imply no proposed
run, roster, allocation or registration.

## Feasible owner records and assumptions

The table gives one grade per presentation. Use each raw string in the four
contexts in **increasing preservation weight** order. In the CSV's raw
column order reverse the string when start and producer differ. Use the
indicated masked grade in each context and K, R for the two confirmations.

| X, Y in points | Raw | Masked |
| --- | --- | --- |
| 5, 0 | FFKFF for start = producer = 0, FFFFF elsewhere | F |
| −100, 0 | FFFFF | K |
| 100, 0 | KKKKK | F |
| 0, −100 | FFFFF | R |
| 100, −100 | KKKKK | R |
| −100, 100 | RRRRR | K |
| 0, 100 | RRRRR | F |
| 0, 0 | FFFFF | F |
| 80, 60 | RRKKK | F |
| 60, 80 | RRRKK | F |

A K contributes its preservation weight among 1, 4, 5, 6, 9 points.
An R contributes the complementary repair weight. Each masked K or R
contributes 25 points on its endpoint. F contributes zero to both.
Thus RRKKK gives 4(5+6+9) preservation points and 4(9+6) repair points.
Every cell has just one admissible grade. No missing or invalid grade is used.

We assume the law class admits these complete records and the mixtures used
below. This includes an opposite implementation passing the checks (R) and
an accepted edit failing a required check (F). Within-owner dependence may
be arbitrary. Auxiliary observations can have the same conditional law given
the record under each hypothesis. This allows even a procedure reading all
grades and controls to be bounded by the calculations below. The construction
proves feasibility under the scoring constraints. A particular frozen model,
task frame or extra restrictions on the response law might exclude it. The
power requirement concerns the primary claim alone.

## A ceiling at every alternative

Take any independent planning alternative. In each slot independently keep its
entire law with probability 20/21, otherwise substitute (−1, 0). The resulting
X mean is zero. With probability (20/21)^J all slots retain their original
laws. Any rejection probability π at the alternative therefore satisfies

    π ≤ min(1, (21/20)^J / 40).

The bound is .798693670307 at J = 71 and .838628353823 at 72. Substitution
of (0, −1) with probability 1/20 gives the weaker repair bound of 68 owners.
The first ceiling is sharp for *some* alternative when randomization is allowed.
Take all pairs deterministically (.05, 0) and reject with the displayed
probability only if all pairs equal this value. For a null law let tᵢ be the
probability of that pair in slot i. The slot means are at least 1.05tᵢ − 1
and tᵢ − 1. The average tᵢ is at most 20/21 or 19/20 under the respective
null. Independence and the arithmetic–geometric mean inequality bound the
all-pairs probability by (20/21)^J. This randomized witness concerns the
mathematical ceiling only. The draft rule requires positive sample variances.

## A simple binomial obstruction

Independently assign (1, 0) with probability p and (−1, 0) otherwise.
Compare p = 1/2 under the null to 21/40 at the alternative. The count K of
positive records has a strictly increasing likelihood ratio. The most
powerful test rejects above k and randomizes at k with probability

    γ = (1/40 − Pr₀[K > k]) / Pr₀[K = k].

The corresponding power is Pr₁[K > k] + γ Pr₁[K = k]. At 480 owners this
ceiling is **.193635016933**. At 3,137 it is .799989204302 and at 3,138
it is .800044996844. The optimum is nondecreasing because one can ignore an
extra draw. This proves the 3,138 bound even allowing randomization. The
draft rule itself can never pass this witness because Y has zero variance.

## Sharpening the bound with both null components

Consider a count from n independent Bernoulli draws with probabilities
pₓ < pₐ < pᵧ under the preservation null, alternative and repair null.
Additional observations conditional on the draws have a common law and can
be simulated. Given the count, the sequence is uniform over its permutations
under all three laws. It suffices to optimize rejection probabilities by count.

Write x, a, y for the three binomial mass functions. Reject inside (L, R)
and randomize at the two endpoints to give size exactly 1/40 under both
nulls. A candidate with both probabilities in [0, 1] is optimal. To see this,
choose λ and μ solving a = λx + μy at L and R. They are positive since x/a
decreases and y/a increases. Their weighted sum λx/a + μy/a is a strictly
convex sum of exponentials, below one inside and above one outside.
The candidate therefore maximizes the sum of rejection probabilities weighted
by a − λx − μy. It spends both size allowances, so no feasible test has
higher alternative power. This proves optimality for the two simple nulls.
Adding other nulls can only lower the attainable power.

**Identically distributed owners.** On success use (1, −1). On failure
draw (−1, 1) with probability .9 and (0, 1) otherwise. The means are
(1.9p − .9, 1 − 2p). Take (pₓ, pₐ, pᵧ) = (9/19, 1/2, 21/40) and n = J.
At 3,996 owners the optimum is .799846368661, rising to .800048861311
at 3,997. This gives the even threshold of 3,998.

**Different laws by slot.** For even J ≥ 3,138 put m = floor(27J/28).
Then m/J ≥ c = 27/28 − 13/(14 × 3138) because the fractional part is
at most 13/14. Set δ = 1/(40c). Use m informative owners with records
(1, −1) on success and (−1, 1) on failure. Use probabilities

    (pₓ, pₐ, pᵧ) = ((1 − δ)/2, (1 + δ)/2, (1 + 3δ)/2).

The other J − m owners have a common law across the three hypotheses.
Independently per owner, draw (0, 0) except with probability
r = J/[28(J − m)]. In that case draw (.60, .80) with probability
b = 140δm/J − 3 and (.80, .60) otherwise. Both probabilities lie in
[0, 1] by c ≤ m/J ≤ 27/28. These auxiliary owners supply expected totals
(.05J − δm, δm). The informative owners add (δm, −δm) at the alternative.
Moving to either null lowers its respective endpoint by 2δm/J ≥ .05.

For n = m = 3,899 the optimal band (1960, 2040) gives **.799983235719**.
At 3,900 the band (1961, 2041) gives .800195000103. The auxiliary draws
are independent of the informative sample and identically distributed across
hypotheses at each J. Thus the ceiling depends only on m and is nondecreasing
in m, even though the auxiliary law changes with J. Every even J from 3,138
through 4,044 has m ≤ 3,899. Smaller J are excluded by the simple binomial
obstruction. This proves the 4,046 necessary bound.

## Reproduce

Run from the workspace root using Python 3.11+ and the standard library.

~~~sh
python3 -I -B -S paper/astra_next/floor_check/verify.py
~~~

The [checker](verify.py) passes all ten records through the public calculator
in memory. It checks the heterogeneous means at each relevant even J, both
size equations, positive dual weights and exact power comparisons before
emitting JSON. The field `minimum_even_owners` lists necessary counts.
Each row of `certificates` gives a binomial count size `n` (owner count for
contamination), `power`, `reaches_target` and any boundary counts and mixing
probabilities. Only `heterogeneous_joint` uses m in place of J. Probabilities
are rounded to 12 places for display. A failed check exits nonzero.
