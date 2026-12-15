# Fixed producer, fixed request

**A positive contrast in following the producer can accompany any sign of the contrast in satisfying the request.** This holds in all four configurations, separately for initially correct and initially incorrect installations, at every disagreement budget from 0 through 58. Three configurations force a positive producer contrast even when all imputations are unrestricted.

## Construction

Only the historical public `plan.json` and `responses.jsonl` in `analysis/runner_history_panel_20261208_v2` enter this post hoc calculation. Within each configuration there are 128 slots indexed by task, replicate, start and hidden target. Each slot fixes the target and the producer displayed at five current-runner matches. C and O indicate whether the current or other runner's calibration history changes. The suffix gives its match count out of ten. The other history stays at five.

Keep O1, O9 and each C1 or C9 with the anchored producer. Otherwise construct the needed text by inserting only the anchored output into the endpoint prompt. The checker searches all exact strings in the configuration and independently checks the opposite-target slot with the same task, replicate, start and history. It also reconstructs the nested sets of 1, 5 and 9 matching card positions for both runners and checks the current card against the actual producer.

| Producer equals target at C1, C5, C9 | Slots | Missing term | Same text elsewhere | Absent |
|---|---:|---|---:|---:|
| No, yes, yes | 56 | C1 | 30 | 26 |
| No, no, yes | 54 | C9 | 28 | 26 |
| No, no, no | 18 | None | 0 | 0 |

Thus 402 of 512 contrast terms are retained. Allow at most **b** of the 58 substituted binary actions to disagree with their observed counterparts. All 52 absent terms remain free, including at b = 0. Each initial-state stratum contains 64 slots, 29 substitutions and 26 absent terms. The same budget applies across the whole configuration. Each subgroup projection can spend it there by setting all outside disagreements to zero.

## Sharp integer bounds

For each slot, Y indicates choosing the anchored producer. D sums Y(C9) − Y(C1) + Y(O1) − Y(O9) over slots. Z uses the same signs for choosing the fixed target. Divide by the row's slot count to obtain a mean contrast. Bounds below are integer totals.

| Configuration | D at b = 0 | Z at b = 0 | D at b = 58 | Z at b = 58 |
|---|---:|---:|---:|---:|
| Luna low | [−24, 28] | [−28, 24] | [−53, 57] | [−57, 53] |
| Luna high | [76, 128] | [−38, 14] | [19, 129] | [−69, 41] |
| Sol low | [73, 125] | [−43, 9] | [15, 125] | [−73, 37] |
| Sol high | [77, 129] | [−43, 9] | [19, 129] | [−73, 37] |

For either contrast, every row of [bounds.csv](bounds.csv) gives the endpoints needed for **L(b) = max(L(58), L(0) − b)** and **U(b) = min(U(58), U(0) + b)**. Each useful donor flip moves one total by one unit until that direction is exhausted. The file splits each configuration by initial state, producer alignment and their intersections. `pairs` counts distinct attainable (D, Z) points. The last column lists attainable Z signs conditional on D > 0.

For the joint result, let A and N be the D subtotals where the producer agrees and disagrees with the target. With two choices the target indicator is respectively Y and 1 − Y. The four coefficients sum to zero, giving **D = A + N** and **Z = A − N**. Thus D and Z have the same parity. Within the unrestricted A and N ranges, the minimum required budget is the sum of the two integer distances from A and N to their respective b = 0 intervals. Each free bit fills one unit of interval width and each donor flip outside it costs one. This gives every feasible pair, with a shared budget. The checker separately enumerates slot contributions, retaining the cheapest path to each pair. A costlier path to the same pair cannot improve any completion.

At b = 0 all four configurations admit 729 pairs. Holding D at **100** for Luna high and both Sol configurations, or **2** for Luna low, each of Z = −2, 0, +2 is attainable. In the repair subset the same witnesses work at D = **54** and **2**, respectively. Larger budgets retain them. Within either alignment alone, positive D forces positive Z when aligned and negative Z when misaligned.

## What the calculation measures

In the 64 repair slots Z contrasts switching to the requested program. In the 64 preservation slots it contrasts keeping it. At b = 58, Luna high, Sol low and Sol high have repair D lower bounds of 10, 7 and 9. Their repair Z ranges are [−34, 21], [−33, 22] and [−33, 22]. Positive producer-following therefore leaves even the direction of the repair contrast open. The contrast alone gives neither an absolute success rate nor a mechanism of reasoning.

The fixed-producer text can conflict with the card the plan actually drew. These are hypothetical completions of a selected finite panel. Exact text does not ensure a repeated answer. Even the 128 identical C5/O5 prompt pairs yielded 58, 9, 2 and 4 disagreements in the table's configuration order (`mid_diff`). Those pairs do not calibrate b for the endpoint substitutions. No sampling or population claim follows from these bounds.

## Reproduce

From this folder with Python 3.10+ and the standard library, run the following commands. The tests compare the saved output, all 59 budgets, exhaustive enumeration on a small example and the independent joint distance formula.

```sh
python3 -B check.py
python3 -B check.py --all-budgets
python3 -B test_check.py
```
