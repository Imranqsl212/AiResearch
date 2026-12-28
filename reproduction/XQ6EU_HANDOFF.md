# After a referral, which file gets released?

**Retrospective sensitivity plan · 27 December 2026 UTC.** The paper, its [referral calculation](../paper/xq6eu_tse/REVIEW_BUDGET.md) and the archived data were visible before planning. No new data, trials, human review, estimate of reviewer ability, operational policy or change to H1. This note is outside the reviewer ZIP. It tests an inference that the original analysis explicitly avoids. Lower mismatch among automatic acceptances need not mean lower mismatch among **all** releases after review.

## Freeze the question before calculation

1. Start from the same posterior choices and the initial check. Keep the 30 projects, three implemented profiles, both initial row orders and original latent-state weights. Compare referrals based on order disagreement (D) with referrals of lower displayed selection probability first (P). Use both matched volume from the article and the old quarter-of-passes budget within each project and profile. The first volume uses both decisions in the archived log. Neither is a new trial. Match fractions in expectation with uniform tie lotteries. Do not use hidden outputs to allocate.
2. Release every initial pass. A reviewed request ends with one of the two original files. Require it to pass the same check or retain the original passing file. Do not revive an original rejection. When that check separates the two files there is only one admissible release. Keep those reviews in workload but exclude them from the denominator for the error cap below. When both pass, call the referral unresolved. Score mismatch on one uniform withheld call and, separately, at least one discrepancy among eight. Report joint risk per original start and conditional risk per initial pass. Neither changes the registered meaning of false pass.
3. Do not assume that a human exists or behaves in a particular way. Let at most a fraction e of the unresolved referred mass end with the other file than requested, **under each policy**, pooled after fixed weighting. This cap on final errors includes retained errors as well as introduced ones. Consider e = 0, 1/10, 1/4, 1/2 and 1, and compute exact breakpoints. This is an upper limit on the weighted marginal rate, with no lower limit and no promise in any one project. Randomized completions and arbitrary associations with hidden outcomes are allowed for bounds.
4. Compute tight ranges for each final loss, improvement over releasing all initial passes unchanged, and D minus P. Compare (i) unrestricted policy-specific final errors and (ii) equal conditional error probability for the same latent request, profile, evidence, layout and initial answer under either rule. In (ii) a reviewer is assumed blind to route, with routing coins independent of the review given the world. Do not infer independence of expert error from model error. D and P may serve different subsets. Find the first cap permitting zero for each positive advantage and distinguish equality from reversal. Keep unresolved cases even when e is one.
5. Prove the bounds by saturating a fractional error budget and construct attaining completions. Check by a second computation (a support-function or dual certificate), a finite synthetic enumeration and exact joins to the published screen totals. Show at least one counterexample to unjustified extrapolation if possible. Do not choose an accuracy level for which to recommend a route. Use no additional inferential test.

## What the archived choices identify

Plan `f65b938c`. On the matched budget, **keeping the original file after every referral gives 23.2253% mismatch under either route** among initial passes. This is compatible with the article's 22.7599% and 17.9551% among automatic acceptances. Those denominators omit all referrals. Universal release of initial passes puts those decisions back. No reviewer decisions were collected.

The distinction between selection and final accuracy is well established. [Mozannar et al.](https://proceedings.mlr.press/v206/mozannar23a.html) train a predictor and deferral rule together. [Narasimhan et al.](https://proceedings.neurips.cc/paper_files/paper/2022/hash/bc8f76d9caadd48f77025b1c889d2e2d-Abstract-Conference.html) study post hoc deferral, and [Charusaie and Samadi](https://proceedings.neurips.cc/paper_files/paper/2024/hash/2a5a41a536d3ada8fbf61a9d6fbf18d2-Abstract-Conference.html) consider constraints on the team. Here both routes are fixed. The unobserved element is the released file on a referred case. The intervals below are sets of compatible expected losses, with no sampling or confidence interpretation.

### Denominators and bounds

The initial pass mass is 773/900 per start. For matched routing, 27/160 of starts are referred. Of that mass 13/360 is already resolved by the check. The remaining 191/1440 is unresolved. At a fixed quarter of passes, the corresponding total and unresolved fractions of starts are 773/3600 and 7/40. All 21 projects in which both files pass have distinct calibration outputs. The other nine cannot release a wrong file under the recheck assumption. Here a wrong file means the alternative to the latent request. Disagreement is scored on the archived, typed observations.

For the matched budget the share of **all starts** with a single-call miss after perfect review equals the article's joint mass of automatic acceptance and a miss, 3619/23040 under D and 571/4608 under P. The contrast per start is 191/5760. Divide each by 773/900 to compare after all initial passes are released. The difference is 3.86077 pp. It differs from 4.80479 pp among solely automatic acceptances.

| Matched budget, one call | D risk (%) | P risk (%) | D − P if errors can depend on route (pp) | D − P under a common conditional response (pp) |
|---|---:|---:|---:|---:|
| e = 0 | 18.2881 | 14.4274 | 3.8608 | 3.8608 |
| e = 0.25 | 18.2881 to 21.2848 | 14.4274 to 17.4240 | 0.8641 to 6.8574 | 0.9976 to 6.5990 |
| e = 0.50 | 18.2881 to 23.7710 | 14.4274 to 19.9103 | −1.6221 to 9.3437 | −1.4154 to 8.9170 |

The denominator throughout this table is initial passes, including all reviewed releases. A positive difference favors P. The same error cap applies separately to each route's unresolved referrals, which need not be the same cases. At e = 0.5 a reversal is possible even with a common review rule. In that construction the probability of a wrong review is concentrated on particular cases. A fair coin on every case would give different results.

### How much error can matter?

The table gives the first cap permitting **equality**, as a percentage of the unresolved reviews. Smaller caps preserve the direction for every completion in that comparison. Each row also permits reversal at some larger cap. The last two columns compare each route to releasing all passes unchanged. Their relatively high thresholds can occur when the original choices on the referred cases are often wrong.

| Capacity | Loss | D = P, policy-specific | D = P, common | D = no review | P = no review |
|---|---|---:|---:|---:|---:|
| Matched | One call | 33.1937 | 35.3354 | 44.3455 | 84.3455 |
| Matched | Any of eight | 39.1623 | 39.1623 | 50.0000 | 89.1623 |
| Quarter of passes | One call | 34.1633 | 43.4854 | 41.2652 | 84.0000 |
| Quarter of passes | Any of eight | 41.6930 | 45.9307 | 48.3070 | 90.0000 |

The first two entries are exactly 317/955 and 503567681/1425108300 in fractions. They describe worst-case arrangements at a marginal cap, with no empirical justification for any value of e. The different thresholds for one call and any discrepancy reflect that an error can affect one or many of the eight inputs.

### Why the endpoints are sharp

Index unresolved initial passes by i with original mass mᵢ. Let dᵢ be the fraction of eight calls that distinguish the files for the one-call objective, or the indicator of a nonzero fraction for any discrepancy. Let rᵢ and sᵢ be the respective D and P referral probabilities. Both sums of referral mass equal U. The automatic joint difference is C. If zᵢ and wᵢ are probabilities of releasing the wrong file after referral, the joint difference after release is

    C + Σ mᵢ dᵢ (rᵢ zᵢ − sᵢ wᵢ).

Require 0 ≤ zᵢ,wᵢ ≤ 1 and each of Σ mᵢ rᵢ zᵢ and Σ mᵢ sᵢ wᵢ at most eU. Under policy-specific errors the lower endpoint sets z to zero and assigns w to the largest d first. A common conditional response requires zᵢ = wᵢ. For the lower endpoint errors can be restricted to sᵢ > rᵢ. There each unit charged to the P cap consumes at most one unit of the D cap. Thus the D constraint holds automatically. Order the eligible cells by the saving per unit of P error mass

    ρᵢ = dᵢ (sᵢ − rᵢ) / sᵢ,     capacity hᵢ = mᵢ sᵢ.

Fill in descending order up to eU, splitting the final tier uniformly as needed. Swap D and P for the upper endpoint. Filling is attainable because randomized choices are allowed and both files pass on these cells. For each nonnegative λ the total saving is bounded above by

    λ eU + Σ hᵢ max(ρᵢ − λ, 0).

Minimizing at zero and the observed slopes gives a certificate equal to the constructed saving. The first possible tie uses the smallest budget for which the saving reaches C. These are marginal bounds for each outcome. The optimizing completion can differ between objectives. The code allows the adverse arrangement to depend on hidden truth and loss. Such information is never used for routing.

### Extra diagnostic after seeing the bounds

Impose a more restrictive mechanism on unresolved reviews. In a project and profile, let a reviewer switch the initial answer with probability a for choices displaying 0.1 and b for those displaying 0.9. Neither the actual request nor any other case feature affects the switch probability once this score is fixed. There is no additional information. Let Δ be the excess mass of low-score choices sent by P compared with D in that stratum. P prioritizes those choices, so Δ ≥ 0. The excess for high-score choices is −Δ. Switching a low-score choice reduces error by 0.8 in expectation, while switching a high-score choice increases it by 0.8. The contribution to the per-start D minus P difference is therefore 0.8 d Δ (a + b). This sign restriction need not hold under arbitrary case-dependent reviews.

| Hypothetical review of a referred pass | D, one call (%) | P, one call (%) |
|---|---:|---:|
| Keep initial choice | 23.2253 | 23.2253 |
| Choose more probable file | 19.2755 | 15.4148 |
| Choose with a fair coin | 23.2253 | 19.3645 |
| Switch files | 23.2253 | 15.5037 |

These values condition on all initial passes at matched volume. In a switching pair exactly one order picks the more probable file. Resolving both orders equally therefore makes always switching or tossing a coin neutral on average for D. These examples have their own implied error rates. They are separate from the cap table. If substitution is always permitted and the probabilities are trusted, the simple modal rule in the paper is the relevant baseline. No inference about paid review, time saved, real defect rates, or whether human reviewers improve outcomes is possible.

### Verification

[The calculation](xq6eu_handoff.py) reads the S8 archive and enumerates 320 paths in each of 90 project and profile strata. It checks all 120 matched project rows including panel summaries, and the two panel budgets. [Separate tests](test_xq6eu_handoff.py) reconstruct all 180 routing distributions from the archived display pairs and typed outcome counts, retaining joint routing weights. On 240 synthetic problems the check examines the vertices of the two-constraint response set without using the ordering proof. Additional tests check every linear breakpoint and all four simple rules. The calculations use rational arithmetic until display.

~~~sh
python3.11 -ISB reproduction/xq6eu_handoff.py
python3.11 -ISB reproduction/xq6eu_handoff.py --json
python3.11 -ISB reproduction/test_xq6eu_handoff.py -q
~~~
