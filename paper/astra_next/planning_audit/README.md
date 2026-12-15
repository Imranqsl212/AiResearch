# What the future power calculation can establish

Independent design audit, 15 December 2026. I used the [prospective assumptions](../planning/README.md), the simulation code and its [synthetic table](../planning/synthetic.md). I used no pilot responses, grades, simulated pilot fits or observed expenditures. The [exact tables](tables.md) are a separate derivation. All statements about power here concern specified hypothetical laws.

## The practical claim changes the answer

**480 owners can support an 80% screen for detecting a positive gain under the listed synthetic assumptions. The same size does not give an 80% chance of satisfying the five-point estimate criterion when the true gain is exactly five.** In the high-spread model at that size, the exact joint rejection probability with the two products and t checks is .90885. Adding the requirement that the observed preservation improvement reach five points gives .47310. Corresponding probabilities are .99998 and .51819 in the central case, .99956 and .53818 under rare losses. The extra estimate condition is a new calculation here.

Three questions need separate labels.

1. **Is preservation higher?** The planning null is a mean preservation contrast at or below zero or a mean repair contrast at or below −5 points. Both tests must reject. The high-spread t probability for a true +5 and unchanged repair rises from .85942 at 288 owners to .98453 at 480. With the product checks, the corresponding probabilities are .48696 and .90885. The latter procedure also requires positive sample variance on both endpoints.
2. **Does the observed improvement reach five points?** Require the preceding decision and a preservation estimate of at least five. The repair estimate condition is already implied by its lower bound. For the symmetric two-point laws at a true +5, the point condition alone has probability 1/2 + C(J,J/2)/2^(J+1) at even J. At odd J it is 1/2. Thus no such law attains .80 on this joint criterion at any listed size. The probability tends to 1/2. On the listed grid choose a true effect above five to examine power for this decision. The +8 illustration under high spread gives .94982 at 480.
3. **Is the population improvement greater than five points?** Set the preservation null to five in both the t calculation and the bounded product. The probability of crossing under a true +5 is then bounded by .025 under the stated independence assumptions. Under a true +8 it is .43690 at 480 and .80789 at 960 in the high-spread model. This last number is for one exact law. No all-scenario crossing is claimed for this stronger question.

The original power code distinguishes a t rejection with an estimate of at least five and one with a t lower bound above five. Its product column uses the original zero preservation null. The latter two columns in this audit add the product condition to each distinct practical decision, moving the null itself in the third calculation. Fix the inferential target and rule before the future study.

A Wilson lower endpoint at least .80 for 20,000 replications requires at least 16,111 successes. This follows by inverting the binomial score test at .8 with the stated normal critical value. This criterion screens simulated probabilities at the evaluated sizes only. Prefix reuse makes neighboring estimates dependent. The pointwise intervals do not cover an entire power curve simultaneously. None accounts for misspecifying the distribution.

## Error checks and counterexamples

**Rare tails.** At 288 independent owners with the original margin, the preservation boundary accepts the alternative for 1–20 preservation losses and 1–45 repair losses under the t procedure. The repair boundary interchanges the two ranges. The exact rejection probability on either boundary is .0461758643. The product rule narrows the ranges to 1–12 and 1–38, giving .0001868802. These results reproduce the two reported checks using an independent critical-region calculation. At 480 owners the corresponding probabilities are .0361104335 and .0014052800. The latter rises between these sizes. A tight conservative bound need not give a monotone realized error rate.

With the tighter 2.5-point repair margin the two single-boundary errors need not coincide. In the preservation-boundary example repair is unchanged, leaving 2.5 points of clearance. In the repair-boundary example preservation gains five. At 288 the respective t probabilities are .0322630704 and .0461758643. The two-product versions are .0000318986 and .0001868802.

**Why the guard works.** Write X for either contrast and c for its own null threshold, in units of one rather than points. For each independent group use 1 + (X−c)/2. This is positive for the specified thresholds and bounded contrasts. The product's expectation is the product of its factor expectations. The geometric mean of these expectations cannot exceed their arithmetic mean. If the average group expectation of X is at most c, the latter mean is at most one. Markov's inequality at 40 bounds the crossing probability by 1/40. Under the union null at least one of the two bounds applies, and requiring all four checks cannot increase that error. No independence between repair and preservation is needed. The calculation concerns independent groups at the chosen horizon. It does not license arbitrary looks, treatment selection, unannounced changes of weight or simultaneous coverage for the t intervals.

**Copies can invalidate the bound.** Suppose 48 independent owners each give ten identical vectors. Each owner independently has a fair sign and both changes are ten points times that sign. The true preservation gain is zero. If the 480 copies are counted separately, the guarded joint rule rejects for one through 19 negative owners, with probability .09670633. Using the 48 owner means rejects with probability zero because even 1.05^48 is below 40. With 120 groups and four copies, counting the copies gives .02738990. Raw and masked mass feasibility is checked for both signs. Shared model drift can link even formally different owners. The same argument rules out treating repeated layouts as independent clusters.

**Nearly constant outcomes can destroy power.** Draw independently from (+5,0) points with probability .999 and (0,−5), (+10,+5) each with probability .0005. This has positive component variances and exactly the planning means. With probability at least .999^J every observed pair is identical. Both t checks withhold a decision on constant samples. Thus even at 960 owners power is at most .61730. These arithmetic bounds describe an adversarial law outside the seven main scenarios. A smaller spread need not be a uniformly easier case for this combined rule.

**A favorable contrast can hide unusable repair.** In 240 of 480 projects let the raw kept and repaired masses be (84,1) and in 240 use (86,0), each with denominators 100. Masked masses are (15,0) with denominators 20 throughout. The raw preservation gain averages ten points, repair gains half a point, and all tests pass even with the preservation null raised to five. Absolute raw repair is just 240/48,000 of the conditional mass. Preselect the minimum acceptable absolute repair level if the intended conclusion requires one. A noninferiority comparison alone gives no such floor.

## How the independent calculations work

The verifier uses the standard library and does not import a study scorer or simulator. It checks three laws with two possible values per endpoint. The separate and nested history scenarios receive a moment check. The full synthetic simulation remains necessary to check the other cells and joint first-crossing screen.

### Counting the rejection region

Let n be the even number of independent groups. The component gap above its null has high value h and low value h−s, both measured in units of 1/200. Let k count low values. Zero or n losses give a constant sample. Otherwise

    T = (n h − k s) sqrt(n−1) / [s sqrt(k(n−k))].
    Product passes if (400+h)^(n−k) (400+h−s)^k > 40 × 400^n.

For 0 ≤ h ≤ s both checks have an initial passing range among counts 1 through n−1. The t derivative has sign given by k(2h−s)−nh, strictly negative on the interior. The point criterion imposes a further integer bound. The program checks both sides of each t cut with rational intervals. A floating approximation merely proposes a cut.

For T positive put r = T²/(n−1+T²). Substitution in the Student density expresses the central mass between −T and T as

    2 sqrt(r) × integral from 0 to 1 of (1−r x²)^((n−3)/2) dx
    divided by π × C(n−2,(n−2)/2) / 2^(n−2).

The cut is a central mass above .95. Cap T at three to prove passage for larger values. Expand the integral in powers of r through term 32. Each subsequent absolute term ratio is bounded by r max(1,(n−3)/66), below one for the capped statistic in this grid. Use the geometric tail bound and rational enclosures of π from the alternating series for 16 arctan(1/5) − 4 arctan(1/239). Compare squares against the two positive bounds. An inconclusive enclosure stops the calculation.

### Counting two endpoints jointly

For one owner, z records a preservation loss atom and w a repair loss atom. The probability generating polynomial is

    [s₀(a+z)(a+w) + r₀(1−z)(1−w)] / [s₀(a+1)²].

Take (a,r₀,s₀) equal to (1,−1,2) for the central signs, (1,−3,4) for the high-spread signs and (9,−1,1) for rare losses. The last simplifies to (.8 + .1z + .1w). Raise to power n and sum the coefficients over the two acceptance ranges. Binomial expansion across the two terms separates each bivariate coefficient sum into products of univariate sums.

For a maximum count u, the univariate factor at index j is the sum over degrees 1 through u of (a+z)^(n−j)(1−z)^j. At j ≥ 1 these coefficients sum to the coefficient of degree u in (a+z)^(n−j)(1−z)^(j−1), less the constant term a^(n−j). With m = n−1 and B_l the coefficient of degree u in (a+z)^(m−l)(1−z)^l, differentiation gives

    (m−l)a B_(l+1) = [m−l + al − (1+a)u] B_l − l B_(l−1).

This permits integer arithmetic throughout, including the strict product comparison. A direct multinomial enumeration also checks each rare-loss boundary. The printed rates use the exact numerator over the corresponding polynomial denominator. The raw output option reduces the ratios to lowest terms. Rounded simulated rates are checked against exact values within five binomial Monte Carlo standard errors and half a rounding unit. This serves as a numerical diagnostic on 24 cells without an inferential interpretation.

### Clusters, histories and admissible scores

The proposed copy mixture gives covariance ρΣ between grids and (1+ρ)Σ/2 for their mean. For the history flips, let the signal be a common fair sign multiplied by the sum of fair Bernoulli flips with weights q, and zero on the nonsusceptible half. For vectors of percentage-point weights q and r the cross moment equals

    [(sum q)(sum r) + sum of paired products q_i r_i] / 8.

The separate version uses independent flip bits within and across the two contexts, conditional on shared susceptibility and sign. Its weights are (1,4,5,6,9) twice for preservation and each weight minus ten for repair. The nested version uses (25,25) and (−25,−25). The respective component variances are 352.25 and 468.75 squared points, with covariances −335.25 and −468.75. Combining the two producer contexts into a single flip would change the calculation.

For the owner-based nuisance model, write M_g for owner means and W_g for the within-owner covariance of a uniform draw. Drawing one project independently from each of G owners and then taking the sample covariance has expectation equal to the sample covariance of M_g plus the average W_g. Subtracting the empirical grand mean removes one G-th of the sum of independent within-owner covariance terms before division by G−1. Thus the stated square-root correction applies to between-owner residuals alone. This identity does not establish representativeness or independence of the actual owners.

The [reader of aggregate pilot counts](../planning/pilot.py) originally applied coarse upper bounds on raw masses. The revised reader now enforces the exact set with a separate packed-bit calculation. A raw pair (100,1) meets the separate mass bounds and their sum limit of 140, yet is impossible because the first component requires every delivery to keep. The upstream grade replay remains essential. The optional helper validate_mass(raw, masked) checks integer attainability within a single project. It enumerates all 6,989 attainable raw mass pairs by letting each of 20 calls retain, repair or fail, then checks the four masked calls. All examples above pass this stronger test. Continuous shifts in a planning model are approximations and can lie off this lattice.

## Offline replay

~~~sh
python3 -B -S paper/astra_next/planning_audit/verify.py --check
python3 -B -S -m unittest -q paper.astra_next.planning_audit.test_finite
~~~

Use --fractions instead of --check for exact reduced probabilities or omit both flags for Markdown on stdout. None of these commands reads actual model records.
