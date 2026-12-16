# When can a fifth read remove every error?

Consider positive weights on distinct ten-bit histories with four or six ones. The target distinguishes these two classes. Call a distribution optimal at depth four if the best adaptive tree reading at most four bits per history errs with probability 1/3. All other information is fixed.

**Claim.** Among these distributions, a depth-five tree can be perfect exactly when the parity of some fixed five positions is perfect. The least support allowing this is **100 distinct histories with arbitrary weights**, or **120 with equal weights**. Thus expanding a test from 60 to 120 histories can preserve its four-read ceiling while making it easier at five reads. The [60-history test](../identification/README.md) still forces 14 mistakes at depth five.

## All distributions optimal at four

Encode a low history by its one-set $B$ and a high history by its zero-set $B$. Each $B$ has size four. Put $q(B)$ equal to 30 times the combined probability of these two orientations. The [weighted lower-bound proof](../identification/README.md) gives two necessary conditions.

1. Each orientation of $B$ has probability $q(B)/60$.
2. For every triple $T$, the sum of $q(B)$ over $B$ containing $T$ is one.

These also suffice. By counting triples through each subset, the sums over blocks containing a prescribed subset of size 0, 1, 2 or 3 are respectively 30, 12, 4 and 1. For four inspected positions $Q$ and a specified word of weight $j$, inclusion and exclusion give these masses in units of $1/60$.

| $j$ | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Low | $2+q(Q)$ | $3-q(Q)$ | $2+q(Q)$ | $1-q(Q)$ | $q(Q)$ |
| High | $q(Q)$ | $1-q(Q)$ | $2+q(Q)$ | $3-q(Q)$ | $2+q(Q)$ |

Pad each path to four distinct reads. The signed difference depends only on the answer word's weight, so even when the inspected set varies by path, the sum of absolute differences is $20/60$. Predicting the more likely class at each leaf gives error $(1-20/60)/2=1/3$. At minimum support, the 30 positive blocks have to cover the 120 triples exactly once. Every such block has weight one, so all 60 orientations are equiprobable.

## Why adaptivity cannot circumvent parity at five

For any five positions $A$, put $u_i=q(A\setminus\{i\})$ for $i\in A$. Whenever $i\ne j$ we have $u_i+u_j\le1$ because the two blocks share a triple. For $S\subseteq A$ let $p(S)$ be the total canonical weight of blocks intersecting $A$ in exactly $S$. Inclusion and exclusion give

$$
\begin{aligned}
p(\{a\}) &= 2-\sum_{i\in A\setminus\{a\}} u_i,\\
p(\{a,b\}) &= 1+\sum_{i\in A\setminus\{a,b\}}u_i,\\
p(A\setminus\{a,b\}) &= 1-u_a-u_b,\\
p(A\setminus\{a\}) &= u_a.
\end{aligned}
$$

A word with ones on $S$ has low and high masses proportional to $p(S)$ and $p(A\setminus S)$. In particular, the low mass of every pair is positive.

Suppose a perfect tree exists. Drop repeated queries and pad to five distinct reads, extending even unreachable paths arbitrarily. Follow the answers **100**. Write $a$ for the first position and $Q$ for the first four positions on this path. The fourth position is fixed before its answer arrives.

* If $q(Q)=1$, take the fourth answer **1** and let $r$ be the fifth position on that branch. For $A=Q\cup\{r\}$, all $u_i$ except $u_r$ vanish. A final **0** gives a pair of ones within $Q$. Its low mass is positive and its complementary triple has canonical weight one. This leaf cannot be correct on both classes.
* Thus $q(Q)<1$. Take the fourth answer **0**, let $r$ be the fifth position on this branch and put $A=Q\cup\{r\}$. A final **1** gives the pair $\{a,r\}$. Its high mass must vanish, so $u_a=1-u_r>0$. A final **0** gives the singleton $\{a\}$ with positive high mass $u_a$. Its low mass must vanish. Hence the four $u_i$ other than $u_a$ sum to two. Summing the six pair bounds shows every pair sums to one. All four equal $1/2$ and so does $u_a$.

With all five $u_i=1/2$, every singleton and triple has zero canonical mass. A block cannot meet $A$ in five positions. Every low word therefore has even parity on $A$, and complementing its five bits gives odd parity for every high word. Reading this same $A$ on all histories proves the converse.

## Sharp support sizes

Let $C$ be the other half of the positions. Every positive block has 0, 2 or 4 points of $A$. Each triple within either half is extended only inside that half. Its two possible extensions have weights summing to one. This forces all ten within-half blocks to have weight $1/2$.

Fix a pair $e$ of $A$. Give each edge $f$ of the complete graph on $C$ weight $q(e\cup f)$. Every vertex has weighted degree one by the triple condition. At least four edges are positive. With three edges covering five vertices, two would form a path of length two. Its endpoints would force both weights to one, violating the middle vertex's degree. There are ten choices of $e$, so at least 40 mixed blocks and ten within-half blocks occur. Doubling for orientations gives **100**. If all histories are equiprobable, the forced $1/2$ weights imply a common probability $1/120$.

To attain both bounds, label each half separately by 0 through 4 and include the ten within-half blocks as above.

| Design | Mixed weight $q(e\cup f)$ on a pair from each half |
|---|---|
| Weighted, 100 histories | One if the two label pairs coincide, $1/2$ if disjoint, zero otherwise. For a given pair, the opposite graph consists of an edge and a triangle. |
| Uniform, 120 histories | $1/2$ if both pairs have the same shorter cyclic distance modulo five, zero otherwise. The opposite graph is a five-cycle. |

Both recipes are symmetric in the halves, so the degree condition covers all mixed triples. The uniform example is a simple $3$-$(10,4,2)$ design on **60 blocks**, a class enumerated by [Radziszowski, §2](https://www.cs.rit.edu/~spr/PUBL/paper23.pdf#page=2). Neither example is a mixture of minimum-support optimal distributions. Such a mixture would require a Steiner quadruple system within the support. In one half it would have to choose exactly one of the two extensions for every triple. The five possible four-sets are pairwise constrained to have opposite selection indicators, which is impossible.

## Exact numerical check

Run the following from the repository root.

~~~sh
python3 -B -S paper/astra_next/related_update/verify.py
~~~

[The checker](verify.py) constructs each example from its rule and checks all 120 triple sums, every four- and five-position projection and the optimal adaptive losses by recursion. It also computes attainable totals of reads $R$ and errors $E$ in units of $1/120$, using the [average-cost recurrence](../stopping/README.md). A split adds the mass reaching the node to the two child read totals. Removing pairs dominated in both coordinates preserves every minimum below.

For **these two examples**, $R+10E\ge592$ and $R+12E\ge600$. The pairs $(432,16)$, $(480,12)$, $(552,4)$ and $(600,0)$ are attained. Perfect accuracy costs five mean reads. At four mean reads, a deterministic tree attains **9/10** since $E\ge11.2$ and its error total is integral. A lottery using the first and third pairs with probabilities $3/5$ and $2/5$ attains **68/75** in expectation. These calculations use only constructed histories and impose no constraint on a model that sees the entire prompt.
