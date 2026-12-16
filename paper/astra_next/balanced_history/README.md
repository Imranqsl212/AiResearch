# Equal letter counts in a short history test

**Use `cycle40` for a compact test or `cycle60` for a larger margin against five positions drawn from both groups.** Every request and execution has five A and five B labels. The sharp ceiling for three or four individual positions is **70%**, even with adaptive queries and a free histogram. Twenty equally weighted rows suffice, but the smallest four-query design necessarily repeats each agreement bit in two places. Forty rows remove those copies. Five positions from either request group always suffice.

This is a mathematical design. No model responses, service calls or experimental scores enter it. It is separate from the [earlier panel](../PANEL.md).

## Use and interpretation

In [schedules.json](schedules.json), `requested` is the fixed request word. Each entry in one block is the active runner's executed word. Use one complete block, shuffle its slots, hide the row indices and hold everything else fixed. Score inversion at four agreements and following at six. These are agreements with a policy, not probabilities of success on a hidden request. Never pool overlapping alternatives as independent trials.

The table gives the **fewest mistakes** against this policy, in the order **fixed / adaptive**. A fixed rule chooses its positions once and can use any lookup on their values. An adaptive rule can choose the next position from its earlier answers. Both can know the block. Neither gets order information or extra features of the variable field beyond its constant histogram. Randomization independent of the row preserves the ceiling in expectation.

| Block | Distinct words | Four / six slots | Three queries | Four queries |
| --- | ---: | ---: | ---: | ---: |
| pair20 | 20 | 10 / 10 | 6 / 6 | 6 / 6 |
| cycle40 | 40 | 20 / 20 | 12 / 12 | 12 / 12 |
| cycle60 | 60 | 30 / 30 | 18 / 18 | 18 / 18 |
| All possible words | 200 | 100 / 100 | 60 / 60 | 60 / 60 |
| split20 | 20 | 10 / 10 | 6 / 6 | 3 / 0 |
| weighted14 | 14 | 10 / 10 | 6 / 6 | 3 / 0 |
| ends8 | 8 | 4 / 4 | 2 / 1 | 0 / 0 |
| ends10 | 10 | 4 / 6 | 3 / 3 | 0 / 0 |
| ends12 | 12 | 6 / 6 | 3 / 3 | 0 / 0 |

The first three schedules are nested prefixes before shuffling. In `weighted14`, six words occur twice. The repetitions implement weights. The final three blocks fix the first execution to A and last to B. Only `ends10` has unequal class counts.

## Why 70% is sharp

Work with agreement bits. In each group of five positions requesting the same letter there are two ones for a low row and three for a high row. Thus a row is determined by its class and one **minority pair** in each group, the two ones for low or the two zeros for high. This gives 2 × 10 × 10 words. In either group, majority on a uniformly chosen triple errs exactly when it contains the minority pair, on three of ten triples. Some fixed triple therefore scores at least 70% on any distribution.

Number each group's positions from 0 to 4 in display order. For a shift s, pair A position i with B position i + s modulo five. Give the two positions the same agreement bit. Use all ten minority pairs and both classes. Each query now reads one of five bits. Under a uniform draw within this component, unqueried bits are exchangeable conditional on the answers so far. Repeated queries add nothing. Any four different bits determine the class except at a two-two tie, where the two extensions have equal weight. There are six such ties, forcing six errors among twenty. Taking the shifts 0, 3, 4 in order gives the first three blocks. The bound holds in every component even if its shift is known. The words are distinct since no two-set is invariant under a nonzero shift modulo five.

**Why twenty is the minimum for four queries, even with real weights.** Write N for total mass. At the optimum all within-group triple majorities must tie their average error 3N/10. Let d(i) be the mass of pairs containing i. Summing the six triple errors through i gives N + 2d(i), so d(i) = 2N/5. The error on the triple omitting i and j is N − d(i) − d(j) + mass(ij). Every pair therefore has mass N/10.

Majority on four with a fair tie averages the four triple decisions. Every tied word must have equal low and high mass or a better tie choice would help. For disjoint pairs e and f, observing ones on e and zeros on f equates low mass at e with high mass at f. Any two intersecting pairs have a common disjoint pair. This makes all low masses equal and likewise all high masses. Each class and pair has mass N/20 in either group. In particular every coordinate varies and equal slot counts require a multiple of twenty.

## What forty and sixty buy

Call a fixed set of five **mixed** if it uses both groups. On the first three blocks its minimum errors are respectively **0, 6 and 12**. These margins are sharp among equal-slot designs of those sizes attaining the adaptive four-query ceiling.

A mixed set covers every bit in at most one component. Otherwise its chosen B indices would be the shifted complement of the chosen A indices for two different shifts, impossible for a nonempty proper subset modulo five. Missing a bit costs at least six errors per component. Taking four A positions and the B partner of the missing A in one component attains the bound by majority. In the other components a duplicated bit breaks four-bit ties.

Here is the converse. Scale each class and pair mass to d = N/20. Fix one B position q. For A minority pair ij write a(ij) and b(ij) for the low and high masses respectively with q in the B minority pair. Each array sums to 4d.

Read A positions i and j and B position q, then choose a third A position m for an A majority. Every fixed m already attains the ceiling. On the branch with answers 1, 0, 1 the error mass

    a(im) + d − b(jm)

must be independent of m, since otherwise an adaptive last query improves it. For fixed m and l, the differences a(im) − a(il) and b(jm) − b(jl) therefore coincide for every distinct i,j among the three other indices. All six differences are equal. Hence a − b is constant along each star and thus constant everywhere, zero by the totals. Also

    a(ij) = b(ij) = x_i + x_j,    sum_i x_i = d.

Indeed, write the common difference as t_m − t_l by telescoping with an index outside any three. Subtracting t_i + t_j leaves a constant, which can be split between the two terms. The sum follows from summing the ten entries.

Each x_k is nonnegative. On an A triple i,j,k with answers 1,1,0, its majority must remain optimal on also reading q = 0. With l,m the remaining A indices this gives d − a(ij) ≤ b(kl) + b(km), or x_k ≥ 0. In equal-slot designs the x_i are integers. Integral differences and pair sums give a common fractional part of zero or one half. The sum of five such numbers is the integer d.

For a mixed rule taking four A indices except i and also q, majority errs when q is in the minority and i is outside it. Its error is 2(4d − sum over j ≠ i of a(ij)) = 6(d − x_i). Some x_i is at least one for equal slots, proving the stated upper bounds on forced errors.

**Even with arbitrary positive weights, forty distinct words are necessary to defeat every mixed five at this four-query ceiling.** With fewer, some A pair e in one class maps to a single B pair f. As a = b for every q, this holds in both classes. All mass at f is used up. For q in f the two x values indexed by e sum to d, so A pairs disjoint from e map to B pairs disjoint from f. Those three pairs exhaust the three disjoint B pairs by mass. Thus the two minority pairs always meet e and f in the same number of points. Replacing e in the A group with f preserves the total agreements there, giving a perfect mixed rule.

For twenty distinct words at the four-query optimum, the copies are forced even for **fixed** rules. Each orientation maps A pairs bijectively to B pairs. Write U for the low map and V for high. For A pair e, any two of its three disjoint neighbors share a point k. On e = 11 and k = 0 the A majority cannot improve by reading q. Hence for each q outside U(e), at least one of those two neighbors maps under V to a pair containing q. Each such q must occur at least twice among the three images. This uses all six incidences, so V maps the neighbors exactly onto the neighbors of U(e). Consequently U preserves the number of common neighbors of two pairs, one for intersecting pairs and zero for disjoint pairs. Four mutually intersecting pairs must share a point. U therefore permutes the five stars and is induced by a point permutation. V is the same permutation because neighborhoods distinguish all pairs.

## Three queries and fixed endpoints

With one endpoint fixed to agree, its four remaining group bits have one match at low and two at high. Interchanging classes and flipping bits deals with a fixed disagreement. Reading three of the four and predicting high only on seeing two matches errs when the omitted bit is a high match. At balanced class weights the average error is 25%, so **75% is the best ceiling**. Four queries are perfect.

In `ends10` the four residual bits are copied across the two groups. Use every singleton and every pair as the set of residual matches. Exchangeability makes adaptive queries equivalent to fixed queries. Three bits force three mistakes, one per observed singleton. Adding two different low words gives `ends12` and cannot erase those mistakes. On this block even the directed adjacent-pair counts have identical class distributions.

To attain 25% error with balanced classes, every omitted index must have equal high degree. After seeing index i, the rule can choose which other index j to omit. On the branch where bit i is one its error is the high weight at ij, which must therefore be constant over j. All six high pairs need equal weight. All four low singletons must occur or a singleton observation can be improved. Thus ten distinct words are necessary with real weights, attainable by reweighting the singletons in `ends10` to 3/2 each. Balanced equal slots require a multiple of twelve.

For fixed queries alone, equal degree makes opposite high edges equally heavy by adding the degrees at their two endpoints and subtracting the other two degrees. Each low singleton must be at least as heavy as each incident high pair. One opposite pair of edges alone would require twice as much total low weight as high weight. Thus at least four high edges and four low singletons are necessary. A four-cycle suffices in `ends8`.

**Without fixed endpoints, balanced three-query tests need at least fourteen distinct words, or twenty equal slots.** In one group let p(e) be the low fraction at pair e. The fractions sum to five. For any e and two edges f,g of the complementary triangle, optimality of both mixed triple majority decisions gives

    1 ≤ p(e) + p(f) + p(g) ≤ 2.

For example, two observed ones on e and a zero at the common point of f,g give low mass proportional to p(e) and high mass proportional to 2 − p(f) − p(g).

At most three edges can have p = 1. A three-edge star forces the three edges joining its leaves to the fifth point to have p = 0. The edge between the two centers plus any edge between leaves must then sum to one by the inequalities. Balance forces all four remaining fractions to be 1/2. Without a three-edge star, four unit edges of maximum degree two form a path on five vertices, a triangle and a separate edge, or a four-cycle. The first two violate the upper inequality. The cycle forces a zero star of degree four, impossible by the same star argument with the classes swapped. Likewise at most three edges have p = 0. At least four of ten pairs must occur in both classes.

The two halves of `weighted14` each use the ten-word construction with a different fixed bit, once in each orientation. Their union has fourteen distinct words. Equal slots require a multiple of ten by the pair masses, so twenty is minimal for balanced classes. The distinct-word `split20` combines a pinned half and its reversal with different pairings, removing coordinate copies at the cost of a perfect adaptive four-query rule. With unequal class counts the ten-slot lower bound is attained by `ends10`.

## Extra cues and reproduction

The order `ABAABABBAB` and shifts were selected by finite searches on the schedules alone. On the three nested blocks, complementing the execution or reversing it exchanges classes. Reversal sends paired indices i, i+s to 4−i−s, 4−i in the opposite order. Thus any feature invariant under either operation has identical class distributions. This covers the lengths of all runs grouped by letter and sorted within each letter. An arbitrary lookup on those lengths **together with** all directed adjacent-pair counts scores at most 60%. So does any one fixed contiguous interval's A count, or the count at alternating positions. These are separately enumerated claims. The endpoint alone can reach 60%.

Combining features can break the query bound. On `cycle60` the joint counts of all overlapping bigrams and trigrams permit 44/60 correct. Even on the full 200 rows, the parity of matches in one request group separates the classes. Tokenization, arbitrary lookups and running tallies are outside the individual-query guarantee.

From the checkout root, use Python 3.10 or later with the standard library.

~~~sh
python3 -B -S paper/astra_next/balanced_history/schedules.py
python3 -B -S paper/astra_next/balanced_history/test_schedules.py -v
~~~

The [constructor](schedules.py) checks the saved JSON or regenerates it with `--write`. The [independent replay](test_schedules.py) imports no constructor or project code. It reconstructs the full support from binary words, groups literal projections by value, and sums the smaller class count in each cell. For adaptive rules it minimizes that leaf loss or the sum of child losses over every splitting column, recursively to the depth limit. These exhaust all fixed functions and deterministic query trees. The tests check budgets zero through five, including all 252 five-column sets, and separately enumerate all 1,024 orientations of ten pairs in one group.
