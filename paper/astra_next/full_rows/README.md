# Complete C35 execution histories

The [protocol](PROTOCOL.md) tests two fitted rules on 360 previously unplanned messages per profile. Each comparison uses one fixed context. The [preflight](preflight.json) describes the inputs and predictions before any new answers. It contains no measured outcomes.

| Profile | New primary rows | Simple vs constant disagreements | Shared tree vs constant | Simple vs shared tree |
|---|---:|---:|---:|---:|
| Granite | 360 | 20 | 60 | 40 |
| Qwen3 | 360 | 8 | 22 | 30 |

A rule can predict almost all answers while failing to improve on a constant. The paired difference measures whether the rule gets more of the exceptions right than wrong. Exact extension also requires getting every other row right.

## Offline reproduction

Run from the repository root with Python 3.11 or later. These commands use only past **plans**, local source files and synthetic replies. They neither freeze a roster nor start a service.

~~~sh
python3 -B -S -m paper.astra_next.full_rows.design --preflight
python3 -B -S -m unittest paper.astra_next.full_rows.test_rows
~~~

After registration, verify the [two frozen plans](design.py) against a fresh reconstruction.

~~~sh
python3 -B -S -m paper.astra_next.full_rows.design
~~~

The [launch gate](run.py) validates the previous ledger and enforces a single serial prefix. Only an explicit external controller can start collection. The ordinary replay commands never dispatch a model request.

## After closure

When both schedules are complete, the initial scorer writes a new `results.json.gz` once with `--write`. Replay the result with the command below. It requires both seals and rechecks the registered order and time window.

~~~sh
python3 -B -S -m paper.astra_next.full_rows.score
~~~

Start with `profiles.g.primary` and `profiles.t.primary`. The `simple`, `constant` and `shared` values are exact letter matches out of 360. A positive `simple_minus_constant.net` favors the fitted trigger. The `agreement` tables give secondary predictions. The `curves`, `complements`, `equal_mask`, `equal_q_B` and `by_position` tables use both 1,024-row views. Each view includes the common rank-5 reply. The `physical` and `usage.total` tables count 2,047 calls once. The `repeats` table distinguishes response drift on the original 60 prompts from the seven other duplicated messages and all prior occurrences.

For partial delivery, [score.bounds](score.py) takes a validated profile roster of 2,047 ordered pairs of plan row and terminal receipt, padded with `None` for each missing receipt. Apply it only after disposition. A known invalid response is a failure for both predictors. A missing response can change their difference only where their predictions disagree. Withhold the complete results file when either profile is incomplete.

### What a monotonicity certificate proves

Give each of the 1,024 binary masks its integer index, most significant bit first. Two valid observations conflict if the smaller mask contains only matches present in the larger mask and their answers are B and A respectively. Any nondecreasing table must change at least one of those answers. Disjoint conflicts require separate changes. Invalid answers cannot be retained and are excluded from the pairs.

[shape.py](shape.py) matches conflicting B and A observations, rerouting earlier assignments if an augmenting path is found. Start at unmatched B observations, repeatedly visit conflicting A observations and their matched B partners, then mark every superset of a visited B as B. Everything else becomes A. The resulting table is increasing by construction. The number of changes equals the disjoint-pair lower bound plus the invalid count.

[verify_shape.py](verify_shape.py) parses the orders, checks every disjoint inversion and counts changed answers. It verifies monotonicity directly on all 5,120 one-bit edges. The upper and lower bounds certify each optimum even if the optimizer itself is distrusted. A separate provenance audit checks the journals and registration. The synthetic tests exhaust all 6,561 observations in {A, B, invalid} on three positions, comparing each to all 20 increasing functions.

[usage.py](usage.py) verifies the preceding 39-roster account, seals and launch order before adding usage. It records the primary intervals on a partial delivery. Only after settlement with both seals, write the initial shape certificate once with `--write` and replay as follows.

~~~sh
python3 -B -S -m paper.astra_next.full_rows.usage --plans
python3 -B -S -m paper.astra_next.full_rows.shape
python3 -I -B -S paper/astra_next/full_rows/verify_shape.py
python3 -B -S -m paper.astra_next.full_rows.usage
~~~
