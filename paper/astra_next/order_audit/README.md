# Can order alone clear the Edit gate?

**Yes, on these fixed schedules.** This audit uses only the [protocol](../transfer/README.md) and two assignment plans. It shows what a rule chosen after seeing the order can achieve. It supplies no evidence that a model knows its slot or behaves this way.

Slots 1–18 restart in every Edit block, including presentations outside the comparison. One deterministic rule applies across all projects and contexts. It sees only the slot, optionally also whether the producer equals the start. S implements the installed behavior, D the other behavior and N neither. A guarded fallback to the start counts as S.

## One change suffices

For Raw minus Masked the gate is Δpreservation ≥ 5 and Δrepair > −5 percentage points. With S and D only, these are **all** passing slot rules with one change.

| Plan | Last S before switching to D | Raw preservation / repair | Masked preservation / repair | Change in points |
| --- | ---: | ---: | ---: | ---: |
| t | 13 | 75.1% / 25.1% | 70% / 30% | +5.1 / −4.9 |
| t | 14 | 80.1% / 20.1% | 75% / 25% | +5.1 / −4.9 |
| g | 17 | 96.2% / 5.2% | 90% / 10% | +6.2 / −4.8 |

None clears the stricter −2.5 repair margin. The simplest shared S/D slot rule passing both plans switches three times, choosing D only at 12 and 18.

With N allowed, switching from S to N after 4, 6, 13, 14, 15 or 17 passes both plans with **zero absolute repair**. Allowing equality adds exactly two shared rules with one common breakpoint. Keep through 17, then choose D for one relation and N for the other. D on unequal pairs gives (+6.7, −2.2) on t and (+6.2, −2.9) on g.

In the [proposed independent study](../registration/ORDER.md) each context would contain just the six primary presentations, with confirmations delivered later. The proposed ordering removes both slot effects exactly for some sample sizes and minimizes the worst possible residual for the others. It leaves these two schedules untouched.

## Sharp bounds

Each entry gives the largest preservation gain and its paired repair change in points, requiring Δrepair > −5. Ties favor repair. Each plan is optimized separately.

| Inputs | Behaviors | t, any order rule | g, any order rule | t, one change | g, one change |
| --- | --- | ---: | ---: | ---: | ---: |
| Slot | S D | +13.4 / −4.6 | +16.0 / −3.0 | +5.1 / −4.9 | +6.2 / −4.8 |
| Slot and equality | S D | +22.1 / −4.9 | +20.2 / −4.8 | +7.1 / −4.9 | +6.2 / −4.8 |
| Slot | S D N | +31.2 / +0.2 | +32.0 / +1.2 | +8.4 / 0 | +26.6 / 0 |
| Slot and equality | S D N | +48.3 / +2.0 | +40.2 / +2.2 | +12.0 / 0 | +26.6 / 0 |

In thousandths, each Raw row adds mass (w, 10−w), with w equal to the match count for equal pairs and its complement otherwise. Each Masked row adds (25, 25). Both views total (25, 25) per context. **Any rule constant within context therefore gives (0, 0)**. Uniform shuffling also yields zero expected differences for a rule fixed before shuffling.

Sum Raw minus Masked masses by allowed inputs to get (a, b). Each cell contributes (a, 0), (0, b) or (0, 0) for S, D or N. Starting at (0, 0), extend every retained rule by each allowed action. At each preservation value retain only the highest repair. Every discarded prefix admits exactly the same continuations as its replacement, proving optimality by induction. Enumerate all 17 cuts and both sides' action choices for one change. With equality the cutoff is shared.

The [certificate](certificate.tsv) includes absolute rates, the stricter margin and maximum repair given Δpreservation ≥ 5, all in thousandths. A slash separates equal from unequal pairs. Rows marked `both` list shared passing rules for the searches above. Replay from the repository root with Python 3.11.

```sh
python3.11 -B -S paper/astra_next/order_audit/audit.py
python3.11 -B -S paper/astra_next/order_audit/test_audit.py
```

## What if the rule had been fixed first?

Independently and uniformly permute all 18 messages within each of the 40 blocks. For this calculation assume ideal permutations, irrespective of the seeded procedure used for the actual logs. Before drawing anything, decide which k slots implement S and assign D elsewhere. The chance of clearing both point targets depends only on k. The largest is **5.8158%**, at k = 7. The maximum with the stricter repair margin is **2.3512%**, at k = 8. The cutoff at 13 in the observed schedule would give a 5.3318% chance if fixed beforehand. The earlier search over realized schedules has no such interpretation. These are probabilities for a constructed comparator. They are neither p-values on model outputs nor the error rate of a confirmation test.

One block has 18 choose k equiprobable sets of presentations assigned S. For the six scored ones write s₁, s₄, s₅, s₆, s₉, m for indicators that each delivers S. The number of sets yielding those indicators is 12 choose (k minus their sum), zero outside the feasible range. Define

    d = s₁ + s₄ + s₅ + s₆ + s₉ − 5m
    c = 4(s₉ − s₁) + s₆ − s₄

Raw minus Masked preservation and repair numerators are 5d+c and −5d+c, in thousandths after summing over all blocks. Reversing the producer relationship merely permutes the five Raw weights. Convolve the one-block counts 40 times. Sum weights where the preservation numerator is at least 50 and the repair numerator strictly exceeds −50 or −25. Denominators equal (18 choose k) to the 40th power. Replacing S by D negates both numerators and exchanges k with 18−k.

The [exact table](lottery.json) includes integer event counts and denominators. The [calculator](lottery.py) packs coefficients with enough space to prevent carries. The [independent check](../lottery_audit/ORDINAL.md) uses a finite Fourier sum and Chinese remaindering. It agrees on all 38 event counts. [Tests](test_lottery.py) use direct convolution on smaller cases and at both extremes with 40 blocks.

~~~sh
python3 -I -B -S paper/astra_next/order_audit/lottery.py
python3 -B -S -m unittest paper.astra_next.order_audit.test_lottery
~~~
