# Does a correct count answer the wrong question?

The [trigger](../forecast_value/ORIENTATION.md) is a descriptive reanalysis of 800 earlier forecasts. The [four-prompt test](PROTOCOL.md) uses new messages. Each names the producer and includes a complete truthful record. It varies the name of the target by one letter and expresses the same evidence either as agreements or as mismatches. The four cells ask whether the answer stays fixed under the right changes.

The [preflight](preflight.json) checks both rosters and all 47 earlier plans. Each profile sees the same set of 640 distinct texts in its own order. None is identical to an earlier plan. Projects, layouts and card histories are reused. The [pins](rosters.sha256) commit to both lists. No model is required for these checks.

~~~sh
python3 -B -S -m paper.astra_next.dual_tally.usage --plans
python3 -I -B -S paper/astra_next/dual_audit/verify.py --plans
python3 -B -S -m unittest -q paper.astra_next.dual_tally.test_score paper.astra_next.dual_tally.test_design paper.astra_next.dual_audit.test_verify
~~~

## Scoring

The row called `all` covers 160 quartets, 320 target changes, 320 equivalent rewrites and 640 individual reports. Each project has 16 quartets. Each rate has 40. A quartet earns `printed` or `correct` only if every report in it matches that rule. The two signatures have no possible intersection. `constant` counts one report repeated across all four prompts. `both_sums` requires both A/B pairs to add to ten. `both_stable` requires both A and B reports to survive a change of the summary. Equality with the printed digit need not imply a copying mechanism.

`Brier100` is a sum over valid reports in hundredths. Divide by 100 times the number of valid reports. The `aligned` and `opposed` counters each have 320 assigned slots. The four squared contrast totals (`offset`, `target`, `digit`, `joint`) are in units of 1/1,600 per fully valid quartet. Their sum divided by 1,600 times the complete quartet count is mean squared excess over the known conditional law on those quartets. `pooled` includes the irreducible loss. Pooling averages the reports for one target and the complements of those for the other. It requires no knowledge of which program ran. The benchmark needs no model once the law, the producer and the count are supplied.

After [settlement](../disposition/series.md), the first command below checks whether the rosters ran. Initial production uses `--write` once for settlement, and then once for scoring only if both rosters sealed. For an incomplete schedule the verified ledger gives separate [bounds](bounds.py). Only complete studies can use the last two commands.

~~~sh
python3 -B -S -m paper.astra_next.dual_tally.usage
python3 -B -S -m paper.astra_next.dual_tally.score
python3 -I -B -S paper/astra_next/dual_audit/verify.py --sealed
~~~
