# A sharp fixed-read result for complement pairs

Keep both orientations of every chosen four-set and weight all histories equally. Within this class, forcing error $1/6$ against every **fixed** seven-position rule requires **300 histories**, attained by [pair300](README.md). Allowing adaptive rules raises that minimum to 420 by the constant combined mass condition. The lower bound of 300 here depends on both assumptions. The parity example in the [main note](README.md) uses 210 histories without pairing.

## Reduction to four blocks per triple

Let $n$ be the number of chosen four-sets, called blocks. As in the adaptive proof, every seven-position majority must miss exactly one sixth of the histories. Thus exactly $n/6$ blocks avoid each omitted triple. For a set of size $s=1,2$, sum these counts over triples containing the set. Each block avoiding the set appears $\binom{6-s}{3-s}$ times. The numbers of blocks avoiding a point and a pair are $3n/5$ and $n/3$. By inclusion and exclusion the numbers containing a specified point, pair or triple are respectively $2n/5$, $2n/15$ and $d=n/30$. In particular $d$ is an integer and there are $60d$ histories.

For every chosen block $B$, form a graph on the six other points $D$. Put an edge at a pair $e$ if $D\setminus e$ is chosen. The number of edges is the number of blocks disjoint from $B$, which is $2d+1$ by inclusion and exclusion. Every three vertices must contain an edge. Otherwise omitting those three positions leaves one orientation of $B$ misclassified by majority with no matching history of the other class, and a fixed rule can improve.

Such a graph has at least six edges, since the 20 triples each need an edge and every edge belongs to only four triples. Five edges would require each triple to contain exactly one, so no edges could share a vertex. This excludes $d\le2$.

Every graph on six vertices has at least two triples that are triangles or independent sets. In fact, the number of other triples is $\tfrac12\sum_v \deg(v)(5-\deg(v))\le18$, by counting incident edge and nonedge pairs. Here no triple is independent. If $d=3$, the 90 graphs would therefore contribute at least 180 triangles. But a triangle $R$ in the graph of $B$ determines a triple $T=D\setminus R$ with all three extensions $T\cup\{r\}$ for $r\in R$ chosen. These are its only extensions. Thus $T$ recovers $R$ and then $B$, allowing at most 120 triangles. This excludes $d=3$.

## A finite exclusion at $d=4$

The **omitted** blocks would form a family $M$ with exactly three extensions of each triple $T$. Call the set of three extension points $E(T)$. Necessarily

$$
X\setminus (T\cup E(T))\in M,\qquad X=\{0,\ldots,9\}.
$$

Otherwise $E(T)$ is an independent triple in the graph of the chosen complementary block. The following enumeration shows that no such $M$ exists. It suffices to enforce this condition for triples meeting just two designated points $u,v$ in at least one point.

Use the other eight points as a vertex set $V$. For a pair $e$ in $V$, draw an edge when $\{u,v\}\cup e\in M$. Every vertex has degree three from the extension count for triples through $u,v$. Write $A$ for the family of triples in $V$ that form a block in $M$ with $u$, and $B$ for the corresponding family for $v$.

1. Generate all graphs of degree three, keeping one per relabeling. For each graph generate the possible families $A$. Each pair $e$ lies in two triples of $A$ if it is an edge and three otherwise. These are also the options for $B$.
2. For the triple $\{u\}\cup e$, remove from $V\setminus e$ every vertex extending $e$ to a triple of $A$. If $e$ is an edge, $v$ was also an extension, so the four remaining vertices must form a block in $M$. Otherwise the three remaining vertices must form a triple in $B$. Apply the same test interchanging $A$ and $B$.
3. For each vertex $i$, the triple $\{u,v,i\}$ forces the four vertices outside $i$ and its neighbors to form a block in $M$. Combine all forced blocks within $V$, counting identical blocks once. For each triple in $V$, count these blocks containing it and add its membership indicators in $A$ and $B$.

Every compatible pair forces some triple into at least four blocks. Rows below correspond to the six graph types, ordered by their distinct counts of possible families. Pairs are unordered and may repeat a family.

| Possible families | Pairs with maximum count 4 | Pairs with maximum count 5 |
|---:|---:|---:|
| 3192 | 36 | 180 |
| 4704 | 0 | 0 |
| 5504 | 2 | 2 |
| 5862 | 12 | 12 |
| 6184 | 8 | 0 |
| 6280 | 0 | 0 |

[The checker](paired.py) assigns all remaining neighbors of each vertex in turn and marks all permutations of each new graph. For the family equations it includes or excludes an undecided triple, forcing the choices for a pair whenever all or none of its remaining triples must be taken. Intersecting lists of family indices implements the compatibility test. These steps exhaust the options without relying on any design catalogue or external solver.

~~~sh
python3.11 -B -S paper/astra_next/seven/paired.py
~~~

This rules out $d=4$. At $d=5$ the graph condition holds automatically since each triple has at most two excluded extensions. The construction and direct projection check in [verify.py](verify.py) attain the bound.
