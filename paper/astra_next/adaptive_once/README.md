# Forcing one error from an adaptive reader

A history is a ten-bit word. Its label indicates whether its weight is four or six. Let $m_d$ be the fewest distinct histories on which **every deterministic decision tree using at most $d$ adaptive bit queries makes at least one mistake**. A query may depend on all previous answers. Positions may vary across paths. All other information is constant.

| Query budget $d$ | Lower bound | Construction | Low + high in construction |
|---:|---:|---:|---:|
| 1 | **3** | **3** | 1 + 2 |
| 2 | **4** | **4** | 1 + 3 |
| 3 | **7** | **7** | 1 + 6 |
| 4 | **10** | **10** | 5 + 5 |
| 5 | **19** | **19** | 6 + 13 |
| 6 | **30** | **30** | 15 + 15 |
| 7 | **50** | **50** | 25 + 25 |
| 8 | **98** | **98** | 49 + 49 |

The [five-read construction and proof](../adaptive_middle/README.md) and its [independent audit](../middle_audit/README.md) sharpen the earlier bounds of 15 and 20. With balance, the 20-row construction below is optimal by parity. See also the [short export](../depth_lab/compact.md). Separate exclusions now also establish the minima at [six](../adaptive_middle/six.md) and [seven](../adaptive_middle/seven.md). The [alternative argument at six](../middle_audit/six.md) and [counting proof at seven](../middle_audit/seven.md) provide cross-checks. At eight reads, the [fixed-position minimum](../eight_min/README.md) is 24. Allowing adaptivity increases the exact requirement to 98 even though the latter construction is balanced. Nine bits always suffice since a gap of two cannot be hidden by one bit. These are support-size statements for a single forced mistake. They measure neither a model's behavior nor a worst-case error rate.

## Verification

From the repository root run these offline checks with Python 3.10 or later. They require only the standard library.

~~~sh
python3 -I -B -S paper/astra_next/adaptive_once/witness.py
python3 -I -B -S paper/astra_next/adaptive_once/critical.py
python3 -I -B -S paper/astra_next/adaptive_once/middle.py
python3 -I -B -S paper/astra_next/adaptive_once/audit.py
~~~

[The witness check](witness.py) directly minimizes perfect classification depth over all splitting columns at each surviving set. It confirms exact depth $d+1$ for each original construction, including the balanced set of 20 at depth five. The [eight-read exclusion](eight.md) and [intermediate bounds](middle.md) give the reductions and reproducible finite checks. The hand proofs below do not depend on the search used to find examples.

The [additional audit](audit.py) compares the hole rule to direct decision trees on all 32,768 five-bit supports for weights one and three. It also checks every selected child of the small seven-bit catalog and retests the compressed count tables by scanning both label budgets. This shares the count inequalities and the six-bit enumeration with the lower-bound checker.

## Constructions

For $d=1,2,3$, take a single weight-four row and form each high row by adding a pair from its six zeros. Use two disjoint pairs, three disjoint pairs, or the edges of two disjoint triangles, respectively. Along the low row, the queried zeros must hit every edge. The minimum numbers required are two, three and four.

For $d=4$ through 8, let the center have five ones on $A$ and five zeros on $B$. Include all ten single-bit flips. For each $i$ in one part, also flip it together with each edge of a graph on the other part. Use both directions.

| Budget | Graph on the other five positions |
|---:|---|
| 4 | Empty |
| 5 | One edge |
| 6 | Two disjoint edges |
| 7 | A triangle and a disjoint edge |
| 8 | Complete graph, with the exception below |

At depth eight distinguish one position in each part. For a distinguished $i$, keep only the four edges touching the opposite distinguished position. This gives $10+2(4\cdot10+4)=98$ rows.

Run any proposed tree on the center answers, which need not themselves be a history. Stop at its leaf or budget. Repeated queries can be removed. If neither part was exhausted, a single flip in either part still agrees with this path.

Otherwise suppose $A$ is exhausted first, exchanging parts and complementing if necessary. Let $i$ be its last queried position. Follow the actual history obtained by flipping $i$ alone. At most $d-5$ queries are in $B$ along that path. For ordinary $i$, the graph needs $d-4$ vertices to hit all its edges, so some edge avoids the queries. The corresponding triple flip has the opposite label and agrees with every answer.

Only the depth-eight case with distinguished $i$ remains. On the original center path, consider the **fourth** query in $A$, at an ordinary position $r$. At most three positions of $B$ were queried before it, since $A$ is exhausted by step eight. Answer zero at $r$. Let $k\ge2$ be the number of untouched positions of $B$. The unqueried positions are $i$ and these $k$ positions. The surviving low projections include every singleton. Flipping $r$ alone leaves $i$, and flipping $r,i,j$ leaves any remaining $j$ in $B$, including its distinguished position. The high projections include $i$ together with every pair of the $k$ positions, by the rule at $r$.

This subproblem needs at least $k$ queries. If $i$ is asked, answer one and the remaining problem contains the all-zero word against every pair on $k$ positions. If another position is asked, answer zero and reduce $k$ by one. At $k=2$ the sole high triple cannot be separated from all three singletons by one question. Only $k-1$ queries remain, proving the claim.

## Small lower bounds

Call a set **hard at depth $d$** if it forces an error. Adding rows preserves hardness. A mixed set of $s$ distinct words can always be classified in $s-1$ queries by splitting recursively. This gives the first two lower bounds. More generally, hardness at positive depth means that for every first position at least one answer leaves a set hard at depth $d-1$. Choose one such answer per position and call the resulting bit vector the center. A row has a mark wherever it differs from that center.

If each column has at most one mark, the rows' mark sets are disjoint. Without a center row one can test the smaller label class by querying one marked position per row. With a center row, test just the opposite class. Thus four rows requiring three queries must have a center row and three opposite rows. Each opposite row must change at least two positions in the direction of the weight difference. Those three disjoint pairs use all six available positions of that sign.

**Depth three.** Suppose six rows are hard. Every column has at most two marks since four rows must remain. With at most one per column the preceding argument suffices. Otherwise a column with two marks leaves the four-row configuration above. After complementing if needed, its center is a low word $L$ and its three highs add disjoint pairs on the six zeros of $L$. The initial column is a one of $L$.

At any zero of $L$ the four rows have one one and three zeros. A fifth or sixth row contributing a one here would force a split of three versus three or two versus four. In the latter case the four rows answering zero contain at least two highs. They would need a high center with three low neighbors, impossible. Hence both outside rows must avoid all six zeros and also the initial one, leaving only three possible ones. This contradicts the prescribed weights.

**Depth four.** Suppose nine rows are hard. The depth-three bound limits marks to two per position. Each minority answer can be resolved with one further query. If three marked columns cover a whole label class, testing them in turn suffices in four queries. Complement to make center weight $t\le5$.

For $t\le4$, the $q$ highs each have a mark among the $10-t$ center zeros, so $q\ge4$. If $t\le3$, those zeros receive at least $9(4-t)+2q>2(10-t)$ marks. At $t=4$, all rows except a possible center row mark a zero, and each high marks at least two. Thus $8+q\le12$, forcing $q=4$. Eight high marks on six positions give a pair of highs covered together. Two more columns cover the others.

At $t=5$ there is no center row. Both classes have at least four members. Call the smaller class low by complementation. No two of these four can share a mark, since then three columns cover the class. Each low mark must be shared with a high. A private mark would let us test the other three lows and then isolate the last one. Marks shared across classes cost at least one **extra pair** of changes. More precisely, a low needs one deletion plus matched additions and deletions, and a high needs one addition plus matched deletions and additions. Every cross-class column uses one low addition or high deletion. There are at most $\lfloor(20-9)/2\rfloor=5$ such columns. Four odd positive low mark counts summing to at most five must all equal one.

Consequently the five highs need at least nine additions, none shared with a low. Two highs share a marked column. Test it and test two more columns to cover two more highs among the three remaining. If a high remains, one of its addition marks now isolates it. This uses at most four queries, including one further question on any earlier marked branch. The contradiction proves $m_4=10$.
