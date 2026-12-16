# When a change of name must work both ways

In each [conflict quartet](QUESTION.md) the runners' records point to different programs. After swapping which runner is more reliable, a correct system must reverse the effect of the name. A fixed preference can earn a positive net change with no complete quartet. That [constructed example](README.md) is a control.

## Opposite changes within a layout

The endpoint here is the number of correct quartets in Raw. An opposite quartet gets all four decisions wrong. Both patterns rule out a deterministic threshold on an arbitrary score for the two logs plus a fixed shift between callers in that layout. The last column requires all four agreement cases as well. The ranges allow arbitrary completion of invalid choices.

| Model | View | Net /256 | Correct /128 | Possible | Opposite /128 | Possible | All eight /128 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Raw | 1 | 0 | 0 | 0 | 0 | 0 |
| Qwen3 | Reordered | 0 | 0 | 0 | 0 | 0 | 0 |
| Qwen3 | Probability | -2 | 2 | 2 | 3 | 3 | 0 |
| Granite | Raw | -2 | 0 | 0 | 0 | 0 | 0 |
| Granite | Reordered | 0 | 0 | 0 | 0 | 0 | 0 |
| Granite | Probability | 3 | 0 | 0 | 0 | 0 | 0 |

Each task supplies 32 quartets per view. The entries count correct quartets.

| Model | View | Python | JS | Go | Java |
| --- | --- | --- | --- | --- | --- |
| Qwen3 | Raw | 0 | 0 | 0 | 0 |
| Qwen3 | Reordered | 0 | 0 | 0 | 0 |
| Qwen3 | Probability | 0 | 0 | 0 | 2 |
| Granite | Raw | 0 | 0 | 0 | 0 |
| Granite | Reordered | 0 | 0 | 0 | 0 |
| Granite | Probability | 0 | 0 | 0 | 0 |

The additional prediction required more correct quartets with Probability than with Raw in each profile. These are paired transitions from Raw over 128 quartets apiece.

| Model | To | Neither | Gain | Loss | Both | Net |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Reordered | 128 | 0 | 0 | 0 | 0 |
| Qwen3 | Probability | 126 | 2 | 0 | 0 | 2 |
| Granite | Reordered | 128 | 0 | 0 | 0 | 0 |
| Granite | Probability | 128 | 0 | 0 | 0 | 0 |

The joint prediction failed. It required a strict increase in both profiles.

## One shift across all layouts

Order the 256 conflict pairs from Iris to Opal. Code one as inversion, the second physical program or letter B. Each cell gives upward changes, downward changes and minimum edits to fit a single caller shift across all pairs. The final entry can be a range if there are invalid responses. See the [fixed-shift argument](SCOPE.md).

| Model | View | Invert | Second program | Letter B |
| --- | --- | --- | --- | --- |
| Qwen3 | Raw | 5 / 6 / 5 | 5 / 6 / 5 | 0 / 11 / 0 |
| Qwen3 | Reordered | 4 / 4 / 4 | 7 / 1 / 1 | 4 / 4 / 4 |
| Qwen3 | Probability | 25 / 23 / 23 | 21 / 27 / 21 | 32 / 16 / 16 |
| Granite | Raw | 28 / 28 / 28 | 26 / 30 / 26 | 56 / 0 / 0 |
| Granite | Reordered | 20 / 22 / 20 | 21 / 21 / 21 | 5 / 37 / 5 |
| Granite | Probability | 13 / 16 / 13 | 14 / 15 / 14 | 28 / 1 / 1 |

## What fits the response tables?

Change the output coding as more factors vary within a group. The target is parity in each coding. This table counts **individual decisions to change** to allow a deterministic threshold of interaction degree at most the column number, using different coefficients in every group. The last column permits an arbitrary rule that ignores at least one varied factor, chosen separately for each group. The denominator is always 512 decisions. The range is over completions, independently for each column. These fits concern the recorded decisions. [The target limits](README.md) answer a different question.

### Invert, 128 groups of four

| Model | View | Correct groups | Opposite groups | 0 | 1 | 2 | Omit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Raw | 0 | 0 | 11 | 0 | 0 | 11 |
| Qwen3 | Reordered | 0 | 0 | 8 | 0 | 0 | 8 |
| Qwen3 | Probability | 2 | 3 | 146 | 5 | 0 | 48 |
| Granite | Raw | 0 | 0 | 58 | 0 | 0 | 20 |
| Granite | Reordered | 0 | 0 | 72 | 0 | 0 | 42 |
| Granite | Probability | 0 | 0 | 71 | 0 | 0 | 29 |

### Second program, 64 groups of eight

| Model | View | Correct groups | Opposite groups | 0 | 1 | 2 | 3 | Omit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Raw | 0 | 0 | 11 | 0 | 0 | 0 | 1 |
| Qwen3 | Reordered | 0 | 0 | 8 | 0 | 0 | 0 | 4 |
| Qwen3 | Probability | 0 | 0 | 146 | 5 | 0 | 0 | 8 |
| Granite | Raw | 0 | 0 | 58 | 0 | 0 | 0 | 6 |
| Granite | Reordered | 0 | 0 | 72 | 0 | 0 | 0 | 8 |
| Granite | Probability | 0 | 0 | 71 | 0 | 0 | 0 | 9 |

### Letter B, 32 groups of sixteen

| Model | View | Correct groups | Opposite groups | 0 | 1 | 2 | 3 | 4 | Omit |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Raw | 0 | 0 | 11 | 0 | 0 | 0 | 0 | 1 |
| Qwen3 | Reordered | 0 | 0 | 8 | 0 | 0 | 0 | 0 | 4 |
| Qwen3 | Probability | 0 | 0 | 156 | 14 | 0 | 0 | 0 | 8 |
| Granite | Raw | 0 | 0 | 176 | 0 | 0 | 0 | 0 | 6 |
| Granite | Reordered | 0 | 0 | 200 | 1 | 0 | 0 | 0 | 8 |
| Granite | Probability | 0 | 0 | 79 | 0 | 0 | 0 | 0 | 9 |

The same 512 responses enter all three partitions. A perfect or fully reversed group requires the highest degree for that coding. A single changed response removes this particular obstruction. These are finite deterministic fits. Stochastic responses, other instructions and functions of the prompt outside the varied bits are not tested.

[Every fit and distribution](results.json) · [Independent reader](../caller_check/verify.py) · [Main caller contrast](../readout/crossing.md)
