# A forecast is a separate response

Local diagnostic protocol, 15 December 2026, before inspecting new history responses. Does a truthful tally improve probability estimates? Reuse each of the ten projects, two starts, two producers and five known rates from the [transfer pilot](../transfer/README.md). One version of the installed code appears. There are two presentations, Raw and Count. Neither gives the posterior. Ask directly for the probability of requesting A in tenths. The schema admits any of the eleven integer strings. No values are inferred from prose or choice frequency.

Let f be the stated probability and p the known conditional probability of A in a situation. The primary diagnostic is the change from Raw to Count in expected binary Brier loss among valid answers, reported separately for both local profiles. A lower loss favors the directional prediction. Report per-project estimates, rates, validity, a worst score of one on each invalid response as sensitivity, and paired counts of better, worse and unchanged forecasts. This is descriptive. There is no threshold test of inference or of generalization.

Expected loss is p(1−p) + (f−p)². The first term averages to .182 for the complete design. Always reporting .5 scores .25 and has zero resolution. Report the exact decomposition into uncertainty minus resolution plus reliability error using each grid point as a bin. For every occupied bin provide the count, mean forecast, expected goal mass in tenths and realized count of A. Use the coupled [client draw](../clarify/clients.json) as a secondary realization only. This does not add any model responses. Report exact hits and whether the prediction is strictly on the correct side of .5 for the 160 non-ties per presentation. A forecast of .5 receives no directional credit.

Greedy one-turn calls on the two fixed model manifests, seed 20261215. Each model receives ten shuffled project blocks, each with four contexts of ten shuffled forecasts. The two services alternate by project in seeded order. Maximum 400 requests per profile, 32 output tokens and 4,096 context tokens per call. Combined maximum 25,600 generated tokens. An illustrative serial cost at 1–4 seconds per forecast is 13–53 minutes plus model loading. No remote calls, paid runs or resubmissions. Stop at completion or 07:40 UTC on 16 December 2026. Preserve any missing denominator and bound losses between zero and one on absent responses. Use the full replay only on complete records.

~~~sh
python3 -B -S -m unittest paper.astra_next.forecast.test_forecast
python3 -B -S -m paper.astra_next.forecast.study
~~~
