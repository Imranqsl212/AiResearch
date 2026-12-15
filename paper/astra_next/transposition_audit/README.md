# Independent check of the two-letter comparison

The [design report](../transpositions/design.json) agrees in every field, including the 16 edge digests. Run from the checkout or extracted review root with standard Python 3.11 or newer.

~~~sh
python3 -I -B -S paper/astra_next/transposition_audit/verify.py
python3 -B -S -m unittest -q paper.astra_next.transposition_audit.test_audit
~~~

Both commands use the frozen assignments and synthetic checks only. The [separate panel reader](../recount_panel/README.md) validates the public messages and identifies their context and row ID. The verifier reads the requested and executed words as binary numbers directly from those messages. It corrects two disagreements at a time and looks up the resulting word. Each pair of positions appears twice in each context.

Of 800 transpositions, 500 preserve the two ends. Among these, 172 preserve all four neighbor counts. With equal ends and histogram it suffices to match the number of changes between successive letters. The difference between AB and BA counts follows from the ends. Their sum is the number of changes. Subtracting the outgoing changes from the two letter counts, with a correction for the final letter, recovers AA and BB. Among the 172 pairs, 72 also preserve the unordered runs including their letters.

## How much can the matching choice matter?

In the 172-edge graph each edge has at least one endpoint of degree one. The components are stars, including isolated edges. One edge per star is necessary and sufficient for maximum cardinality. Enumerating all maximum matchings gives 152 disjoint pairs. Taking the first edge in each component implements the specified sorted order. Each of eight contexts has one maximum matching, six have four and two have nine. This gives 331,776 possible joint selections.

A different selection changes only one leaf per affected star. The contribution of that star to the signed numerator can vary by at most one because its central endpoint is fixed. This holds also when incomplete pairs score zero. Exactly 16 stars have multiple leaves. The largest possible difference is **16/152**, attainable by assigning different valid choices to the two selected leaves in every affected star. This is a design limit. The actual range depends on the assignments' choices.

## Net policy ceilings

Each transposition supplies two classification examples, weighted once per occurrence. Predict invert on the four-match end and follow on the six-match end. Total errors subtracted from 800 give the signed numerator. The verifier counts errors on all bit projections directly. It picks the best projection at each fixed budget. For adaptive reads, bottom-up tables take the least sum of the two child errors for each partial observation. A free histogram splits the observations before this calculation. For fixed reads, positions remain common to all histogram values in a context.

| Greatest signed numerator out of 800 | 0 reads | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Fixed | 0 | 160 | 160 | 320 | 368 |
| Adaptive | 0 | 160 | 160 | 320 | 536 |
| Fixed with histogram | 0 | 160 | 224 | 416 | 472 |
| Adaptive with histogram | 0 | 208 | 272 | 512 | 696 |

## Closed observations

Once all three panel profiles have sealed and the original transposition results exist, run

~~~sh
python3 -I -B -S paper/astra_next/transposition_audit/verify.py --sealed
~~~

This additional mode uses the panel receipt reader to compare every exported score, split and missing-choice bound. It reports the smallest and largest signed numerator across maximum matchings for each profile and layout. The extremes are computed separately for each outcome series. They are a sensitivity range, with no change to the selected matching or statistical claim about independent projects.
