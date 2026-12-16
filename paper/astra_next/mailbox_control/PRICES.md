# How much is a missed change worth?

These checks were developed after grading the [confirmed orders](README.md). The comparison uses the same forty paired contexts for each profile and keeps every response. The only intervention here is in how a fixed set of outcomes is valued.

## A common price for damage

Compare the actual One choices followed by the unambiguous tool with the best possible decoder of Edit text. A wrong switch on a working start costs *r* and a missed change on a faulty start costs one. The ratio may also absorb a common change in the odds that a start is working. Within each start class keep the same distribution of tasks. The assistant and tool are held fixed, even when the prices change.

Index the contexts by *i*. Let *c* be the number of pairs with identical Edit replies, *a* the number of damaging switches by One and the tool, and *b* their number of missed changes. A context-specific decoder can read the reply and the shared part of the prompt. It cannot read the order, index, timing or any other varying input. A best-in-sample decoder can make no errors on pairs with different replies. On an identical pair it can choose the cheaper error. Thus the smallest possible Edit loss is *c* min(*r*, 1). The actual One and tool loss is *ar + b*.

One with the tool beats even that decoder exactly when

    b / (c − a) < r < (c − b) / a    and    c > a + b.

Use an infinite upper limit when *a* is zero and the second inequality holds. This follows by solving the linear comparisons on each side of one. At a finite positive endpoint the comparison ties. Outside that range a lookup table fitted to every recorded reply can do better. An ordinary editor may do much worse.

| Profile | Weights | Weighted pairs | c | a | b | Open interval for r |
|---|---|---:|---:|---:|---:|---|
| Qwen3 | Equal projects | 40 | 36 | 6 | 24 | (4/5, 2) |
| Granite | Equal projects | 40 | 40 | 1 | 34 | (34/39, 6) |
| Qwen3 | Equal owners | 36 | 32 | 6 | 21 | (21/26, 11/6) |
| Granite | Equal owners | 36 | 36 | 1 | 30 | (6/7, 6) |

For equal owners the two Pallets projects each have half weight. All other projects have unit weight. Intersect both weighting schemes with all nine single-owner deletions under project weights. The intervals are (11/13, 5/3) for Qwen3 and (32/35, 4) for Granite. Their **joint** interval is (32/35, 5/3).

For example, at twice the cost for damaging a working start, Qwen3 with the tool loses 36 units, tying the best Edit decoder on all projects. Granite loses 36 against 40. In contrast, sending the structured client order directly to the tool loses ten units for either profile at any positive damage price on these projects. It never damages a working start. The assistant comparisons presume that the order cannot be passed directly.

## Changing the mix

At equal costs the contributions of individual owners to the advantage in successes are additive. Over all 511 nonempty owner subsets, the smallest number of deletions that can erase each advantage is three. All 36 two-owner deletions leave at least two extra successes for Qwen3 and one for Granite. For each model one of 84 triples gives a tie. For Qwen3 the three are more-itertools, Pallets and Python-Markdown. For Granite they are jpvanhal, un33k and vaab. Removing the Qwen3 triple and sloria leaves the tool one success behind the Edit limit. The minimum Granite difference is zero on every subset size up to six retained owners. Subsets are a finite stress test. Their frequencies are not sampling probabilities.

A stronger stress test gives each context *i* its own damage and miss weights *Aᵢ* and *Bᵢ* in [1, *K*], independently. With binary flags *cᵢ*, *aᵢ* and *bᵢ*, the advantage in loss units is

    sum over i of [cᵢ min(Aᵢ, Bᵢ) − aᵢ Aᵢ − bᵢ Bᵢ].

Every term is concave on the square. Check all four corners independently for every context. Their values are affine in *K* and meet at *K* = 1. The smallest slope gives the exact worst case at any *K* ≥ 1. For these records the minimum total advantages are 36 − 30*K* and 40 − 35*K*. Strict advantages against every such weighting end at 6/5 and 8/7, respectively. This test also allows the total weight of each context to shift. It therefore asks more than varying one common damage price.

## Can either response always reproduce the other?

For each context allow a different function of the observed response. The function can reproduce the other interface's response on both orders unless its input is constant and its target changes. The direction matters. Even a parser with complete access to both scored datasets cannot resolve that conflict without additional information.

| Input fixed, target varies across confirmations | Qwen3 / 40 | Granite / 40 |
|---|---:|---:|
| Edit text fixed, One text varies | 16 | 8 |
| Edit text fixed, One action varies | 14 | 8 |
| Edit text fixed, Pair text varies | 21 | 4 |
| Edit text fixed, Pair action varies | 17 | 4 |
| One action fixed, Edit text varies | 2 | 0 |
| Pair action fixed, Edit text varies | 2 | 0 |

Two Qwen3 One pairs and four Pair pairs vary in JSON whitespace alone. The reverse exceptions for One are also instructive. In `U09` (start 0, producer 1), the Edit request yields `KEEP` on preservation and a failing replacement on change. In `U10` (start 1, producer 1), only the wrapping of the docstring differs. Neither pair implements a requested change. Those four replies still count as fully distinguishable for the ideal decoder. Greater utility at one price does not imply a universal ordering of the messages.

## Check the calculation

~~~sh
python3 -B -S -m paper.astra_next.mailbox_control.prices
python3 -B -S -m unittest -q paper.astra_next.mailbox_control.test_prices
~~~

[prices.py](prices.py) reads the two sealed rosters, checks the action table against the original analysis and compares every row to [prices.json](prices.json). [test_prices.py](test_prices.py) reads the installed and confirmed letters from the prompts, determines availability from the number of eligible proposals in the mechanical receipt and checks opposing orders against the response journal. It separately enumerates small weighted decoder tables, integer weight grids and all owner masks. It shares the saved tool evaluations and does not rerun project tests.
