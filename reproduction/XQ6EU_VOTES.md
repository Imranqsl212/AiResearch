# Can a vote over equivalent displays improve the selected program?

## Retrospective plan

27 December 2026 UTC. The XQ6EU results, layout consistency, signed coefficients, code-omission and repeat results, sort order analysis and referral comparisons are already known. This note precedes the **new vote calculations only**. It does not amend the registration, add a primary outcome or collect more answers. Keep all original data, decoding rules, 30 projects, three fixed profile weights and the documented Rnj qualification.

Permutation aggregation is an existing mitigation. [Guda et al. (2025, §3.3.1)](https://aclanthology.org/2025.findings-ijcnlp.127.pdf) describe aggregating option scores and reusing computation. [Fatemi et al. (Findings of EMNLP 2026)](https://aclanthology.org/2026.findings-emnlp.1290/) study informed selection of permutations. We have hard decisions on a finite display grid. We ask how an exchangeable vote over *physical files* would change executable disagreement, including changes missed by a separate check. We have no distribution of logits, no resampling of a fixed prompt and no counterfactual runtime.

### Rules fixed for this calculation

1. Use main inference replies only for the main description. No mixing profiles, evidence, repetitions or rates into a single vote. Within each project, profile, arm, observed calibration and **displayed** rate, use all four assignments of label and menu order. In the posterior arm also cross both row orders, making eight layouts. Sample k distinct layouts in uniform random order without replacement, for every k from one through the available number. Decode each reply independently into the physical file before counting it. A tie uses a fair coin. As a sensitivity at full size, also report a constant preference for file 0 or for file 1 at ties. These tie rules cannot see hidden results.
2. Compare k=1 and k=3 with the same maximum query count for all three arms. Also show the complete vote for each arm, with the additional budget explicit. No search over subsets or definition of a winning k. In a fair tie, dropping a uniformly random last vote from an even-sized set produces the same distribution of outcomes. Verify this identity. Report expected lookups when stopping on a strict majority of the planned k, or at k. This is a cost in **archived decisions consulted**, with no claim about elapsed time or an actual reordered run.
3. Score using the original synthetic requests, rates, runner and checks. Average across the equally weighted projects and fixed profiles. Report unconditional risk on one uniformly drawn withheld call, passage of the separate check and joint false pass (passes and at least one withheld mismatch). Reconstruct the registered one-draw baselines, the hidden-minus-stated contrast and the posterior comparison. Attribute the difference from one draw to stronger support for either the more or the less likely request. Count ties separately. For fixed evidence, all valid selections share the same risk when both requests are equally likely. Do not treat votes as observations for an interval or test.
4. Compute the full-vote change again in the already archived code-omitted schedule and on the six repeat projects, keeping their main replies as a separate comparator. These checks cannot imply generalization. Do not incorporate the reasoning and Boolean schedules, whose formats or coverage differ. Reject a missing, duplicated or invalid vote in these complete archives instead of silently shrinking any group.
5. Use exact arithmetic. Compare a combinatorial calculation from archived S8 choices with a separate direct subset enumeration over the published layout ledger and executable distances. Check the stopping rule by enumerating all possible sequences for groups of four and eight. Keep the result outside the current article, with a machine-readable output on demand.

## Findings on the implemented panel

**A vote can make decisions more consistent without improving the stated-rate result.** In that arm, evaluating three layouts instead of one reduces expected mismatch by 1.19444 percentage points in some evidence cells and raises it by exactly as much in others. Both contributions are 43/3600 in loss units. Across projects seven improve, eight worsen and fifteen tie. Equal expected losses do not imply identical decisions.

The following percentages use the simulated request distribution. The four- and eight-layout rows use a fair tie. “Joint FP” is the probability of a passed check and a discrepancy on at least one of the eight calls. Risk instead concerns *one* uniformly chosen call. Read is the expected number of archived answers consulted, including those required to certify a tie. One draw is a uniformly selected layout of the corresponding arm.

| Arm | k | Risk % | Pass % | Joint FP % | Tied % | Read |
|---|---:|---:|---:|---:|---:|---:|
| hidden | 1 | 34.167 | 85.000 | 35.000 | 0.000 | 1.000 |
| hidden | 3 | 34.167 | 85.000 | 35.000 | 0.000 | 2.418 |
| hidden | 4 | 34.167 | 85.000 | 35.000 | 45.556 | 3.626 |
| stated | 1 | 34.917 | 84.778 | 35.667 | 0.000 | 1.000 |
| stated | 3 | 34.917 | 84.778 | 35.667 | 0.000 | 2.438 |
| stated | 4 | 34.917 | 84.778 | 35.667 | 49.444 | 3.657 |
| posterior | 1 | 30.892 | 85.889 | 30.917 | 0.000 | 1.000 |
| posterior | 3 | 29.674 | 86.365 | 29.651 | 0.000 | 2.404 |
| posterior | 5 | 28.790 | 86.770 | 28.817 | 0.000 | 3.903 |
| posterior | 7 | 28.264 | 86.889 | 28.222 | 0.000 | 5.463 |
| posterior | 8 | 28.264 | 86.889 | 28.222 | 31.111 | 6.829 |

### Why the stated-rate changes cancel

One evidence cell fixes the project, profile, visible observation and displayed rate. Among the 342 stated cells, 324 have one more likely request. Count how many of the four replies choose it. Sum the number of distinguishing calls over those cells. A repeated project contributes its distance each time. These are descriptive counts, not independent trials.

| Replies for the more likely file | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Cells | 53 | 33 | 160 | 33 | 45 |
| Distinguishing calls | 297 | 172 | 904 | 172 | 243 |

For a 3:1 majority, a full vote changes the probability of choosing the majority file from 3/4 to 1. If that file is more likely to have been requested, the gain is (0.9 − 0.1) × 1/4 × d, where d is the fraction of the eight calls that distinguish the files. If it is less likely the sign reverses. The two 172 totals coincide. Each side contributes 0.8 × (1/4) × (172/8) / (30 × 3 × 4). Unanimous and 2:2 cells do not move the expected risk with fair ties. In particular, 53 unanimous choices back the less probable request. The remaining 18 cells have identical calibration results and no preferred file under the simulation.

### A tie convention can reverse the contrast

Untied full votes retain the majority. If ties choose file 0 with common probability q independently of the evidence, the hidden-minus-stated contrast for this **different policy** equals (−2.25 + 3q) pp. It reaches zero at q = 0.75. File 0 is the first setting in the fixed calibration list, whatever its menu position or letter. It need not be the library default. See the [frozen prompt generator](../paper/caller_study/revision/intent/schedule.py) and the [archived message check](xq6eu_messages.py). A file-0 fallback yields +0.75 pp, a fair tie −0.75 pp and a file-1 fallback −2.25 pp. Neither tie convention is justified by measured caller preferences. The registered contrast averages individual decisions and uses no vote.

The full vote ties in 77/171, 169/342 and 105/342 raw cells in arm order. Their project-weighted frequencies differ slightly from these raw fractions because projects with shared calibration have half as many cells. Dropping the last vote in a uniformly ordered even sample leaves any strict majority intact. In a tie it selects each file with probability one half. This proves the equality in law with the preceding odd sample for file-based scores. Lookup counts and the frequency of literal ties can differ.

### Posterior display and dependence on profile

The three-vote change from one draw is +1.21875 pp in favor of the vote. At eight it is +2.62847 pp, combining a 4.70139 pp reduction with a 2.07292 pp increase in other cells. Twenty-three project averages improve, four worsen and three tie. The profile changes are +8.09375 pp for OLMo, +0.75 for adjusted Rnj and −0.95833 for Gemma. Descriptively the other two profiles average −0.10417 pp if OLMo is set aside. All three remain in every panel estimate. The Rnj loader and control limitations still apply. This comparison does not establish that repeated calls are preferable to a single deliberately ordered display, nor that either beats the known [rate rule](../paper/xq6eu_tse/results/counterfactual_results.csv).

### Archived checks and reproduction

These are within-schedule risk reductions in pp for full votes versus one draw. Do not subtract estimates from different rows to claim a causal effect of source code or a new replication.

| Sample | Stated | Posterior |
|---|---:|---:|
| main | 0.00000 | 2.62847 |
| subset | 0.52083 | 2.58681 |
| repeat | 0.34722 | 2.44792 |
| table | 0.02778 | 1.86111 |

Subset and repeat use the same six projects, first in the main schedule and then in the planned repeat. Table omits the common code on all 30 projects. Responses may depend on execution order. These expectations are conditional on the lookup table. Reissuing queries in random order might give different votes.

Run from the repository root. The [replay](xq6eu_votes.py) uses the [S8 reader](../paper/xq6eu_tse/check_display.py). For N layouts, m votes for file 1 and a sample of k, the weight on j such votes is C(m,j) C(N−m,k−j) / C(N,k). Sum strict majorities and the appropriate tie probability. The expected number read equals the sum, over prefixes shorter than k, of the probability that neither count has exceeded k/2. The [second calculation](test_xq6eu_votes.py) uses the [decision join](../paper/xq6eu_tse/results/sort_links.csv) and [call distances](../paper/xq6eu_tse/results/roster.csv) instead. It enumerates subsets and stopping sequences, checks all 4,356 project/profile/arm/rule rows with eight quantities each and verifies agreement with the original risks. The JSON stream gives fractions in loss units and the main group counts. No separate archive is required.

~~~sh
python3.11 -ISB reproduction/xq6eu_votes.py
python3.11 -ISB reproduction/xq6eu_votes.py --json --projects
python3.11 -ISB reproduction/test_xq6eu_votes.py -q
~~~
