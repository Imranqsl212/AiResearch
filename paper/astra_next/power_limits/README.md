# What can more owners buy?

**Nine owner accounts are far too few for the proposed confirmation.** Even granting nine independent observations, the largest possible power at the planning alternative is 3.88% when the test must control its error for all the grade distributions below. The [ten-project pilot](../transfer/README.md) describes those projects. It cannot settle a claim about other projects by repeating layouts.

This section is a theoretical analysis prepared during the exploratory pilot. It does not change the [draft calculator](../registration/README.md) or any assignment. All records used here are artificial.

[Exact bounds](bounds.json) · [First independent check](../floor_check/README.md) · [Second independent check](../worst_check/README.md)

## Which question are we asking?

Use complete paired grades from J independent owner groups. Each owner contributes two raw minus masked contrasts, X for preservation and Y for repair, each between −1 and 1. The two endpoints within a group can be dependent. Means average expectations over groups with equal weight. Require rejection probability at most 1/40 whenever mean X ≤ 0 **or** mean Y ≤ −.05. The planning alternative has means (.05, 0). Consider the joint positive claim alone, with no requirement on the observed magnitude or the absolute repair rate.

| Question | Independent owners | Interpretation |
|---|---:|---|
| Can the proposed rule ever pass? | 12 | First even size with any passing grade record. |
| Can some uniformly valid test have 80% power for even one favorable law at these means? | 72 | First even size, allowing randomization. The witness exploits constant effects. |
| When does the simulation first clear its 80% screen for the proposed test? | 480 | Only the [specified set of synthetic scenarios](../planning/README.md) for the primary target. |
| How many guarantee 80% for every admissible law with a suitably chosen test? | **4,126** | Exact minimum for randomized tests in the complete-grade problem. |
| Does this last guarantee hold for the draft test? | Never | It requires positive sample variance. One admissible law is constant. |

These results allow arbitrary independent probability laws on all grade vectors admitted by the scoring scheme. A null can change an entire owner's record, including all tasks or repeated attempts jointly. The proofs do not require two real projects that attain every extreme grade. They stress what can be proved from score constraints alone. If substantive evidence rules out such laws or a fully specified finite frame fixes sampling probabilities, this class can be too broad. Conversely, the independent-owner calculations need a different argument under cross-owner dependence.


## What can happen in one dataset?

In one start-by-producer context, the five preservation weights in a suitable order are 1, 4, 5, 6, 9. Repair gets the complement to ten. Each raw answer contributes at most the larger weight. Even the best joint total is at most 4 × (9+6+5+6+9) = 140 hundredths. Masked totals are nonnegative. Thus X+Y ≤ 1.40 on every complete grade vector.

The draft requires both products of factors 1+X/2 and 1+(Y+.05)/2 to exceed 40. The geometric mean of the two factors per group is at most their arithmetic mean, hence at most 109/80. Even (109/80) raised to the eleventh power is below 40. With six pairs of groups at (.70,.70) and (.75,.65) each product is 40.909 to three decimals. Both t conditions pass as well. The [control](controls.py) passes these complete synthetic grade strings through the actual draft calculator. This extreme example gives every masked file a failed behavior grade.

## Favorable and unfavorable alternatives

At an arbitrary planning alternative, independently replace each owner's entire grade vector by one with (−1, 0) with probability 1/21. The new mean X is zero. With probability (20/21)^J nothing changed. Consequently any rule meeting the level requirement has power at most

    min(1, (21/20)^J / 40).

This gives .038784 or less at nine groups, .108049 or less at thirty and .798694 or less at 71. At 72 the bound is .838629 rounded up. It is attained in the mathematical problem. Only when every pair equals (.05,0), reject with the displayed probability. Under the null the average probability of such a pair cannot exceed 20/21 for the X null or 19/20 for the Y null. The product of the probabilities is at most the average raised to power J. This is a feasibility witness. Rejecting only on exact constancy is unsuitable for a heterogeneous population.


### A second distribution at the same means

Use two classes. The first always gives (1,−1). The second gives (−1,1) with probability .6 and (−.75,1) otherwise. Draw the first class independently with probability p. At p=.5 the mean vector is (.05,0). At p=9/19 the preservation mean is zero and at p=10/19 the repair mean is −1/19. Both are null laws.

Whatever the grades, the geometric mean of the two null likelihoods divided by the alternative likelihood is (360/361)^(J/2). The average of the two likelihoods is at least this large relative to the alternative. Thus power cannot exceed (361/360)^(J/2) / 40. This gives .048649 rounded up at 480 owners. Compare with .193636 when using the single-endpoint obstruction in the [independent derivation](../floor_check/README.md).

At 480 groups the first-class count 240 uses less than the available size. The best simple test accepts the alternative there and at equal fractions of counts 239 and 241, exhausting size .025 under both nulls. To see optimality, the likelihood of the equal mixture of nulls relative to the alternative increases with distance from 240. Spending the size budget from the center outward maximizes power against their mixture, and the symmetric rule has equal size against each component. The [exact calculation](controls.py) gives power below .048581. Additional nulls can only restrict this test further.

### Three attainable records give a stronger obstruction

Use the three states a=(1,−1), b=(−1,1), c=(.70,.70). The [witnesses](bounds.json) specify raw entries in increasing match count within contexts 00, 01, 10 and 11, then the masked entries in context order. All eight additional confirmation grades can be held identical at perfect delivery. Choose the following probabilities independently for each owner.

| Law | a | b | c | Mean (X,Y) |
|---|---:|---:|---:|---|
| P | 277/560 | 263/560 | 20/560 | (.05,0) |
| Q | .5−.85u | .5−.15u | u = 1/28−.0012 | (0,.04832) |
| R | .525−.15v | .475−.85v | v = 1/28−.0013 | (.09818,−.05) |


Call their J-owner product probabilities P*, Q* and R*. For any rejection function f between zero and one, the size constraints under Q and R give

    E_P* f ≤ 6/40 + sum max(0, P* − 3Q* − 3R*)
           = 1 + 6/40 − sum min(P*, 3Q* + 3R*).

This follows directly by adding and subtracting three times each null expectation. We picked the three probabilities and multiplier for a strong numerical bound. The inequality is valid independently of the search. It uses no empirical outcomes and makes no claim that this is the hardest possible distribution.

Group sequences by counts of a and c because every ordering within a count cell has identical likelihood. At J=4,122 the [integer verifier](overlap.py) sums only 61,341 cells in a rectangle. It starts from exact central multinomial masses rounded down in units of 10⁻⁴⁵, moves left and right by the ratio of adjacent masses and rounds down again each time. Each summand is nonnegative and nondecreasing in the three masses. Truncation and rounding yield a lower bound on the overlap, hence a safe upper bound **.7997890181** on power.

An [independent sum](../worst_check/certificate.json) brackets the full expression between .799789015144150963 and .799789015144150964. Each of the three laws is identically distributed across owners. With fewer observations a test for these same three laws could ignore the extra draws supplied up to 4,122. Thus no smaller size suffices. The argument extends to observing the entire grade vectors and arbitrary randomization, as the histories given the state need convey no additional evidence.

## A test that suffices at 4,200

This is a mathematical existence proof. It is separate from the proposed protocol. For either endpoint Z in [−1,1], independently generate one Bernoulli observation per owner, conditionally one with probability (1+Z)/2. This preserves its transformed mean. Independence across groups is sufficient. We use the randomized reduction in the discussion of the Bernoulli test by [Gossner and Schlag, §4, April 2013](https://gossner.me/assets/papers/finite-sample-exact-tests-for-linear-regressions-with-bounded-dependent-variables.pdf#page=8). Our two-endpoint calculation retains explicit randomization.


Use [Hoeffding, UNC report 128, Theorem 4, equations (24) and (26)](https://repository.lib.ncsu.edu/bitstream/1840.4/2268/1/ISMS_1955_128.pdf) for a sum S of independent binary observations of mean sum m. At integer j ≥ m the CDF dominates that of a binomial with common probability m/J. At j ≤ m−1 it is bounded above by that binomial CDF. Both sources were checked on 15 December 2026 UTC.

Reject a component above k, and at k with probability γ. Determine γ using exact binomial masses at p₀ so size is 1/40. The rejection probability is a mixture of the two strict upper tails at k−1 and k. At the null both cutoffs are at least the mean. At the alternative both are at most the mean minus one. By the stated comparison and binomial monotonicity, the binomial size at p₀ is an upper bound, and power at p₁ is a lower bound.

| Component | p₀ | p₁ | k | Approximate γ | Power at least |
|---|---:|---:|---:|---:|---:|
| Preservation | .50 | .525 | 2,164 | .993290289 | .900071856 |
| Repair | .475 | .50 | 2,058 | .047854064 | .900110824 |

Use the [exact rational cut](bernoulli.py), never the printed γ, for the proof. Require both components to reject. If either null holds, joint rejection has probability at most .025. Summing the two failure bounds gives joint power above .8001826806. This does not require independent endpoints. The proof applies to average means at least as favorable as the planning values. It does not promise 80% power arbitrarily close to either null.


## Closing the gap

Moving the third record to (.8,.6) sharpens the [impossibility result](../triple/README.md). For 4,125 owners there is an admissible law for which even a randomized test has power below .799999. The [exact integer sum](integer.json) and a [second calculation](../triple/certificate.json) agree. The next size admits a randomized test on the actual score polygon. A [separate proof](../owner_limit/README.md) bounds size by .024999573482 and joint power from below by .800006612811, allowing different owner laws and dependent endpoints. Thus **4,126** is the minimum. The simpler binomial construction above remains useful when only the two score ranges are known.

The [numerical verifier](../owner_limit/verify.py) checks the directed bounds used in the argument. The analytic implications, including [Fourier inversion and lattice errors](../owner_limit/fourier.md), require reading the proof. The quoted decimals give bounds for specific constructions. They do not identify the optimal rejection probabilities.

## Implications for a replication

At 4,126 independent groups, keeping the proposed schedule would use 99,024 primary edits and 33,008 confirmations, with a combined generation cap of 152,100,864 tokens. This is **not a proposed run**. The accounting just translates the existence proof into the units used elsewhere. Collecting 4,126 calls on a handful of reused projects would not implement it.

An independent laboratory can instead specify a narrower population, justify a planning distribution for grades and report the chance of success under that distribution with explicit tail checks. The 480-group planning screen illustrates this conditional approach. If there are only a few independent groups, report their individual effects, the sensitivity to removing any one of them and the limits of the sampling frame. Do not sell a pilot as a powered confirmation.

## Reproduction

Run from the checkout or review root with Python 3.11+.

~~~sh
python3 -B -S -m paper.astra_next.power_limits.geometry
python3 -B -S -m paper.astra_next.power_limits.sharp
python3 -I -B -S paper/astra_next/triple/verify.py | cmp - paper/astra_next/triple/certificate.json
python3 -I -B -S paper/astra_next/owner_limit/verify.py | cmp - paper/astra_next/owner_limit/certificate.json
python3 -B -S -m paper.astra_next.power_limits.report
python3 -I -B -S paper/astra_next/floor_check/verify.py | cmp - paper/astra_next/floor_check/records.json
python3 -I -B -S paper/astra_next/worst_check/verify.py | cmp - paper/astra_next/worst_check/certificate.json
python3 -B -S -m unittest paper.astra_next.power_limits.test_limits
~~~

The first independent calculation supplies additional lower bounds by simpler pairs of nulls. The second checks the initial three-state obstruction and the binomial upper bound. The triple and owner_limit directories contain the sharper results. All use exact arithmetic or directed integer bounds. No fitted model, network access or simulated owner sample enters these certificates.
