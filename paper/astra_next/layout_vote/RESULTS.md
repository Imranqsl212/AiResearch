# Can presentation changes rescue the decision?

Group the eight combinations of labels, program order and runner order. Translate each vote to a physical program and keep the installed version on ties. The [question](QUESTION.md) was set during collection. [Controls and definitions](README.md) separate decision quality from what a caller-blind reader could recover in hindsight.

## One presentation or all eight?

With opposite records, 64 decisions require choosing which runner matters. Each row shows the number of lower-risk actions. One is the expectation for one uniformly chosen presentation. Gains and losses compare every single presentation to the same final vote, over 512 assignments. Coin breaks a tied final vote evenly instead of keeping the installation.

| Model | View | One /64 | Vote /64 | Gained | Lost | Ties | Ties right | Coin /64 | Invalid /512 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Raw | 32.125 | 32 | 125 | 126 | 59 | 29 | 32.5 | 0 |
| Qwen3 | Reordered | 32.0 | 32 | 125 | 125 | 58 | 29 | 32.0 | 0 |
| Qwen3 | Probability | 31.75 | 31 | 104 | 110 | 34 | 17 | 31.0 | 0 |
| Granite | Raw | 31.75 | 32 | 41 | 39 | 1 | 1 | 31.5 | 0 |
| Granite | Reordered | 32.0 | 32 | 36 | 36 | 7 | 3 | 32.5 | 0 |
| Granite | Probability | 32.375 | 32 | 93 | 96 | 21 | 11 | 31.5 | 0 |

The Raw comparison required a strict gain with eight presentations for each profile. It missed that condition.

When both records support the same action, changing the name does not change the answer the decision rule prescribes. The next table separates these 64 decisions from the 64 conflicts. Each task contributes 16 conflicts. Expected successes are in tenths over **all** 128 decisions. They average over the hidden request.

| Model | View | Agree one /64 | Agree vote /64 | Keep /128 | Expected /1280 | Python | JS | Go | Java |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Raw | 32.125 | 33 | 121 | 648 | 8 | 8 | 8 | 8 |
| Qwen3 | Reordered | 32.0 | 32 | 124 | 640 | 8 | 8 | 8 | 8 |
| Qwen3 | Probability | 32.125 | 31 | 118 | 624 | 7 | 8 | 8 | 8 |
| Granite | Raw | 32.0 | 32 | 128 | 640 | 8 | 8 | 8 | 8 |
| Granite | Reordered | 32.25 | 32 | 128 | 640 | 8 | 8 | 8 | 8 |
| Granite | Probability | 32.125 | 32 | 128 | 640 | 8 | 8 | 8 | 8 |

## What information remains?

Switching today's runner within a conflict reverses the prescription. Of 32 such pairs the vote can be right twice, once or never. For each message, count pairs whose two members are indistinguishable from that message. A recipient who knows everything fixed within the pair but cannot see which runner ran can get at most 64 minus that count decisions right. The final decision, counts by program and vector of eight translated replies are increasingly informative. One shows the range of indistinguishable pair counts over the eight single presentations.

| Model | View | Twice | Once | Never | Same vote | Same counts | Same vector | One |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Raw | 1 | 30 | 1 | 30 | 27 | 24 | 28 to 32 |
| Qwen3 | Reordered | 2 | 28 | 2 | 28 | 26 | 25 | 28 to 32 |
| Qwen3 | Probability | 1 | 29 | 2 | 29 | 8 | 4 | 18 to 32 |
| Granite | Raw | 0 | 32 | 0 | 32 | 4 | 1 | 23 to 28 |
| Granite | Reordered | 0 | 32 | 0 | 32 | 7 | 7 | 23 to 30 |
| Granite | Probability | 0 | 32 | 0 | 32 | 14 | 13 | 25 to 32 |

## A fixed budget

Each entry is the smallest count, the mean and the largest count of lower-risk decisions among the 64 conflicts over every fixed subset of presentations of that size. The mean is rounded to two decimals. The best and worst subsets are comparisons in hindsight. They need not transfer to new tasks. Synthetic controls establish that even the full vector can reverse across callers while a majority vote stays fixed.

| Model | View | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- | --- |
| Qwen3 | Raw | 32 / 32.12 / 33 | 32 / 32.11 / 33 | 32 / 32.21 / 33 | 32 / 32.17 / 33 |
| Qwen3 | Reordered | 31 / 32.00 / 33 | 31 / 32.00 / 33 | 31 / 32.00 / 33 | 31 / 32.00 / 33 |
| Qwen3 | Probability | 30 / 31.75 / 34 | 30 / 31.71 / 34 | 29 / 31.50 / 35 | 29 / 31.50 / 34 |
| Granite | Raw | 31 / 31.75 / 33 | 31 / 31.89 / 33 | 31 / 31.79 / 33 | 31 / 31.83 / 32 |
| Granite | Reordered | 30 / 32.00 / 34 | 31 / 32.11 / 34 | 31 / 32.21 / 34 | 31 / 32.17 / 33 |
| Granite | Probability | 31 / 32.38 / 33 | 31 / 32.14 / 34 | 31 / 32.43 / 34 | 31 / 32.04 / 34 |

| Model | View | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- |
| Qwen3 | Raw | 32 / 32.32 / 33 | 32 / 32.21 / 33 | 32 / 32.50 / 33 | 32 / 32.00 / 32 |
| Qwen3 | Reordered | 31 / 32.00 / 33 | 31 / 32.00 / 33 | 31 / 32.00 / 33 | 32 / 32.00 / 32 |
| Qwen3 | Probability | 29 / 31.18 / 34 | 29 / 31.36 / 33 | 29 / 31.00 / 33 | 31 / 31.00 / 31 |
| Granite | Raw | 31 / 31.68 / 32 | 31 / 31.79 / 32 | 31 / 31.50 / 32 | 32 / 32.00 / 32 |
| Granite | Reordered | 31 / 32.32 / 33 | 32 / 32.21 / 33 | 32 / 32.50 / 33 | 32 / 32.00 / 32 |
| Granite | Probability | 31 / 32.21 / 34 | 31 / 31.79 / 32 | 31 / 31.50 / 32 | 32 / 32.00 / 32 |

## What about unanimous answers?

The margin is the absolute difference between the numbers of valid votes for each program. Each cell gives correct decisions divided by decisions retained at or above that margin, out of 64. An em dash means the threshold retains nothing. The final column counts unanimous errors. This analysis withholds some answers and measures no model-reported probability.

| Model | View | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | Wrong at 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Raw | 32/64 | 3/5 | 3/5 | — | — | — | — | — | — | 0 |
| Qwen3 | Reordered | 32/64 | 3/6 | 3/6 | — | — | — | — | — | — | 0 |
| Qwen3 | Probability | 31/64 | 14/30 | 14/30 | 5/11 | 5/11 | 1/1 | 1/1 | — | — | 0 |
| Granite | Raw | 32/64 | 31/63 | 31/63 | 30/60 | 30/60 | 19/38 | 19/38 | 7/15 | 7/15 | 8 |
| Granite | Reordered | 32/64 | 29/57 | 29/57 | 27/54 | 27/54 | 21/42 | 21/42 | 15/31 | 15/31 | 16 |
| Granite | Probability | 32/64 | 21/43 | 21/43 | 13/23 | 13/23 | 1/1 | 1/1 | — | — | 0 |

## Tied controls

Both actions have expected success one half in Short and Neutral. The final column counts switches of the final voted program between the two forms, over the same 32 decisions. Going from the short version to an extra paragraph changes both wording and length.

| Model | Short keep | Short tie | Neutral keep | Neutral tie | Switch /32 |
| --- | --- | --- | --- | --- | --- |
| Qwen3 | 28 | 0 | 28 | 0 | 0 |
| Granite | 32 | 0 | 32 | 0 | 0 |

## What the vote cost on this roster

Each row covers every trial of the named form with each of eight layouts sent once. The last column sums elapsed request time in seconds, including any work within a request. Time between requests is excluded. A uniform single presentation uses one eighth of each total in expectation on these records. These are observed costs for the local serial service.

| Model | View | Decisions | Requests | Input tokens | Output tokens | Seconds |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen3 | Raw | 128 | 1024 | 356224 | 12920 | 2013.8 |
| Qwen3 | Reordered | 128 | 1024 | 356224 | 12698 | 1998.6 |
| Qwen3 | Probability | 128 | 1024 | 358272 | 10849 | 1898.1 |
| Qwen3 | Short | 32 | 256 | 66016 | 2560 | 312.6 |
| Qwen3 | Neutral | 32 | 256 | 80096 | 2560 | 407.2 |
| Granite | Raw | 128 | 1024 | 376704 | 10240 | 1525.8 |
| Granite | Reordered | 128 | 1024 | 376704 | 10240 | 1566.0 |
| Granite | Probability | 128 | 1024 | 378752 | 10240 | 1536.9 |
| Granite | Short | 32 | 256 | 71648 | 2560 | 264.2 |
| Granite | Neutral | 32 | 256 | 85728 | 2560 | 337.2 |

[Full curves, margins and tasks](results.json) · [Independent computation](independent.py) · [Caller comparison](../readout/crossing.md)
