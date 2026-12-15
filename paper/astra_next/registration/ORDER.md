# Balance presentation positions

**For a future study only.** A model sees a single turn. A service can still change behavior with position in a block. To isolate this possibility, let an artificial delivery rule choose S (the installed behavior), D (the alternative), or neither at each of the six ordinal positions. The rule is identical across contexts in a specified group. It need not know the task, history or requirement. We protect the primary comparison for this class without adding calls. Arbitrary changes by context and position remain possible.

## What can be removed?

For any group of n contexts let r be the remainder after division by six. Among **all** ways to order five Raw presentations and one Masked control in each context, the smallest attainable worst absolute change in either endpoint, under this class of rules, is

    r(6−r) / (5n)                   as a fraction

This value is zero exactly for multiples of six. The maximum is over all three-state rules. It is the same if each position must deliver S or D. It bounds the two coordinates separately, without asserting that both extremes are attained together. A distribution of slot rules fixed across contexts obeys the bound for expected changes.

Examples for the four contexts of each owner, with n counting the contexts **within a row** of the table, show the maximum in percentage points. J denotes the number of owners. These are design calculations.

| What the rule can use besides position | n | 10 owners | 12 owners | 72 owners | 480 owners |
|---|---:|---:|---:|---:|---:|
| Nothing | 4J | 4 | 0 | 0 | 0 |
| Whether start and producer agree | 2J | 8 | 0 | 0 | 0 |
| Start and producer as indices or as displayed letters | J | 16 | 0 | 0 | 0 |
| Both indices and the label permutation | J/2 | 20 | 0 | 0 | 0 |

The ten-owner example is hypothetical. The exploratory pilot uses eighteen positions including other treatments. The bound here concerns six positions. Full four-bit layout cells can be smaller. At 480 owners there are exactly 30 of each layout. At 72 owners their sizes are four or five. A rule allowed to use a separate mapping in each stratum has a worst absolute change given by the size-weighted average of its stratum bounds.

## Lower bound

At ordinal position i let mᵢ count Masked answers. Add the Raw working weights in tenths at i and subtract 25mᵢ to give aᵢ. Do the same for faulty weights to obtain bᵢ. Both vectors sum to zero and

    aᵢ + bᵢ = 10(n − 6mᵢ).

For any placement, selecting S exactly on positive aᵢ maximizes the preservation change. It gives Σ max(aᵢ,0) / (25n). The negative minimum has the same magnitude. Repair has the corresponding formula with D and bᵢ. The larger numerator is at least half the sum of both positive parts, hence at least 5 Σ max(n − 6mᵢ,0). The six nonnegative integer counts mᵢ sum to n. Transferring one mask from a larger to a smaller count when they differ by two or more cannot increase this last expression, by convexity. Balanced counts leave 6−r positions each with excess r. This proves the bound.

## Attainment

Use a cycle with Masked at offset zero followed by working weights 1, 4, 5, 6, 9. Reverse the Raw match counts when start and producer differ. This keeps the **working weights** in the same cycle. Give each full block of six contexts a different rotation in every row. Each position then receives every treatment weight and a Masked control, cancelling both coordinates. A common column permutation preserves cancellation.

For a remainder of r rows choose any r different rotations. In the r positions occupied by at least one mask, each aᵢ and bᵢ is nonpositive. Even all five distinct weights would sum to only 25. In unmasked positions they are positive when r is positive. In the masked positions each ordered pair of distinct rotations contributes one Raw weight. The two directions sum to ten since offsets d and −d are complementary. Thus the total deficit there on **each** endpoint is 25r − 5r(r−1) = 5r(6−r). This attains the lower bound.

## Several partitions at once

The [sampler](draw.py) gives 4J consecutive rotation indices to the primary phase before taking residues modulo six. Partition them into two halves according to whether the start and producer agree. In each half assign four consecutive intervals of length h = J/2. Within an interval sort by layout, and use a random permutation of the pool slots sharing that layout. Each full six-row group inside a single layout and index pair receives an independent random column permutation. All remainders share one additional uniform column permutation. A given row therefore has uniform order on six presentations. Different rows depend on one another.

Label an interval by its start index followed by its swap bit. The order is

| h modulo six | First | Second | Third | Fourth |
|---|---|---|---|---|
| 0, 1, 3, 5 | 00 | 01 | 10 | 11 |
| 2, 4 | 00 | 01 | 11 | 10 |

Any consecutive segment has balanced rotation counts. A complete group with its own column map leaves zero in every position. The remaining counts can be analyzed as if the shared column permutation applied throughout. This handles the total, each half, each index pair, each interval and each full-layout cell within an index pair.

Fixing **displayed letters** instead of indices joins intervals 00 with 11 or 01 with 10. For remainders 1 and 5 the surplus or missing single residues differ between the first and fourth intervals. For 3 the two triples are disjoint. For 2 the first and third intervals have disjoint pairs of residues. For 4 their two missing pairs are disjoint. The complementary joins have the same property or are consecutive. This proves balance in the last partition.

Condition on the entire assignment, layouts, histories and collection order for inference about the owner draws. The construction uses only pool slots and layouts, never selected project values or outcomes. It does not remove order interactions with project difficulty, elapsed time, memory across calls or other shared service effects. The design still needs operational isolation, independent owner sampling and credible assumptions about delivery. A [separate checker](../order_check/verify_slots.py) recomputes both endpoints for 17,840 synthetic strata on 288 rosters. [Tests](test_order.py) cover all rotation subsets, every even J from 2 to 194 and selected larger sizes.

This optimum does not hold for every possible regrouping. For example, with J = 2 a rule that sees just the swap bit in addition to the slot can encounter rotations 0, 2, 4, 0 within one swap group. Its preservation coefficients, up to permutation, are −40, 16, −11, 20, −9 and 24. Its maximum is 60 points in that group, above the 40 attainable under a design optimized only for that grouping.
