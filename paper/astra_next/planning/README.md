# How many independent projects would a confirmation need?

**Local prospective design, 15 December 2026.** The simulation assumptions, calibration rules and reporting grid were set without reading transfer responses or outcomes. The [synthetic reference](synthetic.md) concerns hypothetical future studies. The [ten-project transfer protocol](../transfer/README.md) remains exploratory. This document neither registers a study publicly nor authorizes calls, spending or changes to the pilot.

The [power bounds](../power_limits/README.md) give the complementary worst-case calculation. A favorable scenario cannot establish 80% power uniformly. Even 480 independent groups give less than 4.86% power at one admissible alternative under uniform error control. The proposed test can fail for every sample size on a constant law.

## What drives the budget

Under the central assumptions, joint t power for a five-point gain with unchanged repair rises from .023 at 24 independent projects to .818 at 96. At the same 2,304 calls as the 96-project design, repeating layouts on 48 projects yields .643 or .373 as dependence rises. Sampling two lineages per owner yields .494. Prioritize additional independent owners when the choice is available.

The t procedure first clears the power screen across all single-grid synthetic scenarios at 288 owners. **Its error rate is a concern.** At that size, rare losses produce .0456 joint false positives on the preservation boundary and .0451 on the repair boundary, against .025 nominal. Exact enumeration gives .04618 on either boundary under this distribution.

The supplemental bounded-product requirement first clears the same power screen at 480 owners. The **primary schedule alone** would mean 11,520 edit calls, up to 13,271,040 generated tokens and about 26–93 serial hours at the illustrative ordinary rates. With the tighter repair margin, the high-spread and nested-flip scenarios still miss the combined rule's power screen at 960 owners. No roster of 480 independent projects has been verified. These numbers show the cost of the assumptions and leave the actual study size open.

The [registration draft](../registration/README.md) adds eight binding confirmations per owner, scored separately. At the illustrative 480 owners that adds 3,840 calls and 4,423,680 tokens to the cap. The full schedule would require **15,360 calls with a cap of 17,694,720 generated tokens**. The power tables and time projections below include only the 24 primary calls per owner. Confirmations add no independent sampling units.

**The 80% screen concerns detecting a positive gain.** The [independent design audit](../planning_audit/README.md) distinguishes this from requiring the point estimate or a lower confidence limit to exceed five points. With a true five-point gain, the high-spread model at 480 owners gives .90885 for detecting a positive gain while satisfying the repair condition and .47310 when also requiring a preservation estimate of at least five. At a true boundary of five points the chance of demonstrating a population gain strictly greater than five should be at most the test size under a valid procedure. Report absolute repair as well. A future registration must specify the target and choose a distinct planning alternative above any threshold to be demonstrated.

Before collecting the 10-project pilot, a synthetic counterexample prompted a stronger integrity check on the summary reader. A retained mass of 100 tenths leaves no room for even one repaired tenth. Each project's raw pair must now belong to the exact set of 6,989 feasible integer pairs. Two implementations enumerate this support independently. The model prompts, scoring, weighting and simulations remain unchanged.

## Numerical reproducibility

We preserve the fifteen Student critical values used for the original simulated reports. The original cosine integral on CPython 3.14.7 used a difference of log gamma values. At 120 owners, CPython 3.12.2 on the same machine produced 1.9800998764570863 in place of 1.980099876456832. This shifted both nested-flip mean half-widths from 3.901436576 to 3.901436577 points at nine decimals. All simulated counts and printed table entries agreed. The full JSON digests correctly flagged the discrepancy.

The reader now checks each original input against the same integral with a central binomial coefficient in place of log gamma subtraction. The largest absolute quantile difference observed across the fifteen sizes was below 0.000000000002. An independent decimal series integrates the Student density after changing variables and tests the implied probability. The simulation still requires an exact match to the archived report, including the JSON digest. The seeds, sizes, effect shifts and original reports are unchanged.

## Reproduce the calculations offline

Run from the repository root with Python 3.11 or newer. Only the standard library is needed. The tests pass synthetic labels to the existing scoring arithmetic. The planner imports no grader, opens no journals and makes no service requests.

~~~sh
python3 -B -S -m unittest paper.astra_next.planning.test_power
python3 -B -S -m paper.astra_next.planning.power --check
~~~

The second command reproduces the reference table and verifies its full JSON digest. Omit `--check` for a table on stdout. Use `--json PATH` and `--markdown PATH` to retain new files. Each full simulation uses a single process.

**Only after both transfer waves close** and the [frozen scorer](../transfer/score.py) verifies the final summary, run the following command once with fresh output names.

~~~sh
python3 -B -S -m paper.astra_next.planning.power \
  --pilot paper/astra_next/transfer/results.json \
  --json .research-state/followup/planning/sealed.json \
  --markdown .research-state/followup/planning/sealed.md
~~~

The pilot reader checks both profiles, 20 blocks, 720 assignments per profile and interface, the ten expected IDs, primary probability masses and agreement between project, pooled and owner summaries. The report includes the SHA-256 of the input bytes. These consistency checks cannot authenticate a fabricated file. Verify the source separately. A stopped prefix is ineligible. With no complete pilot, retain the synthetic analysis and its limitations.

## Unit of inference and budget

Use one frozen Qwen3 4B Instruct 2507 configuration, key `t`, free editing, all assignments, guarded delivery and joint grading. For each new lineage take one eligible task and hold its layout fixed across both starts and both producers. Within each context use five raw histories at match fractions .1, .4, .5, .6 and .9, plus **one** masked response. This costs 20 + 4 = 24 calls. The earlier [project-level draft](../../astra/design/PREREGISTRATION.md) proposed four tasks, repeated hidden targets and a full neutral arm. Its sample sizes do not transfer to this grid.

Let K and B indicate implementation of the installed and opposite behaviors under the guarded rule. A rejected delivery leaves the start in place. A valid failure may implement neither. With w the probability mass on the installed requirement, report preservation ΣwK / Σw and repair Σ(1−w)B / Σ(1−w). Each denominator is 10 for raw and 2 for masked. The masked call integrates over the five rates. Subtract masked from raw to obtain **one paired vector** D = (P, R) per grid. Hidden checks, calls, weighted masses, starts and rates contribute no independent degrees of freedom.

Prefer a previously unused owner and lineage for each sampled project. Screen forks, shared implementations, mirrors, maintainer overlap and earlier development or pilot exposure before randomization. Merge linked projects into one sampling unit. Define the eligible frame, draw independently across owner groups and precommit task selection, review and exclusion rules, histories, order, budgets and stop rules. The target is an equally weighted mean across independent groups. Average repeated layouts within lineage first, then lineages within group. A purposive frame, shared model drift or cross-owner dependence limits generalization. The simulations assume exchangeable new groups and no shared temporal shock.

The budget counts a single primary model with a cap of 1,152 generated tokens per call. At two to four seconds of overhead and 100–300 generated tokens at 12–16 tokens per second, use 8.25 and 29 seconds per call. At full decoding use 100 seconds as an illustration. Actual times can exceed these scenarios. The 24, 72 and 168 hour windows are planning examples. The closed-pilot option also projects the **pooled** pace and tokens of 720 edit calls across all views. Prompt caching, output mix and the machine may change. Full replication of both profiles and all diagnostics would require 432 calls and up to 175,104 generated tokens per grid. The JSON retains both budgets. Case curation, human review, suite execution, infrastructure delays and retries need separate provision.

## Joint criterion and precision

The planning point is P = +.05 and R = 0. Test the union null P ≤ 0 **or** R ≤ −.05. In the earlier draft's intersection–union test, subtract t(.975, J−1) times the sample SD divided by √J from each mean over J independent groups. Require both lower bounds to exceed their respective thresholds. A zero sample variance precludes rejection on that component. Each component uses one-sided .025. If a component null holds, joint rejection is a subset of its rejection. Dependence between endpoints still matters for joint power.

Report both two-sided 95% t intervals. The simulation gives mean and 90th percentile half-widths among nonconstant studies and counts constant samples separately. It also counts joint rejection paired with a preservation estimate ≥.05 and, separately, a lower bound >.05. A positive improvement can fall short of five points. Report absolute repair and positive controls even when the margin clears. A policy that never repairs can preserve everything.

The t approximation can be liberal for rare losses. We therefore also evaluate a conservative **additional requirement** for every simulated case. For each component and its null threshold c, require

    product over j of [1 + 0.5 (D_j − c)] > 40.

Keep both t requirements. Each factor stays positive for bounded contrasts in [−1,1]. Under independent groups the expected product equals the product of expected factors. The arithmetic–geometric mean inequality bounds it by one whenever the average expected contrast is ≤ c. Markov's inequality then bounds the probability of clearing 40 by .025. This proof allows different group distributions and arbitrary within-group pairing. It requires the fixed horizon and independence across groups assumed here. It does not give simultaneous coverage to the t intervals. Fix the decision rule before confirmation. Selecting a more favorable test after seeing outcomes defeats this design.

As an independent check, the [tests](test_power.py) enumerate the rare-loss model at J = 288 using a multinomial with probabilities .10, .10 and .80. On the preservation boundary, the original joint rule passes for 1–20 preservation losses and 1–45 repair losses. Adding the product requirement tightens these ranges to 1–12 and 1–38. Summing the corresponding probabilities reduces joint false positives from .04618 to .000187. The counts exclude zero because a constant component cannot reject. This exact calculation concerns only the stated rare-loss model.

The strict sensitivity uses a 2.5-point repair margin. Other scenarios vary P over +2, +5 and +8 points and R over −2, 0 and +3 points. The separate +3 / −2 case subtracts two points from each planning effect. This illustrates the possible loss in a contrast when up to one percentage point of endpoint mass in **each** arm is unresolved and assigned adversely. It models a location shift only. Actual missingness could concentrate by project or arm. Keep scheduled denominators and compute adverse bounds in any real evaluation. Test preservation and repair boundaries separately and together for both margins. At a single boundary also report the crossing rate for the null component alone, since a strong other effect can leave that rate almost unchanged in the joint decision.

## Prespecified sources of variation

Every simulated study draws paired, centered group contrasts and adds the same specified effect vector. This location model isolates changes in power from changes in the spread. It describes aggregate scores. A shifted score need not fall on the lattice of a single observed grid. For all scenarios check the convex support of attainable differences. A raw row contributes either its weighted preservation value, its weighted repair value or zero. The masked score lies in the triangle with vertices (0,0), (1,0), (0,1). The five rate knots give the upper supporting lines for raw scores. The program withholds a model if any requested shift violates support. It never clips an impossible contrast.

* **Paired spread.** Each endpoint has an equiprobable positive or negative shock. For signs i,j in {−1,+1}, the pair has probability (1 + ρij)/4. Use SDs of 10 or 15 points with ρ = −.50, 15 with ρ = +.50 and 25 with ρ = −.75. The rare-loss scenario draws (−45,+5), (+5,−45) or (+5,+5) points with probabilities .10, .10 and .80. Both marginal SDs are 15 points. These are design assumptions.
* **Dependence across raw histories.** Half the projects are susceptible to changes. In those projects the two producer-equals-start contexts share a fair masked preference for keeping or switching. Each raw rate flips the preference with probability one half. The separate model draws ten flip bits independently. The nested extreme draws one bit per context and applies it to all five rates. The remaining two contexts contribute zero contrast. The exact weighted distribution enumerates all bits and both project preferences. A flip from switching to keeping at n matches contributes (n, n−10)/100, with opposite signs for the reverse. Both models hold the masked response fixed within context and have the same marginal flip probability.
* **Repeated layouts and owner overlap.** In the central model compare two freshly assigned complete layouts of one project with contrast correlation .25 or .80, or two lineages under one owner with correlation .50. The second vector copies the first with probability ρ and otherwise draws independently. This gives the group average variance (1 + ρ)/2 times the one-grid variance. Each pair costs 48 calls and contributes one group. A single pilot layout and a single shared owner cannot identify these correlations.

## What a closed pilot can change

The [upstream inventory](../upstream/README.md) contains nine owners. Click and Jinja share Pallets. Take the ten guarded project vectors from `by_profile.t.interfaces.edit.by_project`. Their whole-grid pairing retains the observed consequences of history dependence, invalid delivery and implementation failures. The alternative model, pilot signs, p-values and point-target attainment have no role in choosing effects, configurations or margins.

For the centered pilot scenario give each owner probability 1/9 and then sample one of its projects uniformly. Let m_g be the mean for owner g and m the mean of owner means. Use the residual vector

    sqrt(9/8) (m_g − m) + (D_gj − m_g).

This corrects finite-donor variance between owner means. The within-owner term already has its population weight. The resulting covariance equals the average sample covariance obtained by separately choosing Click or Jinja for Pallets. Recompute this spread leaving out each owner and also report the ordinary ten-project SD as a descriptive comparison. For the pilot stress scenario take each endpoint's largest SD across those calculations and the full corrected estimate, multiply by 1.25, floor at .25 and use ρ = −.75. These floors and multipliers are sensitivity choices. They carry no confidence guarantee.

Ten purposively chosen projects cannot determine tail risk, transportability, between-history variation or population power. The two release changes and eight alternate defaults remain pooled. Flag sparse support, near-perfect dependence, zero repair or insufficient headroom. Disable empirical resampling if either endpoint is constant. Fixed scenarios and the stress floor remain available. A missing pilot model leaves the combined screen unresolved.

## Interpreting the output

The fixed grid spans 24 to 960 independent groups. The seed is 20261215 with case-independent streams derived from the scenario names. For each scenario use 20,000 independent studies, reusing study prefixes across sizes and identical shocks across location shifts. Within a scenario comparisons across sizes and shifts are paired. Each rate has a count, Monte Carlo standard error and pointwise 95% Wilson interval in JSON. The largest possible standard error is .00354. At .025 it is about .00110. These intervals measure simulation noise conditional on the stated model. They omit pilot uncertainty and offer no simultaneous guarantee across the grid.

The table screens the first **evaluated** size whose lower Wilson limit reaches .80, both separately and across every single-grid scenario at the same size. Inspect the error probes alongside power. A passing t screen alone cannot justify confirmation under skew. A future protocol would still need a credible sampling frame, an affordable fixed size, the preselected error rule and absolute repair evidence. Keep the work exploratory if those conditions cannot be met.
