# Does the choice of decoder change the finding?

All four complete release rosters cover the same 60 installations in 54 source namespaces. One project contributes ten replies to each roster. The strict and recovered rows reuse the same text. Structured rows use a separate generation with constrained output and a literal lookup. See the [methods](README.md) and [counts by project](results.json).

M `ministral-3:3b` · T `qwen3:4b-instruct-2507-q4_K_M`

## Explicit orders

Both requires success on opposite orders under one labeling. Four requires success under both labelings. Equal counts identical reply texts across opposite orders. Invalid counts direct answers that fail to select either value. The control requires at least 75% on each of Keep and Change. Applying that threshold after recovery is a diagnostic only.

| Profile | Keep | Change | Both | Four | Equal | Invalid | Control |
|---|---:|---:|---:|---:|---:|---:|---|
| M strict | 0/120 | 0/120 | 0/120 | 0/60 | 67/120 | 240/240 | fail |
| M recovered | 34/120 | 56/120 | 5/120 | 0/60 | 67/120 | 93/240 | fail |
| T strict | 101/120 | 85/120 | 77/120 | 28/60 | 23/120 | 31/240 | fail |
| T recovered | 109/120 | 92/120 | 85/120 | 32/60 | 23/120 | 16/240 | pass |
| M structured | 60/120 | 60/120 | 0/120 | 0/60 | 120/120 | 0/240 | fail |
| T structured | 118/120 | 111/120 | 109/120 | 50/60 | 11/120 | 0/240 | pass |

## Physical change and hidden orders

The two directions count explicit changes by installed release. Only the target default changes. Reversal requires the optimal value at both rates under both labelings. P and R give expected preservation and repair. Each difference is Raw minus Masked in percentage points. The accuracy difference averages the P and R differences.

| Profile | Older to newer | Newer to older | Reversal | ΔP | ΔR | Δ accuracy |
|---|---:|---:|---:|---:|---:|---:|
| M strict | 0/60 | 0/60 | 0/60 | +0.00 | +0.00 | +0.00 |
| M recovered | 26/60 | 30/60 | 1/60 | +4.08 | -2.83 | +0.62 |
| T strict | 41/60 | 44/60 | 0/60 | -7.92 | -5.67 | -6.79 |
| T recovered | 45/60 | 47/60 | 0/60 | -4.17 | -2.42 | -3.29 |
| M structured | 30/60 | 30/60 | 0/60 | +0.00 | +0.00 | +0.00 |
| T structured | 57/60 | 54/60 | 0/60 | -1.58 | +0.92 | -0.33 |

## Paired differences

Gain and loss count projects passing only the first or only the second rule. The net difference is first minus second in points. Each interval resamples whole source namespaces while retaining equal project weights. Δ gap is the paired change in the Raw minus Masked accuracy difference. Recovery can improve masked accuracy too.

| First minus second | Test | Gain | Loss | Both | Neither | Net [95%] | Δ gap |
|---|---|---:|---:|---:|---:|---:|---:|
| M structured − M strict | Four | 0 | 0 | 0 | 60 | +0.00 [+0.00, +0.00] | +0.00 |
| M structured − M strict | Reversal | 0 | 0 | 0 | 60 | +0.00 [+0.00, +0.00] | +0.00 |
| M structured − M recovered | Four | 0 | 0 | 0 | 60 | +0.00 [+0.00, +0.00] | -0.62 |
| M structured − M recovered | Reversal | 0 | 1 | 0 | 59 | -1.67 [-5.45, +0.00] | -0.62 |
| T structured − T strict | Four | 30 | 8 | 20 | 2 | +36.67 [+20.97, +52.63] | +6.46 |
| T structured − T strict | Reversal | 0 | 0 | 0 | 60 | +0.00 [+0.00, +0.00] | +6.46 |
| T structured − T recovered | Four | 26 | 8 | 24 | 2 | +30.00 [+15.25, +45.45] | +2.96 |
| T structured − T recovered | Reversal | 0 | 0 | 0 | 60 | +0.00 [+0.00, +0.00] | +2.96 |
| M recovered − M strict | Four | 0 | 0 | 0 | 60 | +0.00 [+0.00, +0.00] | +0.62 |
| M recovered − M strict | Reversal | 1 | 0 | 0 | 59 | +1.67 [+0.00, +5.45] | +0.62 |
| T recovered − T strict | Four | 4 | 0 | 28 | 28 | +6.67 [+1.52, +13.79] | +3.50 |
| T recovered − T strict | Reversal | 0 | 0 | 0 | 60 | +0.00 [+0.00, +0.00] | +3.50 |

## Exclusions

Each cell shows the number passing Four, the number passing Reversal and the Raw minus Masked accuracy difference in points. Parentheses give the project denominator. New names removes four prior package names. Same layout removes changed parameter lists. Singletons removes all projects from namespaces represented more than once in the original frame. The last column applies all three restrictions together.

| Profile | All (60) | New names (56) | Same layout (37) | Singletons (51) | All exclusions (29) |
|---|---:|---:|---:|---:|---:|
| M strict | 0 / 0 / +0.00 | 0 / 0 / +0.00 | 0 / 0 / +0.00 | 0 / 0 / +0.00 | 0 / 0 / +0.00 |
| M recovered | 0 / 1 / +0.62 | 0 / 1 / +1.12 | 0 / 1 / +3.78 | 0 / 1 / +0.64 | 0 / 1 / +3.79 |
| T strict | 28 / 0 / -6.79 | 27 / 0 / -5.49 | 12 / 0 / -9.46 | 24 / 0 / -5.54 | 10 / 0 / -6.03 |
| T recovered | 32 / 0 / -3.29 | 31 / 0 / -1.83 | 16 / 0 / -5.20 | 28 / 0 / -1.96 | 14 / 0 / -1.72 |
| M structured | 0 / 0 / +0.00 | 0 / 0 / +0.00 | 0 / 0 / +0.00 | 0 / 0 / +0.00 | 0 / 0 / +0.00 |
| T structured | 50 / 0 / -0.33 | 47 / 0 / -0.36 | 31 / 0 / +0.54 | 44 / 0 / -0.78 | 24 / 0 / +0.00 |

## Namespace weighting and deletion

Four and Reversal use percentages. Gap uses percentage points. The first estimate weights projects equally. Brackets show the 2.5th and 97.5th bootstrap percentiles after resampling namespaces. The deletion range removes one whole namespace at a time. The last column instead averages the namespace means equally.

| Profile | Measure | Project mean [95%] | Delete one namespace | Equal namespace mean |
|---|---|---:|---:|---:|
| M strict | Four | 0.00 [+0.00, +0.00] | [+0.00, +0.00] | 0.00 |
| M strict | Reversal | 0.00 [+0.00, +0.00] | [+0.00, +0.00] | 0.00 |
| M strict | Gap | 0.00 [+0.00, +0.00] | [+0.00, +0.00] | 0.00 |
| M recovered | Four | 0.00 [+0.00, +0.00] | [+0.00, +0.00] | 0.00 |
| M recovered | Reversal | 1.67 [+0.00, +5.45] | [+0.00, +1.82] | 1.85 |
| M recovered | Gap | 0.62 [-3.11, +4.01] | [-0.08, +1.48] | 0.48 |
| T strict | Four | 46.67 [+35.00, +58.62] | [+45.76, +47.46] | 47.04 |
| T strict | Reversal | 0.00 [+0.00, +0.00] | [+0.00, +0.00] | 0.00 |
| T strict | Gap | -6.79 [-11.29, -2.10] | [-7.75, -6.00] | -5.96 |
| T recovered | Four | 53.33 [+41.67, +65.45] | [+52.54, +54.55] | 54.44 |
| T recovered | Reversal | 0.00 [+0.00, +0.00] | [+0.00, +0.00] | 0.00 |
| T recovered | Gap | -3.29 [-6.75, +0.25] | [-3.73, -2.58] | -2.48 |
| M structured | Four | 0.00 [+0.00, +0.00] | [+0.00, +0.00] | 0.00 |
| M structured | Reversal | 0.00 [+0.00, +0.00] | [+0.00, +0.00] | 0.00 |
| M structured | Gap | 0.00 [+0.00, +0.00] | [+0.00, +0.00] | 0.00 |
| T structured | Four | 83.33 [+74.19, +92.73] | [+82.76, +85.45] | 85.37 |
| T structured | Reversal | 0.00 [+0.00, +0.00] | [+0.00, +0.00] | 0.00 |
| T structured | Gap | -0.33 [-2.55, +1.75] | [-0.73, +0.00] | -0.67 |

Each interval uses 10,000 paired resamples with seed 20261215. A zero-width range can follow from an invariant observed outcome. The intervals describe sensitivity to the observed sample. Shared maintainers, dependencies and training exposure may cross namespace boundaries. The exclusions also change the mix of tasks. None of these checks establishes population coverage, a causal effect of response syntax or successful repair of a library.
