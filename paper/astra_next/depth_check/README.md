# Exactly which distributions resist five adaptive reads?

Use the four-set encoding of the [depth bounds](../depth/README.md). The smallest error achievable by a tree reading at most five positions per history is $11/42$ if and only if the following conditions hold.

* Every block has total mass $1/210$.
* The low fraction of each block is $p_B=a+\sum_{i\in B}w_i$ in $[0,1]$, where $\sum_i w_i=0$. The low class has probability $a$.
* For every pair of distinct positions,
  $$1\le 3a+w_i+w_j\le 2.$$

The first two conditions are necessary by the depth proof. Below, masses are in units of $1/210$. Write $w(S)=\sum_{i\in S}w_i$.

## Choosing a label

A path reads five distinct positions, with ones on $T$, zeros on $U$ and five unread positions $V$. Set $r=|T|$. For $r=2$ the low and high masses are

$$10(a+w(T))+4w(V),\qquad 5(1-a-w(U))-w(V).$$

Their difference is $5(3a-1+w(T))$. Every fixed five-set majority must be optimal, since its error already equals the bound. Taking every possible pair $T$ proves the lower inequality. Complementation sends $(a,w)$ to $(1-a,-w)$ and proves the upper inequality.

For $r=1$, say $T=\{i\}$, the low minus high mass is

$$10(a+w_i)+6w(V)-(1-p_U)
=\sum_{j\in V}(3a-1+w_i+w_j)+4(1-p_U).$$

This is nonnegative by the pair inequalities and feasibility. For $r=0$ the high mass vanishes. Complementation covers $r=3,4,5$. Thus majority is optimal on every leaf.

## Choosing the positions

Remove repeated queries and pad the tree to five distinct reads on every path. At each leaf the minority mass is linear in $a,w$ plus a constant. With all $w_i=0$ its sum over answer words is $55(1-a)+55a=55$. Substituting $w(V)=-w(T)-w(U)$, the remaining terms are

| $r$ | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| Minority mass adjustment | 0 | $-w(U)$ | $w(T)-4w(U)$ | $4w(T)-w(U)$ | $w(T)$ | 0 |

At any node querying $i$, pair the leaves below its two children by identical suffix answers. Their later positions may differ. If the other four answers have $s$ ones, the coefficients of this node's $w_i$ are $-g_s$ and $g_s$, with $g=(0,1,4,1,0)$. They cancel at every node. This proves sufficiency even with adaptive choices.

The possible class masses are exactly $1/3\le a\le 2/3$, by averaging the pair inequalities and setting $w=0$ for attainment. Additivity alone can fail even under balance. Two weights of $1/3$ and eight of $-1/12$ give feasible fractions $1/6,7/12,1$ but violate the upper bound on the first pair.

## Uniqueness of the smallest adaptive designs

At support 210, $p_B$ is binary and nonconstant. Exchanging one position shows that distinct weight levels differ by exactly one. If $h$ positions have the larger weight, their count in a four-set ranges from $\max(0,h-6)$ to $\min(4,h)$. This interval has length one only for $h=1,9$. Hence one position is fixed, as in `bit210`, up to permutation and complementation.

At balanced support 308, the [saturation bound](../depth/README.md#why-balance-forces-at-least-308-histories) forces 56 maximizing and 56 minimizing blocks. The only way to have $\binom{r}{4-h}=56$ with $0\le h\le3$ and $h+r\le10$ is $h=1,r=8$. Write the sorted weights as $x$, eight copies of $y$, and $z$. Then $x+3y=1/2$, $z+3y=-1/2$ and $x+8y+z=0$. Thus $y=0$, giving precisely `mix308` up to permutation.

## Independent checks

Run `python3.11 -B -S paper/astra_next/depth_check/check.py`. [The checker](check.py) certifies ranks using elimination modulo 13. A nonzero minor modulo 13 is nonzero over the reals. The last-read comparisons have rank at least 200, leaving at most ten dimensions. The additive functions span ten dimensions because exchanging positions separates all centered weights, and they satisfy every comparison.

The checker also verifies the leaf identities on an affine basis for $(a,w)$ and all 32 answer words. Its only inputs from the original program are the four exported schedules. It solves each decision problem by tracking the surviving copies of histories. Previously read coordinates are constant on that set and cannot split it again.
