# What can a downstream reader change about the sign of a result?

**Post hoc sensitivity analysis of the archived panel.** See the [local plan](OBSERVER_PLAN.md), [order lookup](DISPLAY_ORDER.md), [executable derivation](observers.py) and [separate check](check_observers.py). This changes neither the registered H1 denominator nor its outcome. The empirical anchor is a set of existing readback records. The mathematical bounds use hypothetical, sometimes extreme equivalences. Neither supplies labels for user harm.

## A condition for preserving direction

There are two physical files per project. Each matches its own explicit reference at all eight withheld inputs. Let q(j,a,t) be the joint probability of true request t and selection of the opposite file in project j and arm a, under the original balanced layouts, simulated request law and fixed profile weights. Its maximum is 1/2. The two q values sum to the probability of a wrong file. The calibration and the subsequent eight calls are separate. One decision applies to all of the calls.

For a comparison L minus R define c(j,t) = q(j,L,t) − q(j,R,t). Positive favors R. Suppose the caller applies the same deterministic function to the selected outcome and to the explicit reference. It sees a typed return or an exception class. It can depend on the project, and optionally the input. It cannot see the model, arm, run, latent choice identity or any unrecorded state. For a given request write b(j,i,t) = 1 if file outputs on input i remain distinguishable through that function, and 0 otherwise. Equal records cannot become different. With the original uniform project and input weights the contrast is exactly

    Δ = Σ_j Σ_i Σ_t c(j,t) b(j,i,t) / (30 × 8).

The identity follows by conditioning on the two possible requests. Correct choices have zero loss. On a wrong choice only the distinction between the two outcomes matters. All saved positions contributing here were valid. This argument need not hold for invalid replies, three or more files, a reader with access to hidden state, or a reference that the corresponding file itself fails to reproduce.

For a **common reader** the flag is identical for both requests. The sign is nonnegative for every such reader and every common choice of nonnegative project and input weights if and only if c(j,0) + c(j,1) is nonnegative in each project with any typed distinction. For **request-specific contracts**, each of c(j,0) and c(j,1) must be nonnegative. Sufficiency follows term by term. Necessity follows by retaining one offending project's distinctions, with the other projects mapped to constants. For the second statement retain only the offending contract there. Constant functions make strict improvement impossible to guarantee over the unrestricted class. Reversing the inequalities gives the condition for nonpositive contrasts. Profile weights, the prompt distribution and request probabilities stay fixed throughout.

A common reader erases a difference **without transferring the call's probability to the other seven**. Changing which inputs are frequent is a separate [workload question](INPUT_MIX.md). A coordinated migration that changes the decoder with the selected sender also falls outside the common fixed-reader interpretation.

## Equal project and call weights

Sharp minima and maxima in percentage points are reported separately for each contrast. A floor of one preserves at least one distinguishing pair per project, and per request when contracts differ. This is an optional mathematical restriction. Some recorded comparisons erase all differences in a project.

| Contrast | Original | Common | Common, floor one | By request | By request, floor one |
|---|---:|---:|---:|---:|---:|
| Hidden − stated | −0.7500 | [−1.0139, 0.2639] | [−0.9514, 0.0903] | [−2.2613, 1.5113] | [−1.9818, 1.1207] |
| Stated − posterior | 4.0243 | [0, 4.0243] | [0.7326, 4.0243] | [−0.7174, 4.7418] | [0.1580, 4.5990] |
| Hidden − posterior | 3.2743 | [0, 3.2743] | [0.6215, 3.2743] | [−1.9232, 5.1975] | [−0.9523, 4.8481] |
| Stated − larger first | 6.6181 | [0, 6.6181] | [1.1736, 6.6181] | [−0.4609, 7.0790] | [0.8056, 6.9861] |
| Stated − smaller first | 1.4306 | [−0.2778, 1.7083] | [0.0625, 1.6597] | [−1.5460, 2.9766] | [−0.9644, 2.6866] |
| Smaller − larger first | 5.1875 | [−0.0903, 5.2778] | [0.8264, 5.2431] | [−0.1545, 5.3420] | [0.7760, 5.2934] |

* **H1.** Among the 164 distinguishing project and input pairs, suppressing any 45 or fewer cannot remove the negative sign for a common reader. Exactly 46 can make the mean zero and 47 can reverse it, to +1/14400 in loss units. The archived construction for 47 erases all distinctions in seven projects. Requiring a distinction in every project raises these two minima to 57 and 58. These are selected counterexamples. A randomly chosen subset of the same size may do nothing or magnify the negative contrast.
* **The posterior comparison.** With equal profiles and both row orders, a common reader can attenuate the stated minus posterior advantage to zero, but cannot reverse it, even with arbitrary common workload weights on the observed support. All 149 distinguishing pairs in the 27 positive projects must disappear to reach zero under uniform weights. The three remaining projects have indistinguishable calibration outputs. Sorting the smaller probability first breaks this projectwise property.
* **How this guarantee fails.** In 14 projects the two conditional contributions to stated minus posterior have opposite signs. A caller using a different contract under each request can reverse the average by discarding 165 of 328 directional distinctions. At least one retained distinction per project and request would prevent this specific reversal under the original weights. The two requests are local options, with no common meaning across libraries.
* **Profile dependence.** OLMo alone also has no negative project for stated minus posterior. Adjusted Rnj has eight and Gemma has two. A common reader can take their averages down to −0.9896 and −0.2708 pp respectively. Robustness of the equal-profile estimate does not imply robustness for a single engine or a different weighting. All of these findings are conditional on the implemented loaders.

## What the recorded readers actually distinguish

In [five document projects](results/reader_cases.csv), 29 of 40 typed pairs differ. Native parsed comparisons retain two. Ignoring mapping order retains one. The native P20 comparison uses its stored equality flag because serializing a nested ordered mapping can lose its Python type. In [three receiver projects](CONSUMERS.md), 15 of 24 producer pairs differ and each fixed convention retains 11. The conventions may read different values, but here they distinguish the same pairs. The two settings are compared under the reader corresponding to the requested file, held fixed for candidate and reference.

| Projects and receiver rule | Distinguishable pairs | H − S, pp | S − P, pp | Smaller − larger first, pp |
|---|---:|---:|---:|---:|
| All eight, typed | 44 / 64 | −0.9375 | 3.8672 | 6.3281 |
| Native document comparison and fixed receivers | 13 / 64 | −0.2083 | 1.1589 | 1.7448 |
| Mapping order ignored and fixed receivers | 12 / 64 | −0.2344 | 1.0677 | 1.5104 |

This is a hypothetical bundle of measured contracts on a purposive subset. It does not show which contract a real deployment requires. Holding the native and fixed records in place and keeping the other 22 projects at typed equality yields H minus S of −0.5556 pp and S minus P of 3.3021 pp for all 30. If the other 22 projects instead use unspecified common readers, the ranges are [−0.7500, 0.1389] and [0.3090, 3.3021] pp. With unspecified request-specific contracts the second lower bound is −0.1866 pp. Under these same eight anchors the order spread remains positive even if the other contracts depend on the request, with a minimum of 0.3108 pp. Changing anchors or profile weights can change all these bounds. Each endpoint is optimized separately.

## Reproducible certificates

Every project has at most eight relevant edges. Take its typed records as vertices and the two outcomes on each withheld input as an edge. If a partition depends only on the output, endpoints of dropped edges must receive the same label, including equality forced through a chain of edges. A retained edge cannot lie inside one resulting component. Conversely assigning each component its own label realizes every mask that passes this check. A function that may also use the input can keep any subset of the differing edges.

P13 and P18 each have 32 input-aware masks but only 16 output-only masks because of repeated unordered outcome pairs. In this panel both families admit every retained **count** from zero through the number of distinctions in every project. Equal call weights therefore yield identical numerical frontiers despite different masks. The synthetic triangle test demonstrates a case with no attainable count of one.

For each project (or project and request) and each possible count of retained pairs, the first script stores one feasible mask. A dynamic program extends the preceding lower and upper sums by each count at its exact suppression cost. Induction on the number of projects gives the sharp bounds, without filling gaps by interpolation. A second script independently reads both execution orders, response journals and reader receipts. It takes unions of all binary cuts to generate the feasible masks. Every finite label has a binary encoding, and two labels differ if at least one bit differs. After validating contiguous count support, the script orders individual contributions from most to least favorable and vice versa, reserving the required minimum. This verifies both frontiers, every stored witness and all anchor comparisons without the first solver.

* [Feasible masks](results/observer_masks.csv) list bytes in hexadecimal. The most significant bit denotes the first withheld input. The eight-character bit fields use that same order.
* [Joint slopes](results/observer_slopes.csv) report joint masses as differences before weighing the calls. The conditional percentages double each component and multiply by the distinguishing fraction. [Sharp bounds](results/observer_bounds.csv) include sign counts on projects or request slots. Blank reversal costs mean unattainable, or undefined if the starting contrast is zero.
* [Witnesses](results/observer_witnesses.csv) contain one byte per project in P01 through P30 order. For request-dependent readers the order is P01 request zero, P01 request one, then P02 request zero, and so on. A flat project loses every distinction under all applicable contracts. Reaching or passing zero and strict reversal are distinct goals.
* [Exact cost frontiers](results/observer_frontier.csv) are for the equal-profile panel. [Measured anchors](results/observer_anchors.csv) keep measured and unobserved projects distinct. Their whole-panel endpoints use the constant function or identity on each unspecified project or contract.

~~~sh
python3.11 -ISB paper/xq6eu_tse/test_observers.py
python3.11 -ISB paper/xq6eu_tse/observers.py
python3.11 -ISB paper/xq6eu_tse/check_observers.py
~~~
