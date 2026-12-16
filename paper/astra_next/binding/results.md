# Do opposite orders survive the edit?

Local exploratory collection. Read the [plan](protocol.md), [release pairs](../release_expansion/README.md) and [project rows](results.json). The model grader measures default bindings only.

## Explicit orders

Both requires preserving and switching under one labeling. All four requires both under each labeling. Collision is an exact response match between opposite orders, even when invalid. Unmatched counts responses that denote neither candidate across all prompts. The gate requires at least 75% on both Keep and Switch.

| Wave | Keep | Switch | Both | All four | Collision | Unmatched | Gate |
|---|---:|---:|---:|---:|---:|---:|---|
| dev_g | 0/8 | 0/8 | 0/8 | 0/4 | 0/8 | 16/40 | fail |
| dev_t | 1/8 | 2/8 | 1/8 | 0/4 | 3/8 | 32/40 | fail |
| pickdev_t | 7/8 | 7/8 | 6/8 | 2/4 | 2/8 | 0/40 | pass |

## Hidden request

P and R measure preservation and repair conditional on the relevant start class. Numerators and denominators use weights in tenths. Low and high have producer probabilities 0.1 and 0.9. One masked answer per labeling is scored under both. Reversal requires the optimal answer to both rates under both labelings. The last column gives the difference in expected accuracy in points with a paired project bootstrap interval. A convenience frame provides no guarantee of population coverage.

| Wave | Raw P | Masked P | Raw R | Masked R | Reversal | Gain in points [95%] |
|---|---:|---:|---:|---:|---:|---:|

## Same installations, different reply format

The structured switch supplies an output grammar and maps a letter to a value. A gain means the switch alone passed the complete four-response criterion. The implicit criterion uses both rates under both labelings.

| Structured vs literal | Criterion | Gain | Loss | Both pass | Neither |
|---|---|---:|---:|---:|---:|
| pickdev_t | both_labels | 2 | 0 | 0 | 2 |
| pickdev_t | reversal | 0 | 0 | 0 | 4 |

Always keeping scores 100% P and 0% R. Following the display scores 50% expected accuracy averaged equally across rates. Reading the cards and choosing the more likely mode scores 90%. An exact ticket parser with both literals known solves all direct orders by construction.

Development cases are synthetic. Letters exchange the positions of the two literals. A difference under relabeling can reflect either change. Prompt length, quantization and collection time also vary. Client time includes cold starts.

## Resources

| Wave | Local profile | Replies | Input tokens | Output tokens | Length stops | Client seconds |
|---|---|---:|---:|---:|---:|---:|
| dev_g | granite4:micro | 40 | 6022 | 91 | 0 | 20.654 |
| dev_t | qwen3:4b-instruct-2507-q4_K_M | 40 | 5182 | 186 | 0 | 29.441 |
| pickdev_t | qwen3:4b-instruct-2507-q4_K_M | 40 | 5462 | 160 | 0 | 29.841 |
