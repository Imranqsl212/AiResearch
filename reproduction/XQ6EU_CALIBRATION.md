# Is correct average reliability enough?

## Retrospective plan before varying the observation process

28 December 2026 UTC. The registered result, profile differences, posterior-order comparison and previous sensitivity analyses are known. This is a separate exploratory exercise. In XQ6EU the stated probabilities are exactly right by construction. No reliability error has been observed. Keep the original decisions, presentations, equal profile and project weights, uniform independent requests and equally likely low and high regimes. Do not change any recorded result. Do not ask a model to use a different rate. Only reweight the simulated runner's conditional choice of setting *given* the requested file, project and regime. This differs from changing [the relative frequencies of requests and rates](XQ6EU_MIX.md) or [penalties](XQ6EU_COSTS.md).

1. At a fixed project and regime let the probability of running the requested setting differ by which of the two files was requested. Derive what parts of this error process matter to mean mismatch of each fixed response rule. Check the result by forward enumeration with unequal conditional probabilities, including shared observations, ties, zero-probability displays and the two possible requested files. Compare the best attainable hidden and stated risks of a rule that knows the actual channel. Distinguish loss optimality from the correctness of a displayed posterior.
2. Evaluate three contrasts with positive sign favoring the second policy. Use hidden minus stated, stated minus the equally mixed posterior orders, and smaller displayed probability first minus larger first (use both orders equally for tied probabilities). Recover the reported risks at the original rates. Identify the sign regions when each regime's accuracy is common to all projects and remains on its designated side of one half.
3. Allow project-specific accuracy. Require the mean probability of running the requested setting to stay at 0.1 in the low regime and 0.9 in the high regime, separately for each requested file. Keep each accuracy on its designated side of one half, allowing ties. Limit the absolute difference from nominal to at most a common radius. Bound each contrast sharply at radii of 0, 0.05, 0.10, 0.20 and 0.40 and locate the first radius that could reach zero, if any. Use the whole panel, then additionally enforce calibration within the groups with distinct and shared observations. Repeat with the extra requirement of complementary low and high probabilities within each project and request. No constraints on which projects have the largest discrepancies beyond the stated ones. Treat extremes as stress tests.
4. Require exact arithmetic and attaining examples, including one that keeps the conditional probabilities equal across the two requests within a project. Verify optimization against small exhaustive assignments, a separate certificate on the full panel and a second scoring path from the paper's loss and decision inputs. Report attainable endpoints separately. No fitted correction, probability of a sign change, test of significance or claim about deployment frequencies.

## What survives averaging?

**Post hoc sensitivity after local plan `d4b1b112`.** At the actual settings the three differences are −0.7500, +4.0243 and +5.1875 percentage points (pp). Suppose a tool audits its reliability numbers across projects but the local accuracies differ. Even with correct averages separately for each rate and requested file, **the primary sign can reverse**. The smallest allowed maximum error that reaches zero is 58/395 in probability, or 14.6835 pp. Requiring accurate averages also within the two calibration types raises this to 247/1580, or 15.6329 pp. The sign stays negative over the whole range if the two actual rates must add to one in every project for each request. Both posterior comparisons stay positive in all four specifications.

This is a stress test of interpreting the same decisions elsewhere. The study itself has no such calibration error. Each of the 4,788 recorded inference answers has a fixed physical meaning. We vary how often an observation would arise, without changing what the model is told, what it answers on that display, the frequency of each regime, or the frequencies of the two requests. No new setting has been shown to a model. Extremes seek adverse assignments with hindsight.

### A concrete sign reversal

Take the following hypothetical probabilities of running the requested setting, the same for both requested files. They satisfy **both** calibration-group averages. They need not add to one across regimes within a project.

| Regime | Projects | Probability there | Everywhere else |
|---|---|---:|---:|
| Low | P04 P05 P06 P09 P11 P15 P17 P21 P22 P23 | 0.3 | 0 |
| High | P03 P05 P06 P07 P08 P12 P18 P22 P26 P29 | 0.7 | 1 |

Ten of thirty projects take each exceptional value. Each list includes one of the three shared projects. The means are 0.1 and 0.9, including within the other 27 projects. With these probabilities hidden and stated risks are 6727/19200 and 6709/19200, respectively. The difference is **+0.09375 pp**. Which projects have less diagnostic observations matters. This assignment is chosen to maximize that difference at a radius of 20 pp, with separate calibration groups. A single project receiving a 20-point error need not reverse anything.

### Attainable ranges

Each cell is a marginal minimum and maximum difference in pp. A radius is an absolute limit in pp on either request-specific probability in either regime. All averages below are imposed separately by regime and requested file. “Split” adds averages within projects with distinct outcomes and within projects with a shared outcome. “Complement” requires that the two probabilities sum to one for each project and requested file. “Free” omits only that last constraint. The low probability cannot exceed 1/2 and the high one cannot fall below 1/2. Each column permits different assignments.

| Gain | Constraints | 5 pp | 10 pp | 20 pp | 40 pp |
|---|---|---:|---:|---:|---:|
| Hidden − stated | All, free | [−1.0538, −0.4462] | [−1.3576, −0.1424] | [−1.5677, +0.1458] | [−1.7708, +0.4080] |
| Hidden − stated | Split, free | [−1.0469, −0.4531] | [−1.3438, −0.1562] | [−1.5469, +0.0938] | [−1.7135, +0.3142] |
| Hidden − stated | All, complement | [−0.9097, −0.5903] | [−1.0694, −0.4306] | [−1.1354, −0.2812] | [−1.2500, −0.1302] |
| Hidden − stated | Split, complement | [−0.9062, −0.5938] | [−1.0625, −0.4375] | [−1.1354, −0.3177] | [−1.2292, −0.1927] |
| Stated − posterior | All, free | [+3.6862, +4.3624] | [+3.3481, +4.7005] | [+3.0226, +4.9132] | [+2.7170, +5.0694] |
| Smaller − larger first | All, free | [+4.7179, +5.6571] | [+4.2483, +6.1267] | [+3.8698, +6.4115] | [+3.4115, +6.6840] |

Rounding to four decimal places uses ties to even. The last two rows use the largest feasible set. Restrictions can only narrow these intervals. The offline output includes every combination, the zero-radius checks and exact witnesses.

## Why only a mean matters within a project

For a fixed regime let $p_t$ be the probability of running requested setting $t$ given that setting was requested. The prior gives each request probability 1/2. For a distinct observation let $O$ denote the setting that generated it. The excess joint mass of the matching request over the other request at **either** $O=o$ is

$$
P(T=o,O=o)-P(T=1-o,O=o)=(p_o+p_{1-o}-1)/2=q-1/2,
\qquad q=(p_0+p_1)/2.
$$

Thus for any held-fixed policy the *total* mismatch only depends on $q$. The posterior given an individual observation need not equal $q$. For example, take $p_0=0.8$ and $p_1=1$. With distinct observations the probabilities of the matching setting after seeing settings 0 and 1 are 1 and 5/6. Both differ from the displayed 0.9, yet any fixed response rule has the same mean loss as at $p_0=p_1=0.9$. No division by the probability of an unseen event is needed. The result uses symmetric disagreement for the two directions and a uniform prior. It need not apply to filtering, asymmetric costs or unequal request priors.

Write $x_L=q_L$, $x_H=1-q_H$. Both are 0.1 in the original panel. Let $B_{ar}$ be the mean of +1 for choosing the more likely file under the nominal rate and −1 for choosing the other, for policy $a$ and regime $r$. Average **equally** over the two possible generators of a distinct observation, the four layouts and the three implemented profiles. Average the two posterior orders for the mixed policy. Sort by printed probabilities for the ordered policies. For shared outcomes the same choices apply to both generators, so put $B_{ar}=0$ and average orders in a tie. For a project whose files differ on fraction $d$ of the eight withheld calls,

$$
L_a=d\left[1/2-\frac{1}{2}\sum_{r=L,H}(1/2-x_r)B_{ar}\right].
$$

When the two regimes are complementary the hidden policy always has risk $d/2$. Otherwise the observation itself can be useful even without disclosure. With distinct outcomes, a rule knowing the true error process has best risks $d(1-|x_L-x_H|)/2$ when the regime is hidden and $d(x_L+x_H)/2$ when revealed. Their difference is $d\min(1/2-x_L,1/2-x_H)$. With a shared outcome the two risks are both $d/2$. The nominal best risks on the panel are 34.1667% and 9.3333%. A misspecified probability need not change which setting minimizes expected loss.

### A common error in every project

For this paragraph alone drop the average constraints and let every project have the same actual low and high mean accuracies. Write $l=1/2-q_L$ and $h=q_H-1/2$. Both are nonnegative. The three gains, in loss units, are

$$
(l-55h)/2880,\qquad 607l/11520 + 23h/480,\qquad
283l/5760 + 29h/360.
$$

A common error could therefore favor stating the rate only if $l>55h$. Even if the low regime were perfectly reversed, the high regime would have to be within 1/110 of a coin flip. The other comparisons are positive if either regime is informative on a distinct observation. Uniform weakening of both signals by the same factor scales all three gains by that factor. None of this identifies how replies might change after correcting the display.

## How the bounds were checked

Averaging the two request-specific probabilities preserves the constraints. Setting both equal to that average attains the same loss while obeying all bounds, so the reduction to $x$ is exact. In any group of $m$ projects each $x$ lies in $[a,b]=[\max(0,0.1-e),0.1+e]$ and their sum is $0.1m$. For complementary rates add the two coefficients before optimization. Otherwise optimize the regimes separately. For a maximum allocate the lower bound everywhere and give the remaining mass to the largest coefficients up to the cap. Exchanging mass from a smaller coefficient to a larger one cannot reduce the objective.

The upper envelope for a fixed signed objective is piecewise linear in the radius $e$. Before 0.1 the excess fills $m/2$ slots (possibly fractional). After 0.1 it fills $0.1m/(0.1+e)$ slots. Interpolate only between successive integer changes of that count and the clip at 0.1. Independently, for any price $z$ and scores $s_i$,

$$
\sum_i s_i x_i \le 0.1mz+b\sum_i\max(s_i-z,0)+a\sum_i\min(s_i-z,0).
$$

The tests minimize this bound over observed scores for each group and verify that the reported allocations attain it in both directions. A tight price with positive left slope at the first zero gives a strict bound for every smaller radius. The calculation uses rational arithmetic. It treats the projects as a fixed panel and gives no sampling interval.

### Offline reproduction

Run from the repository root. The first path reads pinned S8 responses and typed executions. The tests also score the 1,368 joined main rows in the authenticated order table by counting wrong calls for every request, runner setting and regime. They check all 30 projects, both calibration types, all extrema, finite policy enumeration and small assignment grids. `--json` prints fractions in loss units, the project order, and a pair of actual low and high probabilities per project for each witness.

~~~sh
python3.11 -ISB reproduction/xq6eu_calibration.py
python3.11 -ISB reproduction/xq6eu_calibration.py --json
python3.11 -ISB reproduction/test_xq6eu_calibration.py -q
~~~
