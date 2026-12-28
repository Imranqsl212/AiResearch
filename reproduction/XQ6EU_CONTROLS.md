# Can a fixed letter mix-up explain the choices?

## Retrospective analysis plan

27 December 2026 UTC. The main contrast, direct-control margins, factorial analysis, sensitivity to layout and voting results were known before this diagnostic. The questions below concern the existing executions only. This is a post hoc falsification exercise, outside the paper and its reviewer ZIP. No change to H1, the control rule or profile weights.

1. Test a deliberately permissive behavioral explanation. Suppose a decision first identifies the **more probable** requested file and a fixed response rule maps that file to an emitted letter. Permit a separate arbitrary binary map for each project, model profile, label assignment, menu order, arm and, in the posterior arm, **absolute** order of the two option rows. Permit constant outputs, reversals and correct mappings. Do not require any of them to fit the controls. This explanation predicts the same file when both the observed calibration outcome and rate are reversed, leaving the more probable file unchanged.
2. Compare the two replies within every such pair on informative projects. Count pairs choosing the more probable file twice, choosing its opposite twice, or disagreeing. Compute the minimum number of recorded choices and withheld call applications that must differ from **any** fixed rule at this resolution. Enumerate all four mappings separately to check the minimum. Report the switch count with both files passing the separate check. Control-inconsistent and control-consistent displays retain their full weight.
3. Group by whether both copy tasks **and** both named-setting tasks all succeeded in the same project, profile and assignment/menu cell. These controls do not display a probability table. Recompose the signed advantage relative to the balanced hidden condition from the two groups. Do not reweight the retained profiles, rename the strata as models, infer causation or estimate an internal ability. Shared-output projects have no unique modal request and contribute zero to each advantage under equal weighting. Keep them in all risk denominators.
4. Examine two narrower descriptions separately. Start with the modal file, then use the response actually recorded for its requested letter, or the response recorded for its named setting. Report predicted mismatch and actual disagreements with each description. These control lookups are hypothetical deterministic predictions, with no implication that repeated replies would be identical.
5. Report the main, code-omitted and six-project repeat results separately. Also compare the original runs restricted to those same six projects. Check the direct margins, expected loss, block counts and exact contrast identities by two routes. The deterministic rule is allowed to fit after the fact, so a contradiction is informative, while a fit alone is weak evidence. Nothing rules out prompt-specific mistakes, noise, latent preferences or changing runtime state.

## Decision after the calculations

The plan above records the initial intention to keep this check separate. After examining it, we included one paragraph, a discussion qualification and a short appendix section in the next draft. This is an editorial selection after observing the result. [Results, exact counting argument and reproduction commands](../paper/xq6eu_tse/RESPONSE_MAPS.md) and [all groups](../paper/xq6eu_tse/results/response_maps.csv) now travel with the reviewer packet. The two primary risk values, profile weights and adjudication of H1 are unchanged.

The main stated arm has 270 split pairs out of 648. Its full signed contrast comes from the remaining 378 pairs, weighted by the number of withheld outcomes on which files disagree. The same four direct replies are reused in more than one match. Their layout-level partition does not identify the impact of passing a control. The posterior arm has 507 split pairs out of 1,296 even with both printed probabilities in identical positions. The test can reject a fixed translation as a complete explanation without establishing what anyone inferred. No new model calls or program executions contributed to this result.

## Follow-up specified after the fixed-map results

27 December 2026 UTC. This second retrospective diagnostic is outside the paper. All summaries above and the existing factorial decomposition are known. The average number of rate reversals by itself does not distinguish full success on both observations from success on just one. The previous match combines two opposite corners of the same grid.

* Within each informative project, profile and fixed layout, classify the four responses at the two observations and two rates. Use the exhaustive 16 possible binary tables, before interpreting individual examples. Distinguish constants, functions of observation alone, functions of rate alone, one exceptional corner, the exact modal rule and its inverse. For the posterior arm hold physical probability row order fixed. In that arm the two probabilities are already visible, so no calculation of the mode is necessary.
* Reconstruct the full arm gain over hidden by the number of modal choices per four-cell table, retaining tied projects with zero contribution. Attribute gain separately to complete tables following the rule, complete reversals, partial successes and partial failures. Do not classify an individual success or a switch as full use of the rate information.
* As a falsification bound, permit a different additive threshold in the two evidence features in every such table. Determine the minimum edits to reproduce each table, including the minimum number of applications changing program output. This is a comparison to a fixed class of deterministic response tables, with no claim about latent model computations. Enumerate the candidate tables exactly and check the fit independently by the two diagonals. Count tables that pass all direct controls separately. Examine the main, code-omitted, six original and six repeated schedules without pooling. No changes to earlier comparisons or tests.

## Four-prompt results and a limit on interpreting zero

The [calculator](xq6eu_grid.py) and [second reconstruction](test_xq6eu_grid.py) implement the question at `5073c553` without changing the paper. The smallest unit is a layout within a project and profile. Order the four physical outputs by observed file 0 then 1, and by low then high rate within each. The modal table is 1001. Its reverse is 0110. Either 0011 or 1100 is a function of the observation alone. Either 0101 or 1010 is a function of the rate alone. The other tables are constants or have exactly one exceptional cell.

| Main schedule | Four modal | Three | Two, constant | Two, observation | Two, rate | One | None | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Stated | 0 | 21 | 160 | 99 | 7 | 37 | 0 | 324 |
| Posterior | 29 | 156 | 270 | 156 | 4 | 31 | 2 | 648 |

Each count in the body of the table refers to a set of four decisions. Column labels count selections of the more likely file. All 29 perfect posterior tables belong to OLMo in 18 projects. The two opposite tables belong to Rnj. The denominator doubles because each absolute row order is fixed separately. Among layouts with all four direct controls correct, the corresponding perfect counts are 0 of 245 and 25 of 490. The three tied-calibration projects have no unique target and retain their risk weights.

In the stated arm the 21 three-hit layouts each contribute one correct rate reversal. The 37 one-hit layouts each contribute one incorrect reversal. The seven rate-only layouts supply one of each. Thus 21 + 7 = 28 and 37 + 7 = 44, with no layout that succeeds on both observations. Across all layouts 632 of 1,296 replies favor the modal setting. This reconciles the [decision totals](../paper/xq6eu_tse/results/risks.csv) with the [paired result](../paper/xq6eu_tse/results/reversals.csv). Only the 58 partial layouts give nonzero contributions in the stated arm.

For h modal decisions and k distinguishing calls, the mean gain over hidden risk is k(h−2)/40 in loss units, because a modal hit lowers conditional loss by 0.4k/8 relative to hidden and a miss raises it by the same amount. The signed numerator for the stated arm is 101 − 209 = −108, divided by 144 for −0.75 points. For the posterior arm, perfect and opposite tables contribute 328 − 22 = 306, while partial tables contribute 803 − 166 = 637. Together 943/288 = 3.2743 points over hidden. These are two representations of the same observations.

**Fitting an alternative explanation.** Let the binary file be 1 if a + bO + cR is positive and 0 otherwise, with O and R coded −1 or +1. Opposite diagonal scores have the same sum, so it is impossible to select just the two positive corners of either diagonal. Enumerating coefficients in {−1,0,1} supplies strict witnesses for every other table. The minimum number of edits to match some such rule in each layout is zero in the stated arm. It is 31 of 2,592 decisions in the posterior arm, corresponding to 175 changed applications of withheld inputs, 126 in layouts where both files pass the separate check. In the posterior arm the model is explicitly given the interaction of O and R as a pair of numbers. Simple reading can therefore produce the 1001 pattern.

A separate rule is allowed to fit each table **after** seeing the answers. Four binary points impose little restriction. The perfect fit on stated responses cannot establish that inference was additive. No inference about a stable latent ability, stochastic repetition or statistical significance follows.

| Additional scope | Four modal in stated | Four modal in posterior | Opposite in posterior |
|---|---:|---:|---:|
| Six projects, original | 0/60 | 5/120 | 0/120 |
| Same six, repeat | 0/60 | 6/120 | 0/120 |
| Code omitted | 0/324 | 34/648 | 2/648 |

All three additional scopes have zero opposite tables in the stated arm. The repeat and subset reuse projects. The original and omitted-code arms have different prompts. Counts must not be pooled.

~~~sh
python3.11 -ISB reproduction/xq6eu_grid.py
python3.11 -ISB reproduction/xq6eu_grid.py --json
python3.11 -ISB reproduction/test_xq6eu_grid.py -q
~~~

### Planned check on what the margins already imply

Post hoc, after observing the preceding counts. A zero might already be forced by a lack of correct reversals at one observation. Keep both rates together, keep the project, profile and arm fixed, and allow all pairings of layouts between the two observed outcomes. Compute sharp minima and maxima for simultaneous correct reversals given each observation's count. Also average over all pairings solely as an arithmetic reference. Do the same for opposite reversals and report posterior results both fixing row order and allowing it to move. Never replace the actually matched count or use these arbitrary pairings as a reference distribution for inference.

### How much could matching alone change the count?

**At most two of 324 stated layouts could be perfect even after optimizing the pairings.** One OLMo observation contributes a single correct reversal and the other contributes seven across the 27 informative projects. These occur in disjoint projects. OLMo therefore cannot have a fully correct table under any within-project pairing. It is a lack of complementary successes, even before requiring the same layout. This limits how much information the headline zero adds to the separate reversal counts.

For each fixed project, profile and stratum of L layouts, let a and b count correct reversals in the two observation groups. If we are free to relabel the second group's layouts, the number of matches ranges from max(0,a+b−L) to min(a,b). The lower end first puts successes against misses. The upper end puts all successes in the smaller set against successes in the larger. Every intermediate integer is possible. The arithmetic average over bijections is ab/L because each success can face any of the L entries equally often. Sum the results across strata. The same reasoning applies to opposite reversals separately. The two extremes need not come from the same pairing.

| Arm and preserved layout features | Direction | At observation 0 | At observation 1 | Matched | Minimum | Mean over all pairings | Maximum |
|---|---|---:|---:|---:|---:|---:|---:|
| Stated, L = 4 | Correct | 7 | 21 | 0 | 0 | 1 | 2 |
| Stated, L = 4 | Opposite | 33 | 11 | 0 | 0 | 1.75 | 6 |
| Posterior, row order fixed, L = 4 | Correct | 101 | 117 | 29 | 0 | 22 | 49 |
| Posterior, row order fixed, L = 4 | Opposite | 18 | 21 | 2 | 0 | 1.50 | 5 |
| Posterior, row order free, L = 8 | Correct | 101 | 117 | 29 | 0 | 24 | 65 |
| Posterior, row order free, L = 8 | Opposite | 18 | 21 | 2 | 0 | 1.75 | 7 |

The matched column is the only observed comparison. Re-pairing changes the assignment, menu or row order allowed to match and may destroy the identical-layout condition. These are bounds on possible overlap of recorded successes, not bounds on a population ability or an intervention. The [test](test_xq6eu_grid.py) independently reads the two rates for each observation. It checks the intersection result over all 24 and 40,320 bijections for each occupancy count. Run `python3.11 -ISB reproduction/xq6eu_grid.py --bounds` for all 24 combinations of arm definition, profile scope and direction.
