# Run one adaptive history test offline

Choose a maximum number of positions a decision tree may read **on each row**. The export uses the fewest distinct histories that force the largest possible error at that depth, subject to your weighting constraints. The prompts show the **entire log**. The depth limit applies only to the comparison rule.

Run from the repository root with Python 3.11+ and the standard library. The demo makes no model calls and reads no study responses.

~~~sh
work="$(mktemp -d)"
python3 -B -S -m paper.astra_next.depth_lab export 5 "$work/demo" --balanced --task C07 --start 1 --producer 0
python3 -B -S -m paper.astra_next.depth_lab demo "$work/demo"
python3 -B -S -m paper.astra_next.depth_lab score "$work/demo"
~~~

The toy keeps the installed program. It matches the policy on **154 of 308** distinct prompts. Under the specified weights that is **210 of 420** against an exact adaptive ceiling of **310 of 420**. The 112 histories shared by the two mixture components count twice in the score. Each gets one prompt.

For a shorter test of whether **any** error is unavoidable, use the [one-error option](compact.md). To see how four adaptive reads beat every fixed projection onto seven positions, run python3 -B -S -m paper.astra_next.depth_lab explain-fixed 7 or [try a fixed-position export](fixed.md). Its scores answer a different question from the table below.

## Choose a block

Use `export DEPTH DIRECTORY` with depth 1–8 and a fresh directory. Add `--balanced` for equal **probability mass** on four and six agreements, `--equal` for equal weight per prompt, or both. Without either flag the design minimizes the number of prompts without these restrictions.

| Depth | Any | Equal | Balanced | Both | Best tree agreement |
|---:|---:|---:|---:|---:|---:|
| 1 | 4 | 5 | 5 | 10 | 3/5 |
| 2 | 8 | 10 | 8 | 10 | 3/5 |
| 3 | 30 | 30 | 30 | 30 | 2/3 |
| 4 | 60 | 60 | 60 | 60 | 2/3 |
| 5 | 210 | 210 | 308 | 420 | 31/42 |
| 6 | 420 | 420 | 420 | 420 | 31/42 |
| 7 | 210 | 210 | 308 | 420 | 5/6 |
| 8 | 420 | 420 | 420 | 420 | 5/6 |

Select one of the 16 [primary panel](../PANEL.md) contexts with `--task` (totals, C07, C35 or C50), `--start` and `--producer` (program indices 0 or 1 before relabeling). Defaults are totals, 0, 0. Only the active runner's executed letters change within a block. At depth four the public requests reproduce that context's original 60 choices byte for byte up to order.

## Collect new answers

Export a fresh block and call `collect(directory, model_revision, predict)` from [depth_lab.study](study.py). The [lab callback](../lab/README.md) takes `(prompt, schema, options)` and returns `(raw_text, finish)`. Give each request one fresh turn with no feedback. Keep the content hash, order, manifest and model name outside the predictor. Weights and labels stay with the scorer.

For another runtime, read `requests.jsonl` and return one UTF-8 object per line of `responses.jsonl` in any order. Use the exact request ID, a raw response string such as `"{\"answer\":\"A\"}"`, and a finish of `stop` or `length` under the keys `id`, `response` and `finish`. Run `python3 -B -S -m paper.astra_next.depth_lab seal DIRECTORY --model NAME-REVISION`, then `score DIRECTORY`. Python collection seals automatically. Keep the printed receipt hash separately. Checksums detect changes but cannot authenticate a predictor.

Duplicate or foreign IDs and malformed envelopes fail validation. An interrupted collection keeps its unsealed prefix. To score an incomplete file explicitly, add `--allow-missing` to `seal`. Missing answers, invalid JSON choices and length finishes earn zero credit and retain their full denominator.

## Interpret the score

Compare `scores.weighted.policy_matches` to `design.adaptive_ceiling_mass`. Their signed difference is `scores.weighted.excess_matches`. The policy follows the producer at six agreements and inverts at four. Its expected correctness on the hidden request is 60%. Divide `expected_correct_tenths` by `total_tenths` in the weighted section for the submitted policy's expectation. No hidden target is sampled.

The tree may know the schedule and choose each position using prior answers. It receives no row identifier or other clues about unread positions. A randomized tree has the same bound in expectation. A single observed score gives no significance test and **cannot establish how many bits a neural model reads**. A global pattern or lookup can also match the policy.

The [small](../first_two/README.md), [three-, four- and eight-read](../identification/README.md), [five- and six-read](../depth/README.md) and [seven-read](../seven/README.md) analyses give the support proofs. The first command below checks the ceilings by exact tree optimization and prints the table as JSON, also available through [design.table()](design.py). The tests cross-check a second solver, prompt bytes and synthetic scores.

~~~sh
python3 -B -S -m paper.astra_next.depth_lab table
python3 -B -S -m unittest paper.astra_next.depth_lab.test_depth_lab
~~~
