# Why a balanced count of first rows is insufficient

**Exploratory, conditional on the archived alternatives.** The [local note](CONVENTION_PLAN.md) followed the [sort](DISPLAY_ORDER.md) and [reader](OBSERVERS.md) analyses. This section tests a property of those records. It does not optimize a deployment policy, change the registered weights or validate a recommendation on fresh outcomes.

## A counterexample from idna

The 16 stated layouts for P09 vary the recorded observation, rate, A/B assignment and menu independently. For each of the three profiles, placing the setting labelled B first puts the more probable setting first on exactly eight of these layouts. Giving each posterior order half weight **within** each layout also puts the larger probability first half the time in expectation. Yet, under equal profiles, the [recorded risks](results/sort_cells.csv) are different.

| Message rule | P09 mismatch |
|---|---:|
| Rate only | 5/16 = 31.25% |
| Both probability orders within each layout | 7/24 = 29.17% |
| The probability of the setting assigned to A first | 25/96 = 26.04% |
| The probability of the setting assigned to B first | 31/96 = 32.29% |

The last two rules use complementary replies. They have the same marginal ordering by probability, and average to the within-layout result. One reverses the direction relative to the rate alone. Matching the marginal distribution does not balance the association between ranks and letters. This is a plausible alternative explanation for an apparent gain from the way information is presented.

## A precise condition on the recorded panel

Write p for the probability of printing the larger number first on a decisive item. Probability ties always average both orders in this calculation. With a common p independent of labels, layout, observation and profile, let L and H denote the advantages over rate alone when the smaller or larger probability is first. The advantage is (1−p)L + pH. The [lower and upper envelopes](results/convention_envelope.csv) track the least and greatest advantages across projects, including ties.

Under equal profile weights, all 30 project contrasts are nonnegative exactly when **1/5 ≤ p ≤ 1**. P15 pins the lower limit. Its advantage is −1/60 at p = 0 and 1/15 at p = 1. The aggregate is positive even at p = 0, where six projects have negative contrasts. Nonnegativity in every project is stronger than improving the panel mean. It also gives the weak direction guarantee for any [common reader](OBSERVERS.md) and common project and call weights on these outcomes. There is no single p that achieves this property for both request-specific directions in every project.

What if an interface can vary its order rule by group g? Every row below retains project identity. The grouping becomes finer down the table. Each p_g is a probability conditional on those features. A group shares one probability over all its recorded replies. The table gives two sharp sets within which **all** such assignments preserve the weak direction on every project, at equal profile weights and common reader. In the final column the marginal p is fixed at half within each project, with freedom to correlate it with the listed features.

| Features available to the ordering rule | Widest symmetric range around half | Widest range ending at one | Projects permitting a loss at marginal half |
|---|---:|---:|---:|
| Project | [0.20, 0.80] | [0.20, 1] | 0 / 30 |
| Also observation and rate | [0.20, 0.80] | [0.20, 1] | 0 / 30 |
| Also assignment and menu | [0.25, 0.75] | [0.40, 1] | 12 / 30 |
| Also profile | [0.30, 0.70] | [0.50, 1] | 16 / 30 |

These are worst cases chosen using observed differences. The last column counts projects admitting some adverse assignment, without asserting that any named interface induces all these losses. Purely deterministic policies can sit outside a guaranteed range and still perform well. The results refer only to this joint distribution of choices and test outcomes. No degree of mixing has been selected for future experiments.

### Checking the ranges

Sum the smaller-first advantages within a project to get B, including the original weights. Let d_g be the weighted change in advantage if group g moves from smaller to larger first. Then the advantage is B + Σ_g p_g d_g. For a rectangle a ≤ p_g ≤ b the minimum is

    B + a Σ_g max(0,d_g) + b Σ_g min(0,d_g).

For the centered interval set a = 1/2 − r and b = 1/2 + r. Its loss of advantage from the midpoint is r Σ_g |d_g|. For the second interval set b = 1. Intersect the nonnegative constraints over projects. For a contract dependent on the request, repeat for each directional joint mass. One violated direction suffices as the caller can ignore the other. All calculations fix the true request law. Group choices never use the unobserved request.

For an exact marginal of half, groups within a project have equal weight by construction. Fill half the groups in increasing order of d_g for the minimum and decreasing order for the maximum. The single-group case uses half weight. A separate check uses a price λ for the constraint Σ_g p_g = G/2, with G groups. The sum of the smallest half equals the maximum of λG/2 + Σ_g min(0,d_g − λ) over λ in the slopes. A minimizing allocation attains this bound at a middle slope. The corresponding minimum with max in place of min gives the upper endpoint.

## Is this a property of all three profiles separately?

No. At balanced order the posterior comparison has a positive typed mean for any mixture of the three implemented profiles. To obtain nonnegativity in **every project**, the mixture has to fall in a smaller polygon of the profile simplex. A transfer of 2/15 of the total weight from OLMo to adjusted Rnj reaches equality on P09. The weights then are 1/5, 7/15 and 1/3 for OLMo, Rnj and Gemma. An arbitrarily small further transfer produces a negative contrast there. The corresponding boundary for larger first is at distance 1/9 and involves P14. For smaller first, no mixture meets the projectwise requirement. Across just the three implemented configurations, no single weighting makes H1 weakly positive on every project or weakly negative on every project. The H1 *mean* reaches zero at distance 12/53 from equal weights by shifting mass from OLMo to Gemma. These distances are sensitivity measures. They do not authorize reweighting the registered analysis or extrapolation to the original Rnj loader.

For weights w ≥ 0 summing to one, each project's signed contrast vector v gives a halfspace w·v ≥ 0. The vertices are feasible intersections of boundary lines and simplex edges. The nearest boundary capable of a strict violation has the smallest cost ½ Σ |w_i − 1/3|. Transfer mass from the largest coefficient to the smallest until equality, using the next donor if needed. Exchange of a lower donor for a higher one cannot reduce the signed change. An independent implementation clips the simplex one halfspace at a time. For three coordinates summing to zero, half the sum of absolute values equals the largest absolute coordinate. This lets the checker certify the entire inscribed ball at the reported distance, along with a strictly adverse direction. Empty feasible sets, unattainable violations and an already violated target are distinct.

[Group coefficients](results/convention_cells.csv) are joint masses before multiplying by the distinguishing fraction. [Guarantees](results/convention_limits.csv) count adverse slots out of 30 common or 60 directional comparisons. Blank intervals denote infeasibility. [Profile regions](results/profile_regions.csv) report the distance as an infimum, blank when no mixture can violate, and zero if already violated or on a vulnerable boundary. The [vertices](results/profile_vertices.csv) are listed in lexical order, not polygon traversal order. No uniform distribution on this simplex is assumed.

~~~sh
python3.11 -ISB paper/xq6eu_tse/test_conventions.py
python3.11 -ISB paper/xq6eu_tse/conventions.py
python3.11 -ISB paper/xq6eu_tse/check_conventions.py
~~~
