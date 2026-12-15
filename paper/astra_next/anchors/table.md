# Completing the same-display comparisons

Each entry below is an integer numerator or an interval of integer numerators. Divide by the listed denominator and multiply by 100 for percentage points. A contrast is a difference of changes. Its magnitude can exceed 100 points. The bounds hold the recorded actions fixed. See the [definitions and interpretation](README.md).

## Which contexts are included?

| Set | Histories | Contexts | Gaps | Divide by | Luna low | Luna high | Sol low | Sol high |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Complete | 38 | 76 | 0 | 76 | [-1, -1] | [76, 76] | [75, 75] | [76, 76] |
| Neutral | 64 | 128 | 52 | 128 | [-24, 28] | [76, 128] | [73, 125] | [77, 129] |
| C1 | 64 | 128 | 104 | 128 | [-58, 46] | [50, 154] | [48, 152] | [51, 155] |
| C9 | 64 | 128 | 104 | 128 | [-47, 57] | [49, 153] | [48, 152] | [50, 154] |
| Union | 64 | 180 | 208 | 180 | [-104, 104] | [23, 231] | [21, 229] | [25, 233] |
| Equal history | 64 | 180 | 208 | 256 | [-105, 103] | [99, 307] | [96, 304] | [101, 309] |
| Factorial | 64 | 256 | 512 | 256 | [-256, 256] | [-129, 383] | [-131, 381] | [-127, 385] |

## Same text under a different hidden request

Bounds use all 128 neutral slots. The budget limits the number of substitutions that may change the action, among 58 identical user texts. The 52 absent cells stay unrestricted. D measures following the producer. Z measures satisfying the neutral slot's hidden request. Each includes the subtraction for the other runner. The two ranges are marginal.

| Setting | Allowed changes | D /128 | Z /128 |
| --- | --- | --- | --- |
| Luna low | 0 | [-24, 28] | [-28, 24] |
| Luna low | 1 | [-25, 29] | [-29, 25] |
| Luna low | 5 | [-29, 33] | [-33, 29] |
| Luna low | 10 | [-34, 38] | [-38, 34] |
| Luna low | 20 | [-44, 48] | [-48, 44] |
| Luna low | 40 | [-53, 57] | [-57, 53] |
| Luna low | 58 | [-53, 57] | [-57, 53] |
| Luna high | 0 | [76, 128] | [-38, 14] |
| Luna high | 1 | [75, 129] | [-39, 15] |
| Luna high | 5 | [71, 129] | [-43, 19] |
| Luna high | 10 | [66, 129] | [-48, 24] |
| Luna high | 20 | [56, 129] | [-58, 34] |
| Luna high | 40 | [36, 129] | [-69, 41] |
| Luna high | 58 | [19, 129] | [-69, 41] |
| Sol low | 0 | [73, 125] | [-43, 9] |
| Sol low | 1 | [72, 125] | [-44, 10] |
| Sol low | 5 | [68, 125] | [-48, 14] |
| Sol low | 10 | [63, 125] | [-53, 19] |
| Sol low | 20 | [53, 125] | [-63, 29] |
| Sol low | 40 | [33, 125] | [-73, 37] |
| Sol low | 58 | [15, 125] | [-73, 37] |
| Sol high | 0 | [77, 129] | [-43, 9] |
| Sol high | 1 | [76, 129] | [-44, 10] |
| Sol high | 5 | [72, 129] | [-48, 14] |
| Sol high | 10 | [67, 129] | [-53, 19] |
| Sol high | 20 | [57, 129] | [-63, 29] |
| Sol high | 40 | [37, 129] | [-73, 37] |
| Sol high | 58 | [19, 129] | [-73, 37] |

## Two completions per setting

Use the observed choice for every observed text. On the 52 unseen messages complete every response by inverting or every response by copying. No model answered those messages. The first three columns after the rule use C9 minus C1 alone. The next three subtract the corresponding O9 minus O1 change. Fall counts current pairs changing from following to inversion, out of 128.

| Setting | Fill | Follow /128 | Preserve /64 | Repair /64 | D /128 | P adj /64 | R adj /64 | Fall |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Luna low | invert | 7 | 14 | 9 | 2 | 14 | 10 | 30 |
| Luna low | copy | 7 | -12 | -17 | 2 | -12 | -16 | 26 |
| Luna high | invert | 98 | 5 | 9 | 102 | 7 | 7 | 0 |
| Luna high | copy | 98 | -21 | -17 | 102 | -19 | -19 | 0 |
| Sol low | invert | 102 | 2 | 8 | 99 | 1 | 8 | 0 |
| Sol low | copy | 102 | -24 | -18 | 99 | -25 | -18 | 0 |
| Sol high | invert | 102 | 2 | 8 | 103 | 1 | 8 | 0 |
| Sol high | copy | 102 | -24 | -18 | 103 | -25 | -18 | 0 |

## Sensitivity to endpoint ordering

Require nondecreasing following between C1 and C9. Optionally put C5, O5 or both observed neutral answers between them. C5 and O5 may differ from each other. Incompatible counts are out of 128. With even one conflict the assumed restriction is infeasible for this setting. Ranges are shown for the current runner alone.

| Setting | Constraint | Conflicts | Follow /128 | Preserve /64 | Repair /64 |
| --- | --- | --- | --- | --- | --- |
| Luna low | endpoints | 16 | infeasible | infeasible | infeasible |
| Luna low | C5 | 47 | infeasible | infeasible | infeasible |
| Luna low | O5 | 50 | infeasible | infeasible | infeasible |
| Luna low | both | 63 | infeasible | infeasible | infeasible |
| Luna high | endpoints | 0 | [72, 124] | [-21, 5] | [-17, 9] |
| Luna high | C5 | 1 | infeasible | infeasible | infeasible |
| Luna high | O5 | 1 | infeasible | infeasible | infeasible |
| Luna high | both | 1 | infeasible | infeasible | infeasible |
| Sol low | endpoints | 0 | [76, 128] | [-24, 2] | [-18, 8] |
| Sol low | C5 | 0 | [101, 128] | [-24, 2] | [-3, -2] |
| Sol low | O5 | 0 | [101, 128] | [-24, 2] | [-2, -1] |
| Sol low | both | 0 | [102, 128] | [-24, 2] | [-2, -2] |
| Sol high | endpoints | 0 | [76, 128] | [-24, 2] | [-18, 8] |
| Sol high | C5 | 0 | [101, 128] | [-24, 2] | [-3, -2] |
| Sol high | O5 | 0 | [103, 128] | [-24, 1] | [-2, -2] |
| Sol high | both | 0 | [103, 128] | [-24, 1] | [-2, -2] |

## Leave one interface out

These are producer bounds at the neutral anchor. All 96 remaining slots contribute. Each range uses either no disagreements on the observed texts or unrestricted imputation.

| Omitted | Budget | Luna low | Luna high | Sol low | Sol high |
| --- | --- | --- | --- | --- | --- |
| configparser | 0 | [-12, 28] | [56, 96] | [54, 94] | [57, 97] |
| configparser | 58 | [-36, 48] | [13, 97] | [10, 94] | [13, 97] |
| decimal | 0 | [-15, 21] | [60, 96] | [58, 94] | [61, 97] |
| decimal | 58 | [-35, 45] | [17, 97] | [14, 94] | [17, 97] |
| statistics | 0 | [-26, 16] | [57, 99] | [52, 94] | [54, 96] |
| statistics | 58 | [-47, 39] | [13, 99] | [8, 94] | [10, 96] |
| textwrap | 0 | [-19, 19] | [55, 93] | [55, 93] | [59, 97] |
| textwrap | 58 | [-41, 39] | [14, 94] | [13, 93] | [17, 97] |

## Cross-check

The text reconstruction matched all 28 context summaries. Across 36 groups the minimum substitution costs match for all 19,868 attainable pairs. The budget audit checked 2,124 projections. Intermediate records are available in [the slot index](cells.jsonl) and [the numeric results](results.json).
