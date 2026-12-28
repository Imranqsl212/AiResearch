# How much asymmetry would change the decision comparison?

## Retrospective plan

27 December 2026 UTC. The registered result and the [reader](../paper/xq6eu_tse/OBSERVERS.md), [referral](../paper/xq6eu_tse/REVIEW_BUDGET.md) and project summaries were known when this question was chosen. I have seen the mechanism and the signs of directional disagreements. This is an algebraic stress test on saved decisions. It measures no user's preferences. The point of this exercise is to establish which statements actually need the assumption that the two directions of a mistake matter equally.

Keep the registered distribution of requests, reliabilities, layouts, projects, profiles and eight calls. Do not change the prior that the prompt states. Keep adjusted Rnj. A mismatch when the request is for setting 0 costs 1 + a and one when it is for setting 1 costs 1 − a, per call. Correct calls cost zero. Each pair of directional costs sums to two. This normalization keeps the project scale fixed. The same costs apply to all arms, orders and profiles. The option index is a file identity, with no universal meaning such as “the old default”.

For a maximum ratio K ≥ 1 between the two positive costs within a project, compute sharp lower and upper contrasts when (i) a is common across projects, (ii) a varies by project. Also report the limiting nonnegative-cost case. Use K = 1, 2, 5 and 9, and derive the exact smallest ratio that can erase a sign, if any. Report the minimum number of projects that would need an imbalance to reach zero at those caps. Retain the full sample even in constructions with unaltered costs elsewhere. A boundary is adversarial and can depend on outcomes.

Use three fixed comparisons on the implemented panel, with positive sign favoring the second rule.

* Hidden minus stated. At K = 1 this must reproduce the registered contrast.
* Stated minus posterior, both probability orders weighted equally.
* After passing the separate check, disagreement-based referral minus probability-based referral at matched coverage, conditional on automatic acceptance. Use the same randomized allocations as the archived comparison. Do not optimize a new ranking or count referred decisions as repaired.

For the latter two comparisons use the actual answers in the diagnostic arm only where specified. No new significance tests. Report normalized cost per 100 calls, distinguishing this from a probability once the penalties differ. Keep the supplement outside the frozen reviewer edition until the author decides how much post hoc material belongs in a paper.

Check the result in two ways. Reconstruct request-specific costs from the saved evidence and compare with the existing directed slopes and the referral ledger. Verify the extrema and sparse certificates by a separate enumeration of binary directions on two halves of the panel, combining independent half extrema by count. Add synthetic cases for cancellation, shared observations, identified versus unresolved checks and impossible sign erasure. No new measurements or upstream source execution.

## Result on the archived panel

Local plan commit `49385005`. **The sign of the main comparison depends on which mistakes cost more.** With one common pair of penalties across projects, missing setting 1 would have to cost 611/179 (3.4134) times as much as missing setting 0 to reach zero. If either direction can be the costly one in each project, 407/263 (1.5475) is sufficient and necessary. Every project keeps weight 1/30, and every profile keeps weight 1/3. A zero of this cost contrast does not erase a single observed mismatch.

For example, P05 (json5, quote_keys) has identical calibration outcomes. Its [two conditional differences](../paper/xq6eu_tse/results/observer_slopes.csv) are −7.8125 and +7.8125 percentage points when the request is respectively False or True. Both requests still have probability 1/2. The equal-cost contrast for this project is zero. If missing True costs twice as much, take costs 2/3 and 4/3. The contrast within P05 becomes +2.6042 normalized units per 100 calls. This example assigns no preference to actual json5 users. Option 0 has no general semantics. In P22 it is True.

### How far can the main comparison move?

Each range is in **normalized cost units per 100 calls**. Positive favors stating the rate. The minimum counts allow separate directions by project and symmetric costs on every other project. Each extremum is a separate hypothetical assignment.

| Maximum ratio | One common imbalance | Different imbalances by project | Minimum projects to reach zero |
|---:|---:|---:|---:|
| 1 | −0.7500 | −0.7500 | Impossible |
| 2 | [−1.2072, −0.2928] | [−1.9132, +0.4132] | 9 |
| 5 | [−1.6644, +0.1644] | [−3.0764, +1.5764] | 4 |
| 9 | [−1.8472, +0.3472] | [−3.5417, +2.0417] | 3 |
| One direction may cost zero | [−2.1215, +0.6215] | [−4.2396, +2.7396] | 2 |

One certificate at ratio two puts a = −1/3 in P01, P04, P05, P10, P12 and P15, a = +1/3 in P07 and P09, and a = 31/240 in P22. Elsewhere a = 0. This yields exactly zero. Increasing a in P22 to 1/3 makes the difference positive. The programs were chosen for this example by the size of their measured slopes. They provide no independent evidence about severity.

### Two other comparisons

Both averages remain positive even if one direction is assigned zero cost in every project. These are separate bounds on existing rules. There is no assumption that the same assignment realizes both extrema.

| Difference per 100 calls | Equal costs | Different imbalances, ratio at most 2 | Entire nonnegative range |
|---|---:|---:|---:|
| Stated minus posterior, all calls | +4.0243 | [+2.7266, +5.3220] | [+0.1311, +7.9175] |
| Disagreement minus probability referral, accepted calls | +4.8048 | [+4.1962, +5.4134] | [+2.9791, +6.6305] |

The last comparison keeps the two recorded orders equally likely and retains the same starting population. It divides the joint cost contrast by the common acceptance mass 4969/7200. It does not give projects with few passes the same conditional weight as projects with many passes. Each contributes one thirtieth of its joint mass before division. The [referral assumptions](../paper/xq6eu_tse/REVIEW_BUDGET.md) include a correctly specified distribution and a previously executed control check. No human repair outcome or cost of a review was observed.

### Derivation and independent check

Let x and y denote a project's contributions for requests 0 and 1, already weighted by their probabilities and the project share. For referral include the single pooled denominator. The weighted difference is (1+a)x + (1−a)y. Put b = Σ(x+y), g = x−y and r = (K−1)/(K+1). The admissible range for a is [−r,r]. The extrema are b ± rG. For common a, G = |Σg|. For separate choices, G = Σ|g|, attained by aligning each sign separately. For the main comparison b = −3/400 and the two G values are 79/5760 and 67/1920. When G exceeds |b|, solving rG = |b| gives K = (G+|b|)/(G−|b|). If G equals a nonzero |b|, only the limiting case reaches zero. For any fixed number of changed projects, selecting the largest absolute slopes maximizes displacement. The last project can be adjusted continuously.

The [replay](xq6eu_costs.py) verifies the archived S8 digest using the article's second reader. For each project and profile it crosses two requests, two rates, ten runner tickets, four layouts and two probability orders. Those 320 equally weighted evaluations reuse decisions. The [alternative check](test_xq6eu_costs.py) starts with the saved layout table, uses conditional request masses and a referral cutoff, and compares all 540 directional differences, 90 acceptance masses, both sets of signed slopes and all 90 matched referral contrasts. It enumerates 32,768 binary assignments per half of the panel, joins extrema over all 31 possible support sizes and evaluates each reported zero certificate with fractions. The arithmetic routes share a study and software provenance. They cannot establish external replication.

~~~sh
python3.11 -ISB reproduction/xq6eu_costs.py
python3.11 -ISB reproduction/xq6eu_costs.py --json
python3.11 -ISB reproduction/test_xq6eu_costs.py -q
~~~

The zero-cost case is a boundary, not an estimate. A contract that also changes the relative cost of projects, calls, or exception classes requires another analysis. The registered endpoint remains a symmetric mismatch probability with its original paired interval.
