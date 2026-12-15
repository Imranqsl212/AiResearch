# Twenty-four histories force one error at eight fixed positions

**Result.** The smallest support that rules out perfect agreement with **every fixed eight-position classifier** has exactly **24 distinct histories**, even if we require equal counts of both labels. The two classes are ten-bit words of weights four and six. The classifier chooses all positions before reading their values and can use any lookup table on those values. All other available information must be constant across the test.

This answers the [single-error question](../proof_review/README.md#a-smaller-test-for-a-single-error). It has a different objective from forcing the [largest possible error fraction](../identification/README.md#the-price-of-a-strong-eight-position-test). At eight reads that fraction is 1/6 and requires all 420 histories. Our 24-row example permits 23 correct answers on a fixed projection and perfect classification using five adaptive reads. No empirical responses enter this result.

## A balanced witness

Write a low row by its four one-positions and a high row by its four zero-positions, numbered 0 through 9. Call these four-sets blocks of the respective colors.

| Color | Blocks |
|---|---|
| Low | 2346 3467 0234 3489 2568 3468 2468 1268 2368 2348 0379 0479 |
| High | 1568 3479 1256 0347 1579 0349 1258 0157 0159 0579 0179 0679 |

Omit any pair of positions. Opposite labels agree everywhere else exactly when their blocks are disjoint and leave that pair uncovered. Indeed the two extra ones in a high row must occur in the two omitted positions. Within the same projection cell each row of weight four has at most one matching opposite row. Thus the number of such pairs of blocks equals the optimal number of mistakes for that projection. The table gives one collision for 44 omissions and two for the omission {3, 4}. A stochastic search supplied the blocks. The direct check in [witness.py](witness.py) tests all projections without search assumptions.

## Why 23 rows cannot suffice

A smaller witness could be enlarged to 23 distinct rows. Assume such a witness. Its blocks have 92 incidences. Choose a pivot point of maximum incidence $d$, so $d \geq 10$. Call the $n=23-d$ blocks avoiding the pivot the **base**. The other nine points are ordinary.

### Nine edges determine a forest

For each ordinary point $x$, choose one opposite-color pair of blocks leaving precisely the pivot and $x$ uncovered. In a graph on the base, join the two blocks and label their edge $x$. Both endpoint blocks omit $x$. Across any other edge exactly one endpoint contains $x$.

Each edge is a bridge. Otherwise a path around its cycle between its endpoints would have odd length because the graph is bipartite. Membership of its label would alternate on that path, contradicting absence at both ends. The nine edges therefore form a forest with $n-9$ components including isolated vertices. In particular $10\leq n\leq13$.

In a connected component the local labels in a block are exactly the edges at odd distance from that vertex, measuring distance to the nearer endpoint. Root the component at that vertex. Each such edge leads to a distinct non-root vertex of the same color and conversely. If a component has $a$ low and $b$ high vertices, their blocks therefore contain $a-1$ and $b-1$ local points respectively. Each color has at most five vertices in a component.

Each of the $10-a-b$ labels outside this component belongs to all its low blocks or all its high blocks since membership alternates on every edge. Choose any $5-a$ of those labels for the low blocks and assign the rest to the high blocks. This also handles a single isolated vertex. For an isolated high vertex the chosen set simply encodes the complement of the four labels present. Local edges can be numbered consecutively in any fixed order by permuting the nine ordinary points.

### The other 36 pairs form a cover problem

Every pair of ordinary points left uncovered requires one base block and one opposite-color block containing the pivot. There are only $2\binom{9}{3}=168$ possible additions. For each, pair it with every disjoint base block of the opposite color. Record the resulting omissions in a 36-bit mask. The remaining question is whether at most $d$ masks cover all 36 bits.

1. Reject if the $d$ largest mask sizes sum to less than 36.
2. Pack target pairs greedily. Choose a remaining pair and remove every pair that occurs with it in any mask, including itself. If this selects more than $d$ pairs, a cover is impossible. The first pass uses numerical order, the second takes a smallest current neighborhood at each step.
3. If packing is inconclusive, branch on all masks covering the first pair from that second pass. Remove the mask from the uncovered bits, subtract one from the budget and repeat from the second packing pass. The recursion succeeds on an empty remainder and fails if the budget is exhausted first.

No base admits a cover. This argument would allow any distribution of the $d$ additions between the two colors and makes no further use of pivot maximality.

## Reproduce the finite exclusion

From the repository root use Python 3.11 or later and a C++17 compiler. The witness check needs only Python. The driver compiles [bound.cc](bound.cc) in a temporary directory. No datasets, external solver or model are needed.

~~~sh
python3 -I -B -S paper/astra_next/eight_min/witness.py
python3 -I -B -S paper/astra_next/eight_min/run.py
python3 -I -B -S paper/astra_next/eight_min/run.py --plain
~~~

The program generates all rooted trees recursively from sorted multisets of the rooted children. Root at a low vertex and color by depth parity. Retain the smallest root code among low vertices of the same tree. Add both colors of the isolated vertex separately. The numbers of eligible colored shapes for orders 1 through 10 are 2, 1, 2, 3, 6, 10, 20, 34, 56 and 65. Generate components in decreasing size and break ties by shape index. Keep the orientation in which the low side of the base is no larger than the high side. Reject repeated same-color blocks. Order identical isolated vertices by decreasing external label mask.

The faster run can also suppress some equivalent bases. Choose the lexicographically greatest sequence of external masks under permutations of identical isolated vertices and exchanges of adjacent local labels that preserve both local block families. If all preceding masks agree on two such exchangeable bits, a mask containing only the lower bit would contradict maximality. The check only uses these exchanges after their component has been added. The plain run omits this reduction.

Each run first verifies that a cover **exists** at the actual budget of 11 for the positive witness with either 3 or 4 as pivot. The following counts are candidate bases visited by the program. Different descriptions may yield the same base.

| Base size | Budget | Bases | Passed size bound | Needed second pass | Covers |
|---:|---:|---:|---:|---:|---:|
| 10 | 13 | 65 | 60 | 0 | 0 |
| 11 | 12 | 10,075 | 7,817 | 0 | 0 |
| 12 | 11 | 2,591,943 | 1,434,257 | 522 | 0 |
| 13 | 10 | 219,959,230 | 57,705,644 | 49,698 | 0 |

The plain pass examines 65, 13,194, 3,859,714 and 369,368,966 bases in order. Respectively 0, 0, 1,610 and 190,268 need the second packing pass. Again no cover exists. These passes share the forest construction and cover logic. Agreement checks the extra symmetry reduction, without providing an independent proof of all steps.

## Using the short test

For this particular balanced design the best number of mistakes at each read budget is as follows, with each row counted once. The adaptive calculation recurses on the rows surviving a sequence of answers. At each stage choose a splitting column minimizing the sum of the two child error counts. A terminal decision predicts the more frequent label.

| Positions read | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Fixed | 12 | 8 | 7 | 6 | 4 | 3 | 2 | 1 | 1 | 0 | 0 |
| Adaptive | 12 | 8 | 6 | 4 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |

Some fixed eight-position rules make exactly one mistake on these 24 rows. Perfect agreement excludes that class on this context. The result assumes a single deterministic mapping across these histories. A random per-row strategy can produce a perfect realization, and any global feature of the active field, including a token or letter count, lies outside this query model.
