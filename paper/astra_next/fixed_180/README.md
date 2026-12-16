# Seven fixed reads require 210 equally likely histories

**No uniform support of size 180 forces error $1/6$.** Together with the [smaller-support exclusions](../seven/uniform.md), this makes **210** the exact minimum for classifiers that choose seven positions in advance. No complement pairing or class balance is assumed.

For attainment, take all ten-bit strings of weight four or six with the first bit equal to one. The remaining nine bits have weight three or five, giving $84+126=210$ strings. Any fixed choice of at most seven reads can be replaced by seven among those nine without loss of information. Every seven-bit answer with three ones admits one completion of each class. This forces $\binom{7}{3}=35$ errors, and majority makes exactly that many. Randomizing independently of the history cannot improve the minimum, by averaging over the random choices.

## Two necessary conditions

Let $X$ be the ten positions. A block $A$ is a four-set, colored low for a history whose ones are $A$ and high for one whose zeros are $A$. A block can have either, neither or both colors. Write $p_A$ for its number of colors and count blocks with this multiplicity.

Majority on seven positions errs on each history for exactly $20$ of the $120$ omitted triples. To force $1/6$, all fixed majorities must therefore make equally many errors, and changing the prediction in any one cell cannot help. This gives two tests.

1. **Counts.** At size 180 each triple must be disjoint from exactly 30 blocks. Summing over triples containing a given point or pair gives 108 and 60 blocks disjoint from it, respectively. Inclusion and exclusion gives 72, 24 and 6 blocks containing a given point, pair and triple. In general the support size must be a multiple of 30, since these counts scale proportionally. There are $12+p_A$ blocks disjoint from $A$. For any five-set $S$, the numbers contained in $S$ and in $X\setminus S$ agree, since $180-5\cdot72+10\cdot24-10\cdot6=0$.
2. **Colors.** For each color on $A$ and each omitted triple $R\subset X\setminus A$, at least one of
   $$
   (X\setminus(A\cup R))\cup\{x\},\qquad x\in R,
   $$
   must have the opposite color. The history at $A$ is the only possible majority error in this answer cell. The three displayed blocks are the only possible histories of the other class in it.

We split according to whether any block is double, meaning it has both colors.

## No doubles

Every triple has six present extensions among seven, so exactly one extension is missing. The missing blocks through a fixed pair induce a perfect matching on the other eight points. Relabel them to fix this matching. Repeatedly choose an uncovered triple and try every block through it sharing no triple with the blocks already declared missing. This gives 24 possible missing families.

For a missing block $A$, choose $z\in A$ and $x,y\notin A$ distinct. Put $T=A\setminus\{z\}$ and $Q=X\setminus(A\cup\{x,y\})$. If $Q$ is present, the three blocks

$$
Q,\quad T\cup\{x\},\quad T\cup\{y\}
$$

cannot all agree in color. Indeed, omit $\{x,y,z\}$ in the color test for $Q$. The third alternative $A$ is missing, and the other two must be present because $T$ has only one missing extension.

[The first checker](single.py) obtains 1,440 such constraints for each family. It fixes the first color by symmetry, forces the third color whenever two agree and branches on either color of an undecided block. All 24 families fail.

## A double block

Fix a double block $B$ and let $C=X\setminus B$. For each color draw a graph on $C$ with edge $e$ when $C\setminus e$ has that color. Each triple contains an edge of each graph by the color test at $B$. Each edge lies in four triples, so five edges could cover the 20 triples only if no two edges shared a vertex. That is impossible on six points. Thus each graph needs at least six edges. Together the graphs have $12+2=14$ edges.

There are 10, 105 and 660 possible labeled graphs with six, seven and eight edges, respectively. Try the pairs with sizes $(6,8)$ and $(7,7)$, marking all permutations of $C$ and swaps of the colors for each new pair. This leaves 41 representatives.

### Four rows

For $i\in B$ use one row of color sets

$$
P_i(x) \text{ on } (B\setminus\{i\})\cup\{x\},\qquad
Z_i(t) \text{ on } (C\setminus t)\cup\{i\},
$$

where $x\in C$ and $t$ is a triple in $C$. Put $p_i(x)=|P_i(x)|$ and $z_i(t)=|Z_i(t)|$. Let $D_x$ be the sum of the graph degrees at $x$ and let $u_t$ be six minus the number of graph edges inside $t$, counting both graphs. The count test gives

$$
\begin{aligned}
\sum_x p_i(x)&=4, &
\sum_{t\ni x}z_i(t)&=12+p_i(x)-D_x,\\
\sum_i p_i(x)&=D_x-2, &
\sum_i z_i(t)&=u_t.
\end{aligned}
$$

In the first line, count extensions of $B\setminus\{i\}$, then blocks disjoint from $(B\setminus\{i\})\cup\{x\}$. In the second line, compare the five-sets $B\cup\{x\}$ and $C\setminus\{x\}$, then count extensions of $C\setminus t$.

Generate all rows satisfying the first line and $p_i(x)\le D_x-2$. Use these consequences of the color test.

* For a color in $P_i(x)$, consider its opposite graph. For $y,z\in C\setminus\{x\}$ distinct, if neither $xy$ nor $xz$ is an edge, the opposite color must occur in $Z_i(\{x,y,z\})$. This omits $\{i,y,z\}$. For any triple $R\subset C\setminus\{x\}$, the opposite color must occur in some $Z_i(\{x\}\cup e)$ for a pair $e\subset R$. This omits $R$.
* For a color in $Z_i(t)$, omitting $t$ requires the opposite color in some $P_i(x)$ with $x\in t$. Omitting $B\setminus\{i\}$ requires it in some $Z_j(C\setminus t)$ with $j\ne i$. In particular
  $$
  z_i(t)+z_i(C\setminus t)\le\min(u_t,u_{C\setminus t}),
  $$
  since different colors require different opposite colors outside the row.

[The second checker](double.py) chooses all four color occurrences of $P_i$ and solves for the 40 possible color occurrences of $Z_i$ by branching on Boolean variables. It forces all remaining variables in a sum at its lower or upper attainable limit. It then joins pairs of rows to satisfy the second line of counts, checking the opposite colors across rows. The rows may repeat. Sorting their indices loses no cases because the points of $B$ can be permuted freely. Sums use base-nine digits, since four rows contribute at most eight to any coordinate.

### Finishing without assigning the other 90 blocks

Each matched quadruple specifies all colors except on blocks meeting $B$ in exactly two points. Allow both colors on each of those blocks. Simultaneously delete any allowed color at any block if some omitted triple has no allowed opposite alternative. A true solution extending the specified colors survives this operation, since it supplies its own witnesses. Apply the operation twice. Every quadruple loses a specified color.

| Graph sizes | Representatives | Rows generated | Matched quadruples | Survivors |
|---|---:|---:|---:|---:|
| 6 and 8 | 19 | 9,471 | 52 | 0 |
| 7 and 7 | 22 | 11,021 | 191 | 0 |

This excludes the double case and completes the lower bound.

## Reproduction

Run from the repository root with Python 3.11 and the standard library.

~~~sh
python3.11 -B -S paper/astra_next/seven/uniform.py
python3.11 -B -S paper/astra_next/fixed_180/single.py
python3.11 -B -S paper/astra_next/fixed_180/double.py
~~~
