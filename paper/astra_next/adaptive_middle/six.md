# Six adaptive queries require exactly 30 histories to force an error

Use the [same two weight classes and hardness definition](README.md) as at depth five. For depth six the minimum support size is **30**, without requiring balance. The [balanced construction](../adaptive_once/README.md#constructions) has five center ones and five zeros. For each single flip include two more rows by also flipping the endpoints of either of two disjoint edges on the opposite side.

Run the tree on center answers. Unless a side is exhausted, a single flip of each label still agrees with the path. If a side is exhausted, take its last queried position and follow the actual path of its single flip. By depth six at most one question on that path is spent on the opposite side. One of the two edges avoids it, so the corresponding opposite-label neighbor is indistinguishable.

The calculation below excludes 29 histories, so it also excludes smaller supports by monotonicity. Reproduce the finite steps offline with standard-library Python 3.10 or later. The [checker](six.py) imports the Boolean tree recursion and the six-vertex graph generator from [the depth-five verifier](verify.py). It directly tests the construction at depths six and seven, and tests every one-row deletion at depth six.

~~~sh
python3 -I -B -S paper/astra_next/adaptive_middle/verify.py
python3 -I -B -S paper/astra_next/adaptive_middle/six.py
~~~

## Two small restrictions

As before, choose one answer per column preserving hardness at one lower depth. These answers form the center. Disagreements are marks. We use the [small bounds](../adaptive_once/README.md#small-lower-bounds), including the fact that four rows hard at depth two must change three disjoint pairs relative to their center. All restrictions considered here extend to the original ten positions by restoring fixed bits.

**Seven bits, weights two and four.** Hardness at depth three requires at least **nine** rows. Suppose there are eight. Any six-bit child hard at depth two needs at least five rows. Its weights are one and three or two and four, so six positions of the required sign for disjoint pairs are unavailable. Thus each column has at most three marks. Some column has at least two, since otherwise the eight rows on seven positions have disjoint mark sets. These would have to be one empty set and seven singletons, contradicting the even weights.

For such a column the chosen child has five or six rows. The checker enumerates these children up to permutations of the six remaining positions, retains those hard at depth two, and tries all ways to supply the remaining rows in the other branch. It directly rules out depth-three hardness for all 93,180 candidates.

For completeness of the enumeration, take the lexicographically least row list under column permutations, sorting numerically within weights and putting lows first. Within columns with identical earlier prefixes, the next row must place ones at the lowest bit indices available in that group. Swapping a higher one with a lower zero would decrease the row without changing earlier rows. Sorting again could only decrease the list further. The checker tries all allocations among these groups, splitting the groups after each row. Repeating some equivalent children is harmless.

**Eight bits, weights two and four.** Hardness at depth four requires at least **twelve** rows. Suppose there are eleven, with center weight $t$. Each center zero has at most two marks by the preceding result. A center one has at most four by the seven-row bound at depth three.

If $t\le2$, every high marks a center zero. There are at least three highs since two tests hitting all highs would suffice, with at most one more test on a marked answer. At least ten rows mark a zero and each high needs one mark more. For $t=2$ this exceeds the twelve available marks. For $t<2$, the stronger count $11(2-t)+6>2(8-t)$ applies.

For $t\ge3$ we can rule out four marks at a center one. Its seven-row hard child on seven bits has weights one and three. The remaining chosen answers must agree with the original center. Switching a one to zero would require a hard six-bit child of weights one and three at depth two, hence at least five rows in a branch with at most four. Switching a zero to one needs four rows where at most two are available.

Such a seven-row child cannot have two or more center ones. With at most two marks per column, two such tests hit all lows. Otherwise a three-mark column must be a center one $i$, leaving a singleton low $i$ and three highs adding a perfect matching on the other six positions. A second center one $j$ needs four ones in its column, so all three outside rows contain $j$. This gives another four-row configuration centered at $j$. Their common high is $\{i,j,z\}$. Ask $z$ to isolate it. The two remaining matchings on the other four positions have a common two-vertex cover, since their union is a four-cycle or a repeated matching. Those two tests separate the remaining highs from both lows.

Thus every column has at most three marks. For $t=3$ ask the three center ones. The first two marked branches can each be solved in two further questions. For each choice of last column there must be both a low and a high omitting exactly that column among the three, or this order works. At most three rows can avoid adding any center zero, and those three required highs each add at least two. This requires at least $11-3+3=11$ additions in ten available slots.

For $t\ge4$ ask any three center ones $i,j,k$ in order. The last marked branch must include both the low $\{i,j\}$ and a high. With $k$ fixed, at least three distinct choices of the pair $i,j$ give distinct lows omitting $k$, leaving no room for the required high. This proves the bound.

## Three equal answers

Suppose 29 histories are hard at depth six. Every column has at most ten marks by the [depth-five threshold](README.md). Every pair of center ones fixed to one leaves a hard child at depth four. After the first one, switching the second to zero would leave weights three and five on eight positions. This requires at least eleven rows by the [nine-bit depth-four bound](README.md#nine-bits-weights-three-and-five), restoring a fixed zero.

Fix three center ones. If the agreeing rows $S$ are easy at depth three, then for each of these positions $i$, the rows $C_i$ disagreeing only at $i$ among the three must be hard at depth three. Thus $|C_i|\ge9$ by the seven-bit result. But $|S|+|C_i|\ge12$ by the eight-bit result. The disjoint sets require $|S|\le2$ by the first bound and $|S|\ge4$ by summing the second. Hence every such triple leaves a hard set at depth three. Complementation gives the same conclusion for three center zeros.

## Five center ones

Complement to give the center at least five ones. Choose any five of them $A$ and use the [same notation](README.md#accounting-on-five-center-ones). For each singleton $i$ or pair $ij$, the counts $l_i,h_i,l_{ij},h_{ij}$ describe lows and highs omitting precisely that subset of $A$. Again $x=\sum_i l_i$, $U=\sum_i h_i$, $V=\sum_{ij}l_{ij}$ and $C$ is $x$ plus the number of highs omitting at least one position of $A$.

Fix the other three positions of $A$ to one. If $l_i=0$ or $h_i<2$, asking $j$ and receiving one leaves a set solvable in two questions. Ask $i$ and, if needed, use one more test on the at most two rows omitting $i$. Consequently the branch $j=0$ must be hard at depth two.

This branch has weights one and three on six positions with distinguished bit $i$. Of the rows containing $i$, there are $l_j$ lows and $h_j$ highs. Of the rows omitting it there are $l_{ij}$ lows and $h_{ij}$ highs. For each $l_j$ and $h_j\le3$, the verifier enumerates the possible counts in the second group. Fix any prescribed number of other low singletons to the first available positions by symmetry. Try every choice of the high triples in both groups. Keep the componentwise minimal count pairs admitting hardness at depth two. A successful pair makes all larger pairs redundant for this lower bound.

For $h_j\ge4$ truncate at four and use a relaxation. If $l_j=1$ impose nothing. Otherwise $i=1$ is pure and $i=0$ must be hard at depth one. This requires at least one low and two highs, or three lows and one high to cover the unique high's three positions. In particular the full table confirms that **at most two lows require at least four highs** in a hard six-bit set of weights one and three at depth two.

Apply both directions of the pair test when applicable, taking componentwise maxima of the respective requirements. As in the five-query proof, sort the truncated singleton high counts separately for positions with and without singleton lows. Their sum is at most $U$. Sum the ten pair requirements allowing at most $C-x-U$ pair highs. Let $N(x,C,U)$ be the minimum pair low count thus required. The verifier uses $N(x,C,U)\le V\le29-C$. The minimum possible $C$ values are

| $x$ | 0 | 1 | 2 | 3 | 4 | 5 |
|---:|---:|---:|---:|---:|---:|---:|
| Minimum $C$ | impossible | impossible | 19 | 15 | 12 | 13 |

At center weight five, complementing exchanges $U,V$ and replaces $C$ by $29-C$. The verifier finds no two cases satisfying both bounds.

At center weight $t\ge7$, each five-subset contains at least two lows, requiring at least $2\binom{t}{5}/(t-4)\ge14$ lows. With at most fifteen highs, $C\le x+15$ excludes $x=2$. Repeating the count gives at least 21 lows, so $C\le x+8$ excludes $x=3$. Thus at least 28 lows would be required, leaving at most one high and making $C\ge12$ impossible.

## Six center ones

Write $X$ for the six ones, $Y$ for the four zeros and use the [six-position graph](README.md#the-remaining-center-has-six-ones) from the five-query proof. The $l$ lows contained in $X$ omit the edges of a simple graph $G$. There are $r$ other lows. Of the $q=29-l-r$ highs, counts $h,u,v,w$ omit respectively zero, one, two and at least three positions of $X$. We have $h\le1$ and $l\ge6$ since the minimum degree is at least two. If $h=0$, then $r\ge4$. After fixing any three positions of $Y$ to zero, all surviving highs contain the fourth. A low containing only that one member of $Y$ must survive too.

For a three-subset $P$ of $X$ fix the other three to one. The remaining problem has weights one and three on seven positions and needs at least seven rows. Summing over all 20 choices gives

$$
4l+r+20h+10u+4v+w\ge140.
$$

Indeed each edge is inside four triples, each singleton in ten, and any omission of size at least three occurs in at most one restriction.

For at least $20-r$ triples all low singletons lie in $P$. Each of these triples needs at least two highs omitting two or more members of $P$. If none does, or the only such high omits all three, asking $P$ works. If just one omits a pair, ask that pair first. On two zeros only that high and at most one low remain. On other answers the third member of $P$ suffices. Thus

$$
4v+w\ge40-2r.
$$

At each vertex $i$ use degree $d_i$, incidences $u_i,v_i$ among the $u,v$ highs, and count $r_i$ of lows omitting exactly three members of $X$ including $i$. Applying the bound on $X\setminus\{i\}$ gives

$$
k_i=\max(0,N(d_i,d_i+q-h-u_i,u-u_i+v_i)-l+d_i)\le r_i.
$$

As before, $u_i\le4$, $k_i\le r$, and $d_i+u_i+v_i+k_i\le10$. Enumerate six tuples with repetition, requiring totals $2l,u,2v$ for the first three coordinates and at most $3r$ for the fourth. The checker tries all nonnegative profiles of total size 29 meeting these tests and the displayed inequalities. The 46 survivors have $h=1$, $6\le l\le12$ and $r\le1$.

### Matching in the complement

Try one representative graph per permutation class with the stated degree and edge bounds. If $r=1$, let $R$ be a triple omitted by the extra low. If it omits more than three positions, choose any three of them. If $r=0$, skip no triple. Every $P$ other than the skipped $R$ must contain an edge, since some low must survive.

For each vertex $k$, consider the pairs $ij$ on the other five vertices absent from $G$, excluding any with $\{i,j,k\}=R$. Let $b_k$ be the size of a maximum matching of those pairs, at most two. For each such pair, take $P=\{i,j,k\}$. There is no singleton low $k$. Asking $k$ gives a pure one branch, so the zero branch must remain hard at depth two. It has at most two lows and therefore needs at least four highs. Their omissions inside $X$ must be $k$, $ki$, $kj$ or $P$.

Summing over the matching, the pairs incident to $k$ are used at most once, and singleton $k$ at most twice. When summing over all vertices a triple omission contributes at most twice, since $P$ contains at least one edge of $G$. Thus

$$
4\sum_k b_k\le 2u+2v+2w = 2(28-l-r).
$$

Of 401 graph and extra-low cases compatible with some surviving profile and containing the required edges, ten pass this test. They yield eleven combinations with profiles, all with $w=0$.

Finally fix each such graph and profile. Write $z_i=1$ for $i\in R$, zero otherwise. At a vertex the same matching argument now gives $v_i\ge b_i(4-u_i)$. Require also $d_i+z_i+u_i+v_i\le10$ and $k_i\le z_i$. This is valid even for a low omitting more than three positions, since $R$ consists of actual marks and $r_i=0$ then. The checker sums all allowed $(u_i,v_i)$ choices over the six vertices. No case attains $(u,2v)$. This finishes the exclusion of 29 histories.
