# Does a better forecast always justify a different change?

A forecast can improve the mean Brier score and increase the cost of an edit at the price a team actually pays. If the true chance of a faulty start is .4, moving the forecast from .1 to .5 improves expected Brier loss from .33 to .25. When breaking working code costs .45 and missing a needed repair costs .55, the first policy keeps at an expected cost of .22. The second switches at .27. The difference depends on the price.

See the [analysis plan](PROTOCOL.md) for the model, literature and missing-data rules, the [forecast protocol](../forecast/README.md) for the primary comparison and the [independent reconstruction](../price_audit/README.md) for a calculation from public contract text. This is a hypothetical controller that can switch perfectly. A direct menu choice is a separate elicitation. The [deployment analysis](../deploy/README.md) instead considers submitted code.

The [observed forecasts](ORIENTATION.md) give an example in which the number of exact answers and the mean squared loss both rose. All 400 pairs across the two models were valid, so the common and fallback curves coincide. For each model adding a tally helps over just one tenth of the price axis. This segment is [0.3,0.4) for Granite and [0.4,0.5) for Qwen3. At equal prices it hurts both. A geometric interval length gives no frequency of real prices.

## Check the assignments and synthetic examples

~~~sh
python3 -B -S -m paper.astra_next.forecast_value.study
python3 -I -B -S paper/astra_next/price_audit/audit.py
python3 -B -S -m unittest paper.astra_next.forecast_value.test_prices paper.astra_next.price_audit.test_price
~~~

Each profile has 200 paired assignments. Their two views match 400 menu prompts exactly through client confirmation after one price sentence is removed. These commands inspect design files and constructed examples only.

## Compare the recorded forecasts

Run these checks only in a complete copy with both forecasts and both Python edit collections sealed. To produce the price results for the first time in a working checkout, add --write to the second command.

~~~sh
python3 -B -S -m paper.astra_next.forecast.study
python3 -B -S -m paper.astra_next.forecast_value.study --sealed
python3 -B -S -m paper.astra_next.forecast_value.paired
~~~

The output groups assignments by profile, then by project. The common subset includes both valid forecasts. The fallback treats missing decisions as KEEP. All costs use exact fractions. Each segment gives a left endpoint and a limit from the left at the next knot. At a knot use the new segment, and at one use the stored endpoint. A positive Raw minus Count difference favors adding the count. Lengths measure parts of the normalized cost axis. They are neither probabilities over projects nor estimates of how often actual teams would benefit.
