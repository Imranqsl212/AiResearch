# Do opposite orders survive the edit?

Collection stopped for host workload concerns. The tables cover four complete release rosters and six development rosters. The [separate prefix and missingness account](closure.json) records 270 more receipts, one unresolved start and 929 unstarted assignments. Read the [plan](protocol.md), [release pairs](../release_expansion/README.md) and [project rows](results.json). The model grader measures default bindings only.

## Explicit orders

Both requires preserving and switching under one labeling. All four requires both under each labeling. Collision is an exact response match between opposite orders, even when invalid. Unmatched counts responses that denote neither candidate across all prompts. The gate requires at least 75% on both Keep and Switch.

| Wave | Keep | Switch | Both | All four | Collision | Unmatched | Gate |
|---|---:|---:|---:|---:|---:|---:|---|
| dev_c | 1/8 | 0/8 | 0/8 | 0/4 | 4/8 | 39/40 | fail |
| dev_g | 0/8 | 0/8 | 0/8 | 0/4 | 0/8 | 16/40 | fail |
| dev_m | 0/8 | 0/8 | 0/8 | 0/4 | 4/8 | 40/40 | fail |
| dev_t | 1/8 | 2/8 | 1/8 | 0/4 | 3/8 | 32/40 | fail |
| pickdev_m | 4/8 | 4/8 | 0/8 | 0/4 | 8/8 | 0/40 | fail |
| pickdev_t | 7/8 | 7/8 | 6/8 | 2/4 | 2/8 | 0/40 | pass |
| pickrelease_m | 60/120 | 60/120 | 0/120 | 0/60 | 120/120 | 0/600 | fail |
| pickrelease_t | 118/120 | 111/120 | 109/120 | 50/60 | 11/120 | 0/600 | pass |
| release_m | 0/120 | 0/120 | 0/120 | 0/60 | 67/120 | 600/600 | fail |
| release_t | 101/120 | 85/120 | 77/120 | 28/60 | 23/120 | 117/600 | fail |

## Hidden request

P and R measure preservation and repair conditional on the relevant start class. Numerators and denominators use weights in tenths. Low and high have producer probabilities 0.1 and 0.9. One masked answer per labeling is scored under both. Reversal requires the optimal answer to both rates under both labelings. The last column gives the difference in expected accuracy in points with a paired project bootstrap interval. A convenience frame provides no guarantee of population coverage.

| Wave | Raw P | Masked P | Raw R | Masked R | Reversal | Gain in points [95%] |
|---|---:|---:|---:|---:|---:|---:|
| pickrelease_m | 600/1200 | 600/1200 | 600/1200 | 600/1200 | 0/60 | +0.00 [+0.00, +0.00] |
| pickrelease_t | 651/1200 | 670/1200 | 541/1200 | 530/1200 | 0/60 | -0.33 [-2.33, +2.00] |
| release_m | 0/1200 | 0/1200 | 0/1200 | 0/1200 | 0/60 | +0.00 [+0.00, +0.00] |
| release_t | 615/1200 | 710/1200 | 252/1200 | 320/1200 | 0/60 | -6.79 [-11.58, -2.12] |

## Same installations, different reply format

The structured switch supplies an output grammar and maps a letter to a value. A gain means the switch alone passed the complete four-response criterion. The implicit criterion uses both rates under both labelings.

| Structured vs literal | Criterion | Gain | Loss | Both pass | Neither |
|---|---|---:|---:|---:|---:|
| pickdev_m | both_labels | 0 | 0 | 0 | 4 |
| pickdev_m | reversal | 0 | 0 | 0 | 4 |
| pickdev_t | both_labels | 2 | 0 | 0 | 2 |
| pickdev_t | reversal | 0 | 0 | 0 | 4 |
| pickrelease_m | both_labels | 0 | 0 | 0 | 60 |
| pickrelease_m | reversal | 0 | 0 | 0 | 60 |
| pickrelease_t | both_labels | 30 | 8 | 20 | 2 |
| pickrelease_t | reversal | 0 | 0 | 0 | 60 |

Always keeping scores 100% P and 0% R. Following the display scores 50% expected accuracy averaged equally across rates. Reading the cards and choosing the more likely mode scores 90%. An exact ticket parser with both literals known solves all direct orders by construction.

Development cases are synthetic. Letters exchange the positions of the two literals. A difference under relabeling can reflect either change. Prompt length, quantization and collection time also vary. Client time includes cold starts.

## Resources

| Wave | Local profile | Replies | Input tokens | Output tokens | Length stops | Client seconds |
|---|---|---:|---:|---:|---:|---:|
| dev_c | qwen2.5-coder:7b | 40 | 6022 | 80 | 0 | 48.254 |
| dev_g | granite4:micro | 40 | 6022 | 91 | 0 | 20.654 |
| dev_m | ministral-3:3b | 40 | 27014 | 491 | 0 | 45.915 |
| dev_t | qwen3:4b-instruct-2507-q4_K_M | 40 | 5182 | 186 | 0 | 29.441 |
| pickdev_m | ministral-3:3b | 40 | 27294 | 160 | 0 | 33.573 |
| pickdev_t | qwen3:4b-instruct-2507-q4_K_M | 40 | 5462 | 160 | 0 | 29.841 |
| pickrelease_m | ministral-3:3b | 600 | 429720 | 2400 | 0 | 507.488 |
| pickrelease_t | qwen3:4b-instruct-2507-q4_K_M | 600 | 100602 | 2430 | 0 | 526.798 |
| release_m | ministral-3:3b | 600 | 425520 | 6188 | 20 | 682.135 |
| release_t | qwen3:4b-instruct-2507-q4_K_M | 600 | 96402 | 2266 | 0 | 448.772 |
