# What can zero changes on repeated prompts establish?

All three profiles agreed on all 224 exact repeat pairs apiece. **Each profile had only 64 pairs from the 960 primary code prompts.** Within each of 16 contexts, the panel deliberately repeated the same four history indices. A randomized lookup can always agree on those four and give a fresh fair coin on every other history. A different reissue design can discriminate among explanations at a similar cost.

This is a secondary analysis after inspecting the [closed panel](../readout/panel.md). The original [protocol](../PANEL.md) fixes the repeat indices. This calculation uses **zero new observations**. A [separate protocol](../reissue/PROTOCOL.md) applies its conclusions to fresh draws.

## How much does agreement on the repeats constrain the fit?

A context fixes the programs, start, displayed value and all text except the active execution row. A deterministic fixed rule reads four positions and uses any lookup. An adaptive rule can choose each of at most four positions from earlier reads. Both can know the context and schedule. Fit each block separately to the **recorded choices**, including both good and bad decisions. Distances count the fewest rows on which such a rule differs. The locked version must match all four repeated histories exactly in that context.

| Profile | Raw pairs changed | Fixed /960 | Locked fixed /960 | Adaptive /960 | Locked adaptive /960 |
|---|---:|---:|---:|---:|---:|
| Qwen2.5-Coder 1.5B | 0/64 | 0 | 0 | 0 | 0 |
| Granite 4.0 Micro | 0/64 | 17 | 19 | 9 | 9 |
| Qwen3 4B Instruct 2507 | 0/64 | 10 | 10 | 6 | 6 |

The other pairs per profile cover 64 map, 64 flag and 32 fair-deck prompts. Locked fits there leave every distance unchanged. Each raw adaptive minimum is achievable with **all** differing rows outside the repeated subset. Other minimizers may differ on other rows. One witness per context is in [results.json](results.json), with one-based history numbers. The total counts 960 unique raw responses. Reissues carry no extra weight.

## A sharp design counterexample

Consider the ten agreement bits of the [canonical 60 histories](../identification/decks.json). A fixed permutation into the displayed order can be undone by renaming positions within a context. The prefixes of histories 1, 2, 31 and 32 are respectively 11, 00, 01 and 10. Thus the first two bits alone can fit **any** four repeated labels. Take these as a base lookup.

On each call choose one of the four columns below uniformly before seeing the row. Read the prefix and the two indicated positions, all one based. In that column's four-character string use the entry for the last two reads in order 00, 01, 10, 11. A one flips the base answer.

| Prefix | Read 5, 6 | Read 5, 7 | Read 6, 7 | Read 6, 9 |
|---|---|---|---|---|
| 00 | 0100 | 0110 | 1110 | 1000 |
| 01 | 0001 | 0110 | 1101 | 0100 |
| 10 | 1000 | 0110 | 1011 | 0010 |
| 11 | 0010 | 0110 | 0111 | 0001 |

Across the four columns the flip vectors are 0000 on all four repeats and 0011, 0110, 1010 or 1100 on respectively 20, 20, 4 and 12 other histories. Thus the four repeats are deterministic and each remaining history gives two answers of each kind. [construct.py](construct.py) checks all 16 base labelings. Each component uses four fixed positions. No algorithm gets a row index.

**Four reads are necessary for this guarantee with arbitrary repeated labels.** Partition the histories by whether their minority four-set belongs to family L or its companion in the [grid construction](../identification/README.md). Each part has 30 histories and identical multiplicities on each of the 175 projections to one, two or three positions. Each leaf of a depth-three tree fixes at most three positions. Hence its two part totals agree for every tree and every mixture. All four repeats belong to the companion part. Fair odds elsewhere would force exactly two positive repeat labels for the totals to agree. This condition fails in 16/16, 14/16 and 15/16 raw contexts respectively.

If two fresh binary draws are independent with the same distribution for each prompt, their disagreement probability is at most one half. With agreement certain on the selected repeats, disagreement averaged over uniform raw prompts can therefore reach **448/960**. The construction attains this ceiling. It describes a limitation of the repeat statistic. Fair coins on all other prompts would fit the observed near-constant blocks poorly. For a less variable example, select a locked adaptive minimizer on 98% of calls and use the four-column scheme otherwise. This gives a 1% chance of reversing the fitted rule on each of 896 other prompts, zero on the selected 64 and positive probability for the recorded vector. These examples do not estimate how the systems respond.

## What stronger assumptions buy

Suppose the indicators of disagreement are independent across the n selected pairs with respective probabilities dᵢ. The probability of zero changes is the product of (1 − dᵢ). By the arithmetic–geometric mean inequality this is at most (1 − mean d)ⁿ. A one-sided 95% upper bound after zero disagreements is 1 − .05^(1/n). With a common independent symmetric flip probability e ≤ .5 per call around a fixed response, d = 2e(1−e).

| Selected pairs, per profile | Mean d upper | Common e upper | Probability of zero at e = .01 |
|---|---:|---:|---:|
| 0/64 raw | .045730 | .023413 | .278061 |
| 0/192 across three views | .015482 | .007802 | .021499 |
| 0/224 including fair controls | .013285 | .006687 | .011337 |

The first bound concerns the selected prompts. Under fresh independent draws from stable prompt-specific laws, allowing arbitrary heterogeneity elsewhere gives an overall upper bound of (64 × .045730 + 896 × .5)/960 or about .470. Using the pooled flip bound for raw code would require the same flip probability across different interfaces, controls and unselected histories. Shared runtime state can also invalidate independence. Rows overlap. Bounds are illustrative per profile and scope, with no simultaneous coverage claim. The fitted distances cannot be substituted for realized flip counts.

## A prospective audit with a finite guarantee

After fixing the 960 responses y, privately draw one raw history at a time, independently **with replacement**. Reissue the identical prompt and compare with its recorded decision. Suppose the responder knows y, the selected context, the sampling distribution and previous calls. Before each fresh private draw it can choose any distribution over depth-four trees. The only row-specific inputs allowed are the at most four queried bits. Private randomness during a tree can equivalently be drawn before the history.

For a distribution w over histories let t be the smallest weighted disagreement with y over allowed trees. Every randomized strategy then disagrees with probability at least t, conditional on the past. The probability of matching all m calls is at most (1−t)ᵐ. The same argument holds when the audit was designed from y, because all the scored draws come later. A strategy that uses prompt length, a global count, a cached full response or information about the upcoming random draw is outside this class.

Maximize t. Because the responder gets a different tree per context, the best single context is optimal over all 960 rows. In a mixture the minimum weighted disagreement is the weighted average of the per-context minima. The following values condition on these exact recorded profiles.

| Profile | Uniform 960 t | Draws at .05 | Optimal context | Optimal t | Draws at .05 | Draws at .025 |
|---|---:|---:|---|---:|---:|---:|
| Coder | 0 | No finite count | None | 0 | No finite count | No finite count |
| Granite | 9/960 | 319 | Go CSV, start 0, producer 0 | 1/21 | 62 | 76 |
| Qwen3 | 6/960 | 478 | Go CSV, start 0, producer 1 | 1/15 | 44 | 54 |

Draw counts are the least m making the all-match bound at most the column threshold. For two separate claims a .025 threshold apiece controls their combined false rejection probability at .05 by the union bound. Zero mismatches on a future audit would challenge the restricted class. A mismatch would leave the test inconclusive. Neither outcome establishes counting or contract correctness. This design is sensitive to the initial choices. A different profile requires a new fit.

**Concrete schedules.** Units are one-based rows of the canonical deck. Use Raw code from C35, with the zero-based start and producer indices above. Retrieve the original request from the sealed plan. Select uniformly from the indicated set on each future call.

- Granite followed in 4/60 histories, rows 4, 6, 47 and 59. Draw among 1, 5, 10, 13, 22, 23, 28, 29, 34, 39, 41, 43, 45, 47, 49, 51, 52, 53, 55, 57 and 59. Every adaptive tree misses at least one of these 21.
- Qwen3 followed in 58/60 histories, inverting only at 15 and 57. Draw among 3, 5, 7, 9, 11, 13, 15, 16, 17, 19, 21, 23, 26, 30, 31, 33, 35, 37, 39, 41, 43, 45, 47, 49, 51, 53, 55, 57, 58 and 59. Every adaptive tree misses at least two of these 30.

Reissuing only the rare choices would admit a constant rule. Returning to the four old repeats gives a worst-case disagreement guarantee of zero. Keep new draw indices private until collection ends, score every assignment once, require valid exact agreement throughout and declare missing or invalid responses inconclusive. Do not replace failures. No fresh randomization, extra model calls or rejection decisions were made here.

## Checking optimality

[certificates.json](certificates.json) stores weights for each of the ten raw contexts with positive adaptive distance. The other 38 of 48 contexts have an exact fitted tree. The integer certificates give two inequalities with the same bound b and total mass T.

1. For auditor row weights summing to T, every depth-four tree disagrees on weight at least b. [verify.py](verify.py) sums signed weights at leaves, positive for one answer and negative for the other. It maximizes total absolute leaf weights recursively over possible next queries. The minimum loss equals half of T minus half of that maximum.
2. For responder tree weights summing to T, each history receives total error weight at most b. Each stored tree is represented by the one-based indices where its answer differs from the recorded one. Reconstruct those answers and check that some depth-four tree fits them exactly. The mixture gives error probability at most b/T against every audit. Drawing this mixture independently per call also shows that the all-match bound is sharp for the conditional game.

[search.py](search.py) generates the certificates by maximizing total weight of error columns with capacity one at each history. It adds violated columns using a weighted tree fit and keeps an integer basis adjugate. Verification needs only the two inequalities above. The first command replays the sealed receipts, reconstructs the repeats and checks all saved results with standard Python. The second also resolves every positive game. None of these commands contact a service.

~~~sh
python3 -B -S -m paper.astra_next.noise_floor
python3 -B -S -m paper.astra_next.noise_floor --solve
python3 -B -S -m unittest paper.astra_next.noise_floor.test_noise -v
~~~
