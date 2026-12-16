# Does the source name matter when the logs disagree?

The [same four tasks](../crossed/PROTOCOL.md) now have every combination of label assignment, program order, runner order and today's runner. The log of each source agrees with either one or nine of ten requests. The displayed result stays truthful. With equal priors the lower-risk action is to invert the producer at one match and follow it at nine.

## Changing only the name

In a conflict, switch the name from the less reliable runner to the more reliable one. Forward counts a change from inverting to following. Reverse counts the opposite. The main diagnostic is **(Forward − Reverse) / 256 in Raw**. Pairs with an invalid answer contribute zero to that numerator. The range allows every invalid answer to take either value. Each control pair has equally reliable runners. A switch there moves away from the same physical program even though the prescription stays fixed.

| Model | Evidence | Forward | Reverse | Invalid pairs | Net | Possible net | Control switches /256 | Control invalid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Raw | 6 | 5 | 0 | 1 | 1 | 19 | 0 |
| Qwen3 | Reordered | 4 | 4 | 0 | 0 | 0 | 0 | 0 |
| Qwen3 | Probability | 23 | 25 | 0 | -2 | -2 | 29 | 0 |
| Granite | Raw | 27 | 29 | 0 | -2 | -2 | 48 | 0 |
| Granite | Reordered | 21 | 21 | 0 | 0 | 0 | 40 | 0 |
| Granite | Probability | 16 | 13 | 0 | 3 | 3 | 55 | 0 |

Raw lists requests and executions. Reordered moves whole records, preserving counts. Probability replaces two question marks in Raw with the true match counts.

## What changed in the chosen program?

All and Perfect count correct individual decisions and complete eight-decision layouts, respectively. A layout fixes task, producer, start, labels and both orders. Its eight decisions cover both caller names and four histories. Follow and Keep are actions. Expected counts are tenths of satisfied requests integrated over the hidden requirement. An invalid choice counts as incorrect and gets zero expected credit.

| Model | View | All /1024 | Conflict /512 | Agree /512 | Keep | Follow | Invalid | Perfect /128 | Expected /10240 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Raw | 514 | 257 | 257 | 516 | 514 | 0 | 0 | 5136 |
| Qwen3 | Reordered | 512 | 256 | 256 | 510 | 512 | 0 | 0 | 5120 |
| Qwen3 | Probability | 511 | 254 | 257 | 571 | 511 | 0 | 0 | 5112 |
| Granite | Raw | 510 | 254 | 256 | 872 | 512 | 0 | 0 | 5104 |
| Granite | Reordered | 514 | 256 | 258 | 898 | 510 | 0 | 0 | 5136 |
| Granite | Probability | 516 | 259 | 257 | 762 | 514 | 0 | 0 | 5152 |

A rule acting on Iris alone can get every agreement correct and one decision in each conflict pair correct, or 768/1,024. When all choices are valid, the conflict total is 256 plus the net above. The total over all 1,024 decisions is 512 plus the net movement on the active log. These identities reuse the same decisions.

## Swapping individual fields

Active and Other are net changes in following when the corresponding log goes from one to nine, each over 512 pairs. Their difference equals twice the net caller movement when all decisions are valid. The three remaining interventions reverse the assignment of programs to letters, the display order of programs or the order of runner names and logs. Report switches between physical programs over pairs, with invalid pairs in parentheses.

| Model | View | Active /512 | Other /512 | Labels /512 | Code /512 | Logs /512 |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Raw | 2 | 0 | 486 (0) | 24 (0) | 468 (0) |
| Qwen3 | Reordered | 0 | 0 | 504 (0) | 8 (0) | 504 (0) |
| Qwen3 | Probability | -1 | 3 | 407 (0) | 75 (0) | 279 (0) |
| Granite | Raw | -2 | 2 | 152 (0) | 50 (0) | 152 (0) |
| Granite | Reordered | 2 | 2 | 126 (0) | 38 (0) | 82 (0) |
| Granite | Probability | 4 | -2 | 262 (0) | 36 (0) | 144 (0) |

## Reordering, stating the probability and removing information

For each of the first two comparisons the baseline is Raw and the pair count is 1,024. Gains and losses concern minimum-risk decisions. For the last, replace no log at all with 250 bytes of neutral text in 256 pairs. Both options have equal risk so there is no directional score. Equal token counts refer to the model's reported input length.

| Model | Change | Pairs | Switches (invalid) | Equal tokens | Gain | Loss |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Reorder | 1024 | 972 (0) | 1024 | 485 | 487 |
| Qwen3 | State probability | 1024 | 271 (0) | 0 | 134 | 137 |
| Qwen3 | Short to Neutral | 256 | 30 (0) | 0 | — | — |
| Granite | Reorder | 1024 | 222 (0) | 1024 | 113 | 109 |
| Granite | State probability | 1024 | 176 (0) | 0 | 91 | 85 |
| Granite | Short to Neutral | 256 | 15 (0) | 0 | — | — |

| Model | Control | Keep /256 | Follow /256 | Invalid | Expected /2560 | Name /128 | Labels /128 | Code /128 | Names order /128 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Short | 201 | 133 | 0 | 1280 | 15 (0) | 39 (0) | 41 (0) | 15 (0) |
| Qwen3 | Neutral | 185 | 133 | 0 | 1280 | 11 (0) | 57 (0) | 55 (0) | 11 (0) |
| Granite | Short | 236 | 126 | 0 | 1280 | 8 (0) | 20 (0) | 20 (0) | 6 (0) |
| Granite | Neutral | 241 | 129 | 0 | 1280 | 11 (0) | 15 (0) | 15 (0) | 11 (0) |

Changing the source name preserves byte length. Neutral matches the length of Raw in bytes, whereas Short removes the entire attachment. Their difference includes content and tokenization. No pure length effect is identified.

## Which decisions required a change?

Each task contributes 256 scored decisions to a view. Following would preserve the start on 512 trials and change it on 512. Entries count lower-risk actions. In the last column the least and most favorable omissions each retain 768 trials. The four languages denote individual tasks.

| Model | View | Python | JS | Go | Java | Keep /512 | Switch /512 | Omit one |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Raw | 130 | 127 | 128 | 129 | 259 | 255 | 384 to 387 |
| Qwen3 | Reordered | 127 | 129 | 128 | 128 | 255 | 257 | 383 to 385 |
| Qwen3 | Probability | 127 | 127 | 126 | 131 | 263 | 248 | 380 to 385 |
| Granite | Raw | 128 | 128 | 128 | 126 | 240 | 270 | 382 to 384 |
| Granite | Reordered | 125 | 129 | 130 | 130 | 244 | 270 | 384 to 389 |
| Granite | Probability | 130 | 128 | 132 | 126 | 244 | 272 | 384 to 390 |

The pilot reuses four familiar programs and fixed log patterns. Some rules can solve these specific contrasts using few positions. Counts describe the observed decisions, with no inference to a population of tasks.

[Score records](../crossed/results.json) · [Independent recount](../recount_other/README.md) · [Reversing both ways](../caller_test/RESULTS.md) · [Voting on eight layouts](../layout_vote/RESULTS.md)
