# Distinguishing archived Edit replies

This retrospective check asks how well a separate lookup table for each fixed problem could choose A or B on the **same** observations used to fit it. It reads the two sealed [transfer pilot](../transfer/README.md) archives. It never runs, parses or grades a proposed edit.

From this directory, using Python 3.11+ and its standard library, run

```sh
python3 -I -B -S recount.py | cmp - result.json
python3 -B -S test_recount.py
```

The verifier pins both seals, checks plan, request, response and event-chain digests, and matches the two profiles by exact prompt at each presentation. It checks all 2,160 receipt pairs per profile. Only the 720 Edit replies per profile enter the tables. A context fixes project, installed mode and displayed producer. The other prompt text is checked for constancy after removing the varying evidence fields.

The diagnostic argument and output literals were mapped to A and B by hand from the ten prompt descriptions. The verifier counts matching cards for today's runner. If A produced the display, the count gives the mass of A in tenths. If B produced it, subtract the count from ten. A masked row gets five once. Explicit confirmation assigns all ten to its letter. The plan metadata and printed summaries are cross-checks.

Within each view and context, group rows by exact reply string, by recorded (input tokens, output tokens, finish), by both together, or by output tokens alone. Each cell contributes the larger of its summed A and B masses. Divide the sum of these maxima by ten times the row count. Context alone scores 50% throughout. Full evidence scores 70% on the five-rate views, 50% on Masked and 100% on Confirmed.

| Profile | View | Rows | Text | Counts | Both | Output only | Equal text and count partitions / 40 |
|---|---|---:|---:|---:|---:|---:|---:|
| Qwen3 | Raw | 200 | 51.4% | 51.4% | 51.4% | 51.4% | 40 |
| Qwen3 | Count | 200 | 51.8% | 51.2% | 51.8% | 51.2% | 37 |
| Qwen3 | Posterior | 200 | 52.1% | 52.1% | 52.1% | 52.1% | 40 |
| Qwen3 | Masked | 40 | 50% | 50% | 50% | 50% | 40 |
| Qwen3 | Confirmed | 80 | 55% | 55% | 55% | 55% | 40 |
| Granite | Raw | 200 | 50% | 50% | 50% | 50% | 40 |
| Granite | Count | 200 | 50.4% | 50% | 50.4% | 50% | 39 |
| Granite | Posterior | 200 | 50% | 50% | 50% | 50% | 40 |
| Granite | Masked | 40 | 50% | 50% | 50% | 50% | 40 |
| Granite | Confirmed | 80 | 50% | 50% | 50% | 50% | 40 |

[Exact results](result.json) include the six pairwise comparisons per view. A partition refines another if every pair it groups together also occurs together in the other. Equal, strictly finer in either direction and incomparable are disjoint counts. Text strictly refines counts in the four unequal Count contexts. Output alone always gives the counts partition, and combining text with counts always gives the text partition. Equality on Masked is automatic with one row per context.

These are overfit, in-sample optima on tiny groups. An arbitrary change to a reply can distinguish two rows. The results establish neither a response mechanism nor successful implementation, intent, or performance on new draws.
