# How far does retaining the installation go?

This [secondary comparison](PROTOCOL.md) uses the same guarded joint deliveries as the [Python transfer pilot](../transfer/README.md). It gives each project equal weight. Each veto releases the installation in place of a Masked delivery. The [exact data](results.json) include every exclusion, signal ceiling and randomization probability.

Each Masked panel has 40 proposals. Each other view has 200 responses on the same 40 contexts. The fractions below are probability masses in tenths under each possible requirement. Changes are percentage points from Masked. All tests of strict thresholds use exact values.

## Qwen3

Of the 40 Masked deliveries, 29 implement the installation, 0 the alternative and 11 neither. Invalid replies keep the installation.

| View | Preserved | Repaired | Δ preservation | Δ repair | Joint 5 | Joint 2.5 |
|---|---:|---:|---:|---:|---:|---:|
| Masked | 145/200 | 0/200 | — | — | — | — |
| Raw | 676/1000 | 0/1000 | -4.90 | 0.00 | No | No |
| Count | 775/1000 | 0/1000 | +5.00 | 0.00 | Yes | Yes |
| Posterior | 724/1000 | 0/1000 | -0.10 | 0.00 | No | No |

### Withholding with no history

The veto-probability intervals meeting the changes in expectation are [2/11, 1] for a repair loss below five points and [2/11, 1] for a loss below 2.5. Both require at least five points of additional preservation. The left endpoint is included. A parenthesis excludes the right endpoint.

The last two columns give the probability in percent of meeting both conditions in one draw with an independent veto coin per context. The only randomness here is the policy.

| Veto probability | Expected Δ preservation | Expected Δ repair | Draw 5 | Draw 2.5 |
|---|---:|---:|---:|---:|
| 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| 1/20 | +1.38 | 0.00 | 10.19 | 10.19 |
| 1/10 | +2.75 | 0.00 | 30.26 | 30.26 |
| 1/5 | +5.50 | 0.00 | 67.79 | 67.79 |
| 1/2 | +13.75 | 0.00 | 99.41 | 99.41 |
| 1 | +27.50 | 0.00 | 100.00 | 100.00 |

### How much repair survives at the same preservation?

Percentages show the observed rate and the best expected repair using only the Masked files. The three controllers see no history, one uniform pair, or the exact probability of a faulty start. A dash indicates an infeasible comparison or a target without an observed delivery.

| Target | Preservation | Observed repair | No history | One card | Full probability |
|---|---:|---:|---:|---:|---:|
| Gain five | 77.50 | — | 0.00 | 0.00 | 0.00 |
| Raw | 67.60 | 0.00 | — | — | — |
| Count | 77.50 | 0.00 | 0.00 | 0.00 | 0.00 |
| Posterior | 72.40 | 0.00 | — | — | — |

### Sensitivity of Raw to one omission

For each feasible comparison take the observed repair minus the matching ceiling. Ranges are in percentage points. The changes in the first two columns include every omission.

| Exclusion | Δ preservation | Δ repair | Feasible | Over blind | Over one card | Over full |
|---|---:|---:|---:|---:|---:|---:|
| Project | -5.44 to 0.00 | 0.00 to 0.00 | 1/10 | 0.00 to 0.00 | 0.00 to 0.00 | 0.00 to 0.00 |
| Owner | -6.12 to 0.00 | 0.00 to 0.00 | 1/9 | 0.00 to 0.00 | 0.00 to 0.00 | 0.00 to 0.00 |

## Granite

Of the 40 Masked deliveries, 34 implement the installation, 0 the alternative and 6 neither. Invalid replies keep the installation.

| View | Preserved | Repaired | Δ preservation | Δ repair | Joint 5 | Joint 2.5 |
|---|---:|---:|---:|---:|---:|---:|
| Masked | 170/200 | 0/200 | — | — | — | — |
| Raw | 850/1000 | 0/1000 | 0.00 | 0.00 | No | No |
| Count | 850/1000 | 0/1000 | 0.00 | 0.00 | No | No |
| Posterior | 850/1000 | 0/1000 | 0.00 | 0.00 | No | No |

### Withholding with no history

The veto-probability intervals meeting the changes in expectation are [1/3, 1] for a repair loss below five points and [1/3, 1] for a loss below 2.5. Both require at least five points of additional preservation. The left endpoint is included. A parenthesis excludes the right endpoint.

The last two columns give the probability in percent of meeting both conditions in one draw with an independent veto coin per context. The only randomness here is the policy.

| Veto probability | Expected Δ preservation | Expected Δ repair | Draw 5 | Draw 2.5 |
|---|---:|---:|---:|---:|
| 0 | 0.00 | 0.00 | 0.00 | 0.00 |
| 1/20 | +0.75 | 0.00 | 3.28 | 3.28 |
| 1/10 | +1.50 | 0.00 | 11.43 | 11.43 |
| 1/5 | +3.00 | 0.00 | 34.46 | 34.46 |
| 1/2 | +7.50 | 0.00 | 89.06 | 89.06 |
| 1 | +15.00 | 0.00 | 100.00 | 100.00 |

### How much repair survives at the same preservation?

Percentages show the observed rate and the best expected repair using only the Masked files. The three controllers see no history, one uniform pair, or the exact probability of a faulty start. A dash indicates an infeasible comparison or a target without an observed delivery.

| Target | Preservation | Observed repair | No history | One card | Full probability |
|---|---:|---:|---:|---:|---:|
| Gain five | 90.00 | — | 0.00 | 0.00 | 0.00 |
| Raw | 85.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Count | 85.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Posterior | 85.00 | 0.00 | 0.00 | 0.00 | 0.00 |

### Sensitivity of Raw to one omission

For each feasible comparison take the observed repair minus the matching ceiling. Ranges are in percentage points. The changes in the first two columns include every omission.

| Exclusion | Δ preservation | Δ repair | Feasible | Over blind | Over one card | Over full |
|---|---:|---:|---:|---:|---:|---:|
| Project | 0.00 to 0.00 | 0.00 to 0.00 | 10/10 | 0.00 to 0.00 | 0.00 to 0.00 | 0.00 to 0.00 |
| Owner | 0.00 to 0.00 | 0.00 to 0.00 | 9/9 | 0.00 to 0.00 | 0.00 to 0.00 | 0.00 to 0.00 |

The comparisons concern controls that can only release a fixed file or retain the installation. They cannot distinguish reading history from changes in patch quality or other forms of selection. Exclusions describe this panel. No population inference is intended.
