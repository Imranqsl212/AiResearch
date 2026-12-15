# Independent audit of the five-query minimum

**The minimum is 19** for distinct ten-bit strings of weight four or six, classified by deterministic adaptive bit queries. The other inputs must be constant across the strings. No balance assumption is used. The argument concerns the existence of a mistake on this support.

Run `python3 -I -B -S paper/astra_next/middle_audit/audit.py` from the repository root with Python 3.10 or newer. The [checker](audit.py) has no data inputs. I derived the checks from the [proposed proof](../adaptive_middle/README.md) before inspecting its program. The main independent steps are the graph argument on nine bits, a different enumeration of triple restrictions, and a matching inequality replacing the last two searches.

## Trying to defeat the witness

Let $X$ have six vertices in two triangles and $Y$ contain the other four coordinates. Give each triangle three distinct colors $c_i\in Y$. Start with the high word $X$. For each vertex add the high obtained by moving it to its color. For each edge $ij$ include the low $X\setminus\{i,j\}$ and the high obtained by adding $Y\setminus\{c_i,c_j\}$ to that low.

The path on $X$ must hit all edges, requiring at least four questions in $X$. Just as the last edge $ij$ is hit at $i$, its low still shares all preceding answers. Its path must distinguish the vertex high for $i$ and the edge high for $ij$. This requires hitting both $\{j,c_i\}$ and $Y\setminus\{c_i,c_j\}$, disjoint from one another and from those four questions in $X$. Thus at least six queries are needed.

Fixing the first triangle's colors loses no generality. The checker minimizes mistakes over every first query recursively for each of the 24 remaining colorings. For identical color sets the minima at depths zero through six are $(6,6,5,1,1,1,0)$. With different color sets they are $(6,6,5,2,1,1,0)$. The discrepancy at depth three leaves the depth-five conclusion unchanged.

## Small restrictions

Call a set hard at depth $d$ if every depth-$d$ tree errs. For each first question choose an answer leaving a hard child at depth $d-1$. These answers form the center. Differences from it are marks. Adding distinct rows preserves hardness, and $s$ rows can be solved in $s-1$ questions by splitting. Fixed bits may be restored for lower bounds.

**Four rows at depth two.** Each column has at most one mark. Without a center row, test one mark per row of the smaller class. With a center row, test the opposite class. Hardness therefore requires a center row and three opposite rows. They need disjoint changes of at least two bits each in the same direction. Exactly six positions are available, forcing three disjoint pairs.

**Six rows at depth three are impossible.** Each column has at most two marks. With only private marks the same argument works since four disjoint pairs are impossible. Otherwise one column leaves the four-row configuration, with a low center $L$ after possible complementation. The fixed column is a one of $L$. At any zero of $L$, two additional ones give a three-three split. One additional one leaves a four-row branch with $L$, two highs and an outside row missing that fixed one. This cannot be the required four-row configuration. Both outside rows thus avoid all six zeros and the fixed one, leaving too few ones.

**Centers midway between the two weights.** Consider seven rows on eight bits at depth three, or ten on nine bits at depth four. First suppose each column has at most two marks. Each row has an odd positive number of marks. Columns marked by both classes use a low addition or a high deletion, so there are at most four such columns by counting the pairs of changes beyond the first per row.

Within a class of size $r$, match as many disjoint pairs sharing a mark as possible, say $u$. Testing each pair together and each unmatched row individually shows $r-u\ge d$, since marked branches cost at most one additional test. At equality every unmatched row must have only marks shared with the opposite class. Otherwise put it last. Two unmatched rows cannot share marks with the same opposite row either, since testing one first removes that opposite row before the last test.

On eight bits the classes therefore have sizes three and four. Call the smaller class low by complementation. Its three unmatched rows have one mark each by oddness and the four-column bound. The highs need at least seven additions in at most five positions, giving a matched pair. The two unmatched highs would need shared additions, impossible.

On nine bits, for equal classes take the center with four ones. Five low deletions force at least one matched pair and at most one is possible. The three unmatched lows are singletons, so the highs need at least eight additions and have a matched pair as well. Six unmatched singletons would need six shared columns. For unequal classes take four lows. Their singleton marks require four distinct high deletions. The six highs need ten additions, saturating five positions. Each high has one or two additions. Joining highs sharing additions gives no isolated vertex and maximum degree two, hence two disjoint edges. Unmatched highs again cannot share additions with lows.

A column with three marks on eight bits would leave the four-row configuration. This is impossible for weights three and five. For weights two and four its sole low is $\{i,u\}$, with $i$ the fixed one. The midpoint center has one further one $z$. Only one of those four rows contains $z$, so all three outside rows contain it. The four rows containing $z$ are a second configuration. Their common high with the first is $\{i,u,z,z'\}$. The second low avoids $i$ and cannot use $z'$ since that would force a fourth center one. It is $\{u,z\}$. Query $z'$ to isolate the common high. The other highs add two perfect matchings on the remaining four positions to their respective lows. Two vertices hit both matchings, finishing in three queries. On nine bits three marks would leave a seven-row child inheriting the other center answers, since switching would leave at most three rows at depth two. This is the excluded eight-bit midpoint case.

## Off-center children

We need at least eight rows on eight bits at depth three and eleven on nine bits at depth four for weights three and five. Suppose respectively seven or ten rows suffice. The maximum marks per column are respectively two or three by the preceding bounds. With low weight $a$, complement to center weight $t\le a$. Every high adds positions among the center zeros. At least three highs are needed since testing two additions covering the class would suffice.

On eight bits $a=3$. For $t\le2$ even $7(3-t)+6$ additions exceed capacity $2(8-t)$. At $t=3$ at least six rows add a position and highs add another, leaving at most four highs. Some addition covers two highs and its marked branch is pure. Cover the remaining highs first, then ask it.

On nine bits $a=3$ or $4$. For $t\le a-2$ the count $10(a-t)+6$ exceeds $3(9-t)$. At $t=a-1$ there are at most five highs, each adding at least three of at most seven positions. A first test leaves at most two uncovered by averaging. If their additions intersect, test the intersection. If disjoint, some already covered high intersects their union. Use two tests with this intersection last so at most two rows survive that marked answer.

At $t=a$ represent each high by an arbitrary edge between two additions. A two-vertex cover suffices. A three-cover works if it includes a vertex of degree three or both endpoints of an edge. Put the degree-three vertex or an endpoint last. Its marked answer is pure or has at most two survivors. A fourth question at another degree-three vertex can also follow such a triple if together they cover all edges.

For $a=4$ there are at most six highs by the 15 available addition slots. On five vertices some edge is disjoint from a nonedge. Otherwise all pairs have the same status since any two intersecting pairs have a common disjoint pair. Query outside that nonedge, placing an endpoint last.

For $a=3$ no graph search is needed.

* If a three-cover exists, it is independent. Its complement is therefore another independent cover. All degrees are at most two, counting multiplicity. The bipartite components are paths or even cycles in the simple support. All components have even order since odd paths would reduce the cover number below three. Paths of order four or six have minimum covers with adjacent vertices, impossible.
* Otherwise every triple contains an edge. If a vertex has degree three, leave two nonadjacent vertices among the other five unqueried. The first three queried vertices contain an edge. Put an endpoint third and that degree-three vertex fourth. Thus the maximum degree is two. Every path or cycle other than a triangle has independence number greater than a third of its order. Thus only two triangles are possible.

This leaves matchings, a four-cycle plus an edge, a six-cycle or two triangles. Only isolated edges may double. This gives $15\cdot8+45\cdot2+60+10=280$ labeled possibilities before imposing simplicity. A third addition in a high would let us replace an endpoint by it. This creates degree three, an isolated vertex or a path of order at least four. Thus highs add exactly the selected pairs, and distinctness excludes double edges.

At a degree-two vertex at most one low marks the column. One further test of a center one missing from that low separates it from all highs. This handles three-covers in the cycle cases. In two triangles query two vertices from each. Put a vertex with no low marks last if possible. Otherwise one of four lows marks two vertices. Include both and leave one last to remove that low earlier. In a matching, a low marking different components permits testing its marks first and third, with at most two rows left on the third marked answer. Each component must then meet three separate lows. With at most two, either put an endpoint meeting at most one low last, or both lows mark both endpoints and share a missing center one. Nine lows would be needed, but only seven remain.

## Three fixed answers

Suppose 18 rows are hard at depth five. Every column has at most seven marks by the nine-bit result. Any pair of center ones fixed to one leaves a hard depth-three restriction. After fixing the first one, the other answer at the second leaves at most seven rows of weights three and five on eight bits.

For any three center ones let $S$ agree at all three and $C_i$ disagree only at $i$ among the three. Suppose $S$ is easy at depth two. Each $C_i$ must be hard at depth two since $S\cup C_i$ is hard at depth three. The projected weights two and four on seven bits exclude the four-row configuration, so $|C_i|\ge5$ and $|S|+|C_i|\ge7$. Only two sizes of $S$ fit.

* With two rows, two branches have size five. If the third has six, fix its omitted position to one. If all have five, fix a position where the unaccounted row disagrees. Either way two five-row branches together with $S$ must form a hard depth-four restriction.
* With three rows all branches have size five and every pair with $S$ must be hard.

To enumerate a five-row branch, first normalize one low and one high by their intersection size zero, one or two. Try every other three rows. Expanding the four hard shapes by coordinate permutations gives 1,470 labeled branches. Separately enumerate the orbits of $S$ on weights one and three. For one representative per orbit try every labeled branch. This retains all relative alignments. Append one column per branch, zero only for that branch, and test by direct decision-tree recursion. Allow repeated projected branches.

| Size | All orbits of $S$ | Retained | Labeled extensions | Pairs | Hard pairs | Compatible triples |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 6 | 4 | 14 | 53 | 0 | 0 |
| 3 | 22 | 20 | 130 | 728 | 4 | 1 |

Extension counts here fix $S$ first. The unique triple has column sums $18,9,9,9,6,6,6,13,13,13$. A nine-nine split defeats it. Thus every such triple leaves a hard depth-two problem. Complementation gives the same conclusion for three center zeros.

## Five-position counts in closed form

Complement to have at least five center ones. Choose five of them as $A$. Index rows by the exact subset omitted from $A$. Let $x,U,V$ count singleton lows, singleton highs and pair lows. Let $C$ equal $x$ plus the number of highs omitting at least one position. We have $V\le18-C$. A singleton omission has at most one low. Call its position protected if it has both classes.

Fix three positions of $A$ to one, leaving $i,j$. If $i$ is unprotected, asking $j$ gives a one branch solved by asking $i$. Thus the zero branch must resist one question.

* If neither is protected, both classes must occur at the pair omission, or asking $i$ works. If a singleton high is absent at either endpoint, orient it as $j$. With just one pair high, the three positions it adds outside $A$ require three pair lows to cover them, or one test isolates that high.
* If only $j$ is protected with just one singleton high, its two additions likewise require two pair lows unless a pair high is present.

Let $a,b$ count protected positions with one or at least two singleton highs, respectively. Write $g=5-a-b$, $D=\binom g2$. Unprotected positions with singleton highs number at most $p=\min(5-x,U-a-2b)$. Pay one low and one high on each of $D$ pairs. At least $ga+D-\binom p2$ pairs require either another high or two additional lows. With $s=C-x-U-D$ highs left, this implies

$$
V\ \ge\ D+2\max\left(0,ga+D-\binom p2-s\right).
$$

Minimize over nonnegative $a,b$ with $a+b\le x$, $p,s\ge0$. Call the result $N(x,C,U)$. There are 220 passing triples with $N\le18-C$. For $x=0,1$ none pass. For $x=2,3,4,5$ minimum $C$ is $9,9,8,9$ respectively.

With exactly five center ones, complement and use the other five. The new $C,U,V$ are $18-C,V,U$. No two passing triples permit both inequalities. For center weight $t\ge7$, every five-subset contains two lows, requiring at least $2\binom t5/(t-4)\ge14$ lows by double counting. At most four highs remain, so $C\ge8$ forces four lows per subset, requiring at least 28.

## Six center ones without searching for covers

Let $X$ be the six ones, $Y$ the other four positions. The $l$ lows contained in $X$ omit pairs defining a graph $G$. Let $r$ count other lows and $h$ indicate whether the center high occurs. There are $H=18-l-r-h$ noncenter highs.

For $A=X\setminus\{i\}$ we have $x=d_i$, the degree in $G$, and $C\le d_i+H$. Minimize $N$ over passing entries at that $x$ and cap, obtaining $B_i$. A missing entry excludes the case. Exactly $l-d_i$ internal lows are pair lows on $A$. An outside low contributes at most three times over the six choices, since it needs exactly three omissions in $X$, including $i$. Hence

$$
\sum_i\max(0,B_i-l+d_i)\le3r.
$$

If $h=0$, fix any three members of $Y$ to zero. All remaining highs contain the fourth. A low must also contain it or one question suffices. This needs four distinct outside lows. Even allowing all sorted degree sequences with degrees two through five and sum $2l$, only four profiles with $r\ge4$ pass the caps and all violate the sum.

For $h=1$ let $F$ be the complement of $G$, with $m$ edges and $t$ triangles. For each triple $P$ fix $X\setminus P$ to one. Remaining lows are singletons. A singleton $i$ in $P$ is missing iff $P\setminus\{i\}$ is an edge of $F$. An outside low survives in at most one such problem. Each triangle needs one, so $r\ge t$ and $H\le2+m-t$.

Represent a surviving noncenter high by its nonempty omission mask $W\subseteq P$. A missing singleton $i$ requires a mask containing $i$, since asking $i$ gives a pure one branch. Without an outside low, at least two such masks are needed, or a single high is isolated by one added position in $Y$. Two missing singletons require a mask containing both, or asking both suffices.

Replace triple masks, which help only their own triple, as follows.

* Outside triangles, replace each by the set of missing singletons, discarding empty sets. Where an outside low survived, add one such set to restore double coverage if needed.
* At a triangle, if a triple mask exists, replace all copies by its three pairs. Otherwise all pairs already occur. This costs at most two extra masks.

This uses at most $H+r+t=2+m+t$ singleton and pair masks. Let their multiplicities be $y_i,z_{ij}$. For every edge $jk$ of $F$ away from $i$ we need $y_i+z_{ij}+z_{ik}\ge2$. Every vertex $j$ sharing an $F$-neighbor with $i$ forces $z_{ij}\ge1$. Write $R_i$ for these vertices, excluding $i$.

After paying those forced pairs, add the requirements over any matching $M$ of at most two edges of $F$ avoiding $i$. Each residual pair multiplicity occurs at most once and $y_i$ at most twice. Hence

$$
2y_i+\sum_{j\ne i}z_{ij}
\ \ge\ |R_i|+\max_M\sum_{e\in M}|e\setminus R_i|.
$$

Summing the left sides counts every mask twice. The checker tries all $2^{15}$ labeled graphs. Of 12,068 with minimum degree at least two in $G$, 9,422 pass the caps at $H=2+m-t$. On every one the summed right side exceeds $2(2+m+t)$ by at least two. This contradiction rules out 18 rows, hence all smaller sizes by padding. At the witness graph, $F$ is complete bipartite with parts of size three. The bound requires twelve masks and the construction supplies exactly twelve.
