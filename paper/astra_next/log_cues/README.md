# The first letter predicts a reply. Does it predict the client's program?

After seeing the [two-runner results](../readout/crossing.md), we noticed that reordering records flipped the physical choice in **972/1,024** Qwen3 pairs. Every pair has the same task, programs, labels, history counts, current runner, display, length in bytes and reported input token count. Only the order of each runner's ten cards changes. Both histories are printed in both requests. No policy decision should reverse.

We looked at every signed single-position rule on these same answers. Read one of the 40 printed log letters, then return that letter or its complement. Order by the **displayed** runner, then requested row before executed row, then left to right. The rules ignore the programs, current runner and output. This search and all numbers here are **post hoc**.

## Choices predicted out of 1,024 per row

| Profile | Presentation | First request | First execution | Last execution of last runner | Model chose lower risk | Each rule chose lower risk |
|---|---|---:|---:|---:|---:|---:|
| Qwen3 | Raw | 980 | 980 | 44 | 514 | 512 |
| Qwen3 | Reordered | 1,016 | 504 | 512 | 512 | 512 |
| Qwen3 | With rates | 729 | 729 | 295 | 511 | 512 |
| Granite | Raw | 664 | 664 | 360 | 510 | 512 |
| Granite | Reordered | 508 | 628 | 508 | 514 | 512 |
| Granite | With rates | 630 | 630 | 394 | 516 | 512 |

Why exactly 512? Flip the assignment of letters to the two programs. All 40 letters remain literal. The lower-risk **letter** flips and the one-position answer stays fixed. Each such pair contributes exactly one hit. This argument covers any deterministic function of the literal log rows alone, and randomization in expectation. It says nothing about a function that is also given the label map.

## Same cards, opposite first requests

Each of the 1,024 Raw and Reordered pairs has opposite initial requests in the first displayed log. There were no invalid answers. With only two choices, switching is equivalent to agreeing with that initial letter on both prompts **or** disagreeing on both.

| Profile | Agreed twice | Disagreed twice | Once | Changed choice | Equal input tokens |
|---|---:|---:|---:|---:|---:|
| Qwen3 | 972 | 0 | 52 | 972 | 1,024 |
| Granite | 185 | 37 | 802 | 222 | 1,024 |

For Qwen3 the first request predicts 1,996/2,048 letters in these two presentations. Among the 52 exceptions, 27 improve the choice and 25 worsen it. Qwen3 achieves 1,026/2,048 lower-risk choices overall. When the probabilities are supplied, the same cue predicts only 729/1,024 letters. For Granite the best individual cue on Raw and Reordered combined is the first **executed** letter (1,292/2,048). Keeping the installation predicts more Granite answers (1,770/2,048). Compare both to the same 1,024/2,048 policy baseline.

## Why no single cue is identified

In Raw, 20 of the 80 rules tie for the highest Qwen3 agreement. Twenty do so in Reordered. Across the two together, exactly eight rules produce the very same predictions. Every one uses a requested letter.

| Printed log | Copy these columns, one at a time | Invert one of these |
|---|---|---|
| First | 1, 2 | 6, 8 |
| Second | 6, 8 | 1, 2 |

For example, copying the first request of the first runner and inverting the second request of the last runner never disagree in these data. These are statements about outputs. They cannot identify how a model produced them. A stronger comparison would vary the first request while leaving executions alone, reverse that intervention and move the unusual card without changing the first request.

## Recompute

~~~sh
python3 -B -S -m paper.astra_next.log_cues.study
python3 -I -B -S paper/astra_next/log_cues/independent.py
~~~

The [first reader](study.py) rebuilds the frozen logs. The [second](independent.py) parses the actual printed letters, resolves the producer from the visible examples and checks digests. The first command compares both outputs and verifies the [full table](results.json), including each cue and inverse, ties, per-task results, the first runner's relevance and its match count.
