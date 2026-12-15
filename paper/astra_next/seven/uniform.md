# Fixed reads without complement pairing

Against all seven-position lookups, the smallest **uniform** test forcing error $1/6$ has **210 histories**. The [parity construction](README.md) gives 210. Here we exclude fewer than 180 using small local counts. The [separate 180 check](../fixed_180/README.md) closes the remaining case. The [paired result](paired.md) gives the larger exact threshold of 300 when every history must also appear complemented.

Encode each history by its four-set of ones for a low history or zeros for a high one. The two orientations are called colors. A block bearing both colors is double. As in the [triple count](paired.md#reduction-to-four-blocks-per-triple), count blocks with multiplicity, once per color. All fixed majorities must attain the same loss, so each triple lies in exactly $d$ blocks and the support size is $30d$. For a four-set $B$ with multiplicity $p_B$, inclusion and exclusion give $2d+p_B$ blocks disjoint from it.

For each color of $B$, draw a graph on its six remaining points. Use the edge $e$ if deleting $e$ from those six points gives a block of the opposite color. Every triple of vertices must contain an edge, or omitting that triple lets a fixed rule improve on majority. This needs at least six edges by the [graph argument](paired.md). A single block requires $2d+1\ge6$. A double block requires $2d+2\ge12$. Hence $d\ge3$ and at $d=3,4$ every block is single.

For comparison, there is a short bound for **arbitrary weights** too. Scale the total mass to 30. The disjoint mass at a block $B$ of combined mass $p_B$ is $2+p_B$. Each orientation of every supported block has at least six distinct opposite neighbors by the same graph condition. Weighting these degrees by the masses gives a sum of at least 180. Reverse the count by summing the incoming masses at each supported block. At a single block count only the opposite color, and at a double count both. For $m$ supported blocks the sum is therefore at most $2m+30$. Thus at least 75 distinct blocks are needed. The integer argument below uses uniform weights.

## What one triple can see

Fix a triple $T$, let $D=X\setminus T$ have size seven and record the colors on each $T\cup\{i\}$ for $i\in D$. Up to permuting $D$ and interchanging colors, a profile lists just the occupied extension positions. For example, LLHX has two low-only positions, one high-only position, one double and three unused.

The only further variables in the check are the colors present on blocks disjoint from $T$. Index these by triples $R\subset D$ and a color $c$, meaning color $c$ on $D\setminus R$. Apply three tests.

1. Such a variable can be present only if some extension of $T$ in $R$ has the opposite color. This follows by omitting $R$.
2. The number of present variables with $i\in R$ equals $2d+p_{T\cup\{i\}}$ by the disjoint count.
3. For each color on $T\cup\{i\}$, use the opposite-colored variables with $i\in R$ as edges $R\setminus\{i\}$ on $D\setminus\{i\}$. This is exactly the graph above. Require at least six edges and an edge in each triple. At a double with $d=5$, both graphs have exactly six edges. Every vertex has degree two, since deleting a vertex leaves at least four edges to cover all triples on five points, and the degrees sum to twelve.

## Local exclusions

[The checker](uniform.py) branches on the presence of a variable and propagates lower and upper bounds on sums of Boolean variables. If the upper bound has been reached, it sets the undecided variables in that sum to zero. If the lower bound requires all of them, it sets them to one. Inconsistent branches are discarded. The following stages use the previous exclusions.

| $d$ | Profiles excluded | Extra restrictions |
|---:|---|---|
| 3 | LLL, LLH | No doubles |
| 4 | LLLH, LLHH | No doubles |
| 5 | LXX | None |
| 5 | LLLX, LLHX | No two doubles share a triple, by exclusion of LXX |
| 5 | LLLHH | All doubles have now been excluded |
| 5 | LLLLH | No doubles, plus the condition below |

For the final row, every triple $U$ has five single extensions, either monochromatic or divided four to one. Consider $U\subset D$ such that the extensions $T\cup\{i\}$ for $i\in D\setminus U$ include both colors. These known blocks are disjoint from $U$. The extensions of $U$ cannot all have one color because a known block of that color requires an opposite extension of $U$ outside it. For the same reason the unique minority extension point cannot lie in $T$, since every known block contains $T$. Thus each color occurs among the extensions of $U$ **inside** $D$. Moreover if $D\setminus U$ has color $c$, this must be the minority color on $U$. Otherwise that block contains the unique opposite extension point. Therefore at most one extension of $U$ inside $D$ can have color $c$ in this case.

For $d=3$ the exclusions exhaust the profiles. For $d=4,5$ they leave only monochromatic triples. For a fixed pair of points, form a graph on the other eight vertices, with an edge for each block extending the pair. It is simple and $d$-regular, hence connected since each component needs at least $d+1$ vertices. Edges sharing a vertex agree in color by the triple condition. Thus all triples containing that pair have the same color. Successive one-point exchanges connect all triples, forcing a single color everywhere. That cannot resist even a constant rule.

The remaining uniform case below 210 has $d=6$. The [180-history analysis](../fixed_180/README.md) separates the cases with and without a double block.

~~~sh
python3.11 -B -S paper/astra_next/seven/uniform.py
~~~
