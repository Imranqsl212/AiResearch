# When 102 more exact forecasts increase the average error

The [original question](../forecast/README.md) asks for the probability of requiring **mode A**. The active runner matches the requested mode on n of ten cards. The answer is n tenths if A ran and 10−n tenths if B ran. The two views show the same public code and execution log. Count also prints n. A cost of one for an erroneous contract is separate from the probability score here.

## Results on the specified endpoint

Every numerical report was valid. There are 200 situations per view, 20 per project. The expected binary Brier loss is the mean of p(1−p)+(f−p)², with the true probability p and the forecast f between zero and one. Lower is better. The expected change is Count minus Raw. Both signs oppose the prediction. Always reporting one half gives 0.25. The known law gives 0.182.

| Profile | Raw | Count | Change | Exact Raw | Exact Count | Better | Worse | Equal loss |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Qwen3 | 0.25945 | 0.26145 | +0.00200 | 41 | 40 | 7 | 11 | 182 |
| Granite | 0.27100 | 0.31705 | +0.04605 | 19 | 121 | 113 | 68 | 19 |

For Granite the 113 gains total 10.20, while 68 losses total 19.41. The difference of 9.21 divided by 200 gives 0.04605. The higher average loss occurs in all ten projects. Any positive weighting of projects preserves that sign. For Qwen3 five projects worsen, four tie and one improves. Qwen3 returned six in 191 of 200 Raw situations and 185 of 200 Count situations. Granite's 9-in-10 bin in Count contains 40 reports. Its expected number of A requests is 20, and 20 were realized in the single simulated draw.

## What number is being repeated?

This section is retrospective. The two original questions and their grading are unchanged.

In Count, Granite returned the active match tally in 198 of 200 situations. It answered correctly on all 100 displays from A. It also answered correctly on all 20 displays from B with five matches. Away from those ties it answered correctly on just one of 80 B displays. For Qwen3 the tally matched 40 of 200 reports, including 20 reports on displays from A. [Recount by source and rate](orientation.json).

The following rule explains the scale of the effect. Ignore the display and always report n/10. On each A display the report is correct. On a B display it is correct only at n = 5. This gives 120/200 exact answers. Within any rate, half the displays come from each producer, so the request probability averages to 0.5. The expected score is 0.25 plus the mean squared deviation of n/10 from 0.5, which is 0.318. The rule gives 80/160 reports on the right side of 0.5 away from ties. Granite had 81/160. These equalities can arise without reconstructing the output from code.

## Can the number still be useful?

As an accounting check, read the reply as the chance that the **producer** was requested and take its complement for displays from B. This gives the decoder the producer identity. It does not change which probability the prompt asked for. A second calculation allows a separate lookup table for each model and view, fitted even on the evaluation situations. Its entry for any set of indistinguishable replies is the mean true probability in that set. For any other value the excess squared loss in that set is its size times the squared distance from the mean. This gives a sharp empirical lower bound on loss for the specified information. The lookup may output any real probability.

| Profile and view | Submitted | Best lookup by number | Complement on B | Best lookup by number and producer |
|---|---:|---:|---:|---:|
| Qwen3 Raw | .25945 | .24999 | .25945 | .24999 |
| Qwen3 Count | .26145 | .24988 | .25585 | .24240 |
| Granite Raw | .27100 | .24901 | .27500 | .24703 |
| Granite Count | .31705 | .24918 | .18225 | .18219 |

For Granite in Count even a fitted relabeling of the number alone barely improves over .25. With the producer known, simple complementation gives .18225. The two reports unequal to the tally came from the slugification case. At six matches the probability of A was .4, and four was **correct** as submitted. Complementing spoiled it. At one match the probability was .9 and the report was .2. Complementing reduced that error. These are post hoc examples. The tally and the producer already suffice to compute the exact answer without a model. A fit to 200 replies measures information retained in those replies under a specific restriction. It does not validate a new service.

The [additional design](../dual_tally/PROTOCOL.md) supplies the producer explicitly and varies the truthful digit separately from the target. It was devised after this pattern was seen. The [price analysis](README.md) uses the submitted reports throughout.

## Recheck

~~~sh
python3 -B -S -m paper.astra_next.forecast.study
python3 -B -S -m paper.astra_next.forecast_value.orientation
python3 -I -B -S paper/astra_next/dual_audit/verify.py --retrospective
~~~

The full offline replay requires the last command's output to agree with every field under `tables` for both profiles. The second command also checks the report-only bound against the original calibration decomposition. The [independent reader](../dual_audit/README.md) works from the public prompts and sealed responses. It recalculates squared losses by averaging over the two possible outcomes.
