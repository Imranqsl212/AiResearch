# Five adaptive queries require exactly 19 histories to force an error

Consider distinct ten-bit words. Low words have weight four and high words have weight six. The label is the weight class. For a deterministic binary decision tree, the next queried position can depend on all previous answers. Call a set **hard at depth $d$** if no such tree of depth at most $d$ labels all its words correctly.

**The minimum size of a set hard at depth five is 19.** This counts histories, with no balance constraint. The witness has six lows and thirteen highs. The lower bound uses a finite calculation. Neither part uses model outputs.

Run the [offline verifier](verify.py) from the repository root with standard-library Python 3.10 or later.

~~~sh
python3 -I -B -S paper/astra_next/adaptive_middle/verify.py
~~~

## Construction

Take a set $X$ of six positions and split it into two disjoint triangles. Let $Y$ be the four remaining positions. Give the vertices of each triangle distinct colors from $Y$. Write each word as its set of ones. Include the following words.

| Role | Word | Multiplicity |
|---|---|---:|
| Low for each edge $ij$ | $X\setminus\{i,j\}$ | 6 |
| Center high | $X$ | 1 |
| High for each vertex $i$ | $(X\setminus\{i\})\cup\{c_i\}$ | 6 |
| High for each edge $ij$ | $(X\setminus\{i,j\})\cup(Y\setminus\{c_i,c_j\})$ | 6 |

On the path of the center high, the queried vertices of $X$ must hit every edge. This takes at least four vertices. Let $i$ be the first query completing this cover and let $ij$ be an edge still unhit just before it. The low for $ij$ follows this path through the **question** at $i$, giving the other answer there. At least four questions from $X$ have been used, none at $j$.

To separate this low from the vertex high at $i$, its path must intersect $\{j,c_i\}$. To separate it from the edge high for $ij$, the path must also intersect $Y\setminus\{c_i,c_j\}$. These sets are disjoint and neither intersects the four questions just counted. Thus at least six questions are needed. As a separate check, the verifier minimizes the sum of the two child errors over every splitting position. The two triangles in this witness use the same three colors. The minimum numbers of mistakes at depths zero through six are $6,6,5,1,1,1,0$. Using different sets of three colors changes the depth-three entry to two. The [independent audit](../middle_audit/README.md) checks all 24 second-triangle colorings after fixing the first.

## Starting the exclusion

Suppose 18 words are hard at depth five. This suffices because adding distinct words preserves hardness. In any hard set of positive depth, for each position choose an answer leaving a hard set one depth lower. These answers define a center, which need not itself be a row. A mark is a disagreement with the center. Complementing all bits exchanges the two labels and lets us assume the center has at least five ones.

We use the [small support bounds](../adaptive_once/README.md#small-lower-bounds) of 3, 4, 7 and 10 at depths one through four. They apply inside restrictions since restoring the fixed bits adds no useful question. Four rows hard at depth two consist of a center and three rows of the opposite label changing disjoint pairs in the required direction. Any $s$ distinct rows can be solved in at most $s-1$ questions by repeatedly splitting. Two other ingredients are the [middle-center exclusions](../adaptive_once/middle.md#two-restrictions-near-the-middle-weight) for seven rows on eight bits at depth three and ten rows on nine bits at depth four. These exclusions apply when the center weight is one above the low weight.

### Eight bits, weights three and five

Hardness at depth three requires at least **eight** rows. Suppose there are seven. Each position has at most two marks. Otherwise a hard four-row child would need six available positions of one sign, impossible for either child on seven bits. Center weight four is excluded above. Complement to weight $t\le3$.

If two positions among the center zeros hit all highs, query them in turn. Any marked branch has at most two rows, so three questions suffice. Thus there are $q\ge3$ highs. For $t\le2$ the required $7(3-t)+2q$ additions exceed $2(8-t)$. For $t=3$ at least six rows need an addition, and each high needs another, so $6+q\le10$.

Represent each high by two of its additions among five positions. Some vertex occurs twice. Reserve it for last and use at most two earlier tests to cover the remaining highs. Its marked branch is pure since it has at most two marks. This solves the set in three questions.

### Nine bits, weights three and five

Hardness at depth four requires at least **eleven** rows. Suppose there are ten. Each position has at most three marks. Center weight four is excluded above. After possible complementation, write $a\in\{3,4\}$ for the low weight and $t\le a$ for the center weight. We again need $q\ge3$ highs since a marked answer takes at most two further questions to resolve.

For $t\le a-2$, the required $10(a-t)+2q$ additions exceed $3(9-t)$. For $t=a-1$ the same count gives $q\le5$. Each high has at least three additions among at most seven positions. A first test can hit all but at most two highs by averaging. If two remain and their addition sets intersect, one more test hits them both. If disjoint, their union has size at least six, so a high already covered intersects this union. Cover the remaining two, using an intersection with that earlier high for the third test. Its marked branch has at most two surviving rows. This fits four questions.

For $t=a$, choose a pair of additions from each high as an edge. When $a=4$ there are at most six highs since $9+q\le15$. On five vertices there is an edge disjoint from a nonedge. Otherwise every pair disjoint from an edge would itself be an edge, forcing completeness since two intersecting pairs have a common disjoint pair. Test the three positions outside the nonedge, placing one endpoint of the selected edge last. The last marked branch again has at most two rows.

When $a=3$, the verifier's graph check generates all multigraphs on six labeled vertices with at least three edges and maximum degree at most three. It excludes the following cases.

* A two-vertex cover suffices directly.
* A three-vertex cover containing a degree-three vertex or both endpoints of an edge suffices. Put the degree-three vertex or an endpoint last. Its marked branch is pure or has at most two survivors.
* The same three tests can be followed by a fourth at a degree-three vertex if together they cover all edges. The fourth marked branch is pure.

Of the 280 surviving multigraphs, none permits a high to have a third addition. For any selected edge $uv$ and possible third addition $z$, the two replacements of $uv$ by $uz$ and by $vz$ must **both** give surviving graphs, since the initial choice was arbitrary. The verifier checks every replacement. Thus highs are exactly the center plus a pair. Distinctness makes the graph simple.

The 130 remaining labeled simple graphs are perfect matchings, a four-cycle plus a disjoint edge, a six-cycle or two triangles. The verifier checks the corresponding degree sequences and adjacency of the two leaves in the five-edge case. At a degree-two vertex at most one low marks the position. One further test at a center one missing from that low separates it from all highs. Thus either cycle case has a three-vertex cover ending at a degree-two vertex and fits four questions.

For two triangles, use two vertices of each. Choose the last vertex without a low mark if possible. If every vertex has a low mark, one of the four lows marks two vertices. Include both in the cover and put one last, after the other has removed that low. The final marked branch is pure.

For a matching, no low can mark vertices from different edges. Otherwise test such vertices first and third in a three-vertex cover, leaving at most two rows in the last marked branch. Each edge needs at least three distinct lows marking its endpoints. If there are at most two, either some endpoint has at most one low and can go last, or both lows mark both endpoints. In the latter case both lows miss at least two of the three center ones. Their common missing position separates them from the high after the last test. Three edges would therefore require nine lows when only seven are available.

## Three equal center answers preserve hardness

In the 18-row problem each column has at most seven marks by the nine-bit bound. We claim that **any three center ones**, fixed to one, leave a hard set at depth two. Complementation will give the same claim for center zeros fixed to zero.

First fix one of these positions to one, leaving a hard set at depth four. At a second position a zero branch has at most seven rows and weights three and five on eight bits. It cannot be hard at depth three by the eight-bit bound. Thus every pair fixed to one leaves a hard set at depth three.

Write $S$ for the rows agreeing at all three positions and $C_i$ for those disagreeing just at position $i$ of the three. These sets are disjoint. Suppose $S$ is easy at depth two. Then each $C_i$ must be hard there, because $S\cup C_i$ is hard at depth three. The remaining seven positions in $C_i$ have weights two and four, precluding a four-row disjoint-pair configuration. Hence $|C_i|\ge5$ and $|S|+|C_i|\ge7$. With only 18 rows this leaves two cases.

* If $|S|=2$, two of the $C_i$ have size five and the third has size five or six. Some pair of size-five sets together with $S$ must be a whole hard nine-bit child at depth four. Indeed if all three have size five the one extra row agrees at at most one of the three positions. If one has size six, fix its omitted position to one.
* If $|S|=3$, all three $C_i$ have size five, and each pair together with $S$ must be a whole hard nine-bit child.

The verifier's triple check tests these small cases as follows. All sets below are represented by their projections on the seven other positions.

1. Generate all five-row $C$ of weights two and four, lows first. Within columns with identical prefixes any choice of the next row having the prescribed number of ones in that group is equivalent. Try every allocation and split each group by the new row. Discard sets easy at depth two. Deduplicate by taking the smallest sorted column list over row permutations within classes. Four shapes remain.
2. For each shape try every $S$ of size two or three with weights one and three. Append zero to $C$ and one to $S$. Keep unions hard at depth three on eight bits. For each equivalence class of $S$ under coordinate permutations, choose a single representative. Apply **all** permutations taking each $S$ to this representative and keep every resulting $C$. This preserves relative positions when joining two sets.
3. Try unordered pairs of these $C$ sets with repetition, appending $10,01$ to them and $11$ to $S$. Test depth four directly. For size three, try triples with repetition whose three pairs all passed. Reinsert the three omitted columns and test depth five directly.

| Size of $S$ | Extensions in step 2 | Classes of $S$ | Pairs | Hard pairs | Compatible triples |
|---:|---:|---:|---:|---:|---:|
| 2 | 4 | 4 | 53 | 0 | — |
| 3 | 173 | 20 | 728 | 4 | 1 |

The sole compatible triple gives an 18-row set with a nine-versus-nine split. Neither branch can be hard at depth four. This proves the claim. All hardness tests use the defining recursion over splitting columns, taking mixed labels as the depth-zero condition.

## Accounting on five center ones

Choose any five center ones $A$. For a singleton $i$ or pair $ij$ in $A$, write $l_i,h_i,l_{ij},h_{ij}$ for the counts of lows and highs omitting **exactly** that subset of $A$. A low counted by $l_i$ is uniquely determined. Call $i$ protected if $l_i h_i>0$.

For each pair $i,j$, fix the other three positions of $A$ to one. This restriction is hard at depth two. If $i$ is unprotected, ask $j$. Its one branch is solved by asking $i$, so its zero branch must be hard at depth one. The latter consists of rows indexed by $j$ and $ij$. The following table lists necessary lower bounds on the pair counts. At least one alternative in the applicable row must hold componentwise.

| Condition | Minimum $(l_{ij},h_{ij})$ |
|---|---|
| Both protected, or a protected position has at least two singleton highs | $(0,0)$ |
| Exactly one protected, with one singleton high | $(2,0)$ or $(0,1)$ |
| Neither protected, both singleton high counts positive | $(1,1)$ |
| Neither protected, some singleton high count zero | $(3,1)$ or $(1,2)$ |

For the second row let $j$ be protected. Without a pair high, the unique singleton high has two ones outside $A$. To avoid solving by one of those tests, the pair lows must cover both positions, one apiece. For the last two rows, asking $i$ after $j=0$ would work if either pair count vanished, since $j$ is unprotected too. If $h_j=0$ and only one pair high exists, all three of its ones outside $A$ must be covered by pair lows.

Write $x=\sum_i l_i$, $U=\sum_i h_i$, $V=\sum_{ij}l_{ij}$ and $C=x+q-z$, where $q$ counts all highs and $z$ counts highs containing $A$. For each $x,C,U$ compute $N(x,C,U)$, a lower bound on $V$.

* Enumerate the singleton high counts, truncated at two where the singleton low is present and at one elsewhere. Sort within the two groups. The truncated total must be at most $U$.
* Sum the alternatives over the ten pairs, allowing at most $C-x-U$ pair highs. Minimize the total pair lows. Use infinity if there is no choice.

The verifier keeps only cases with $N(x,C,U)\le18-C$. At $x=0,1$ there are none. At $x=2,3,4,5$ the least possible $C$ values are respectively $9,9,8,9$.

If the center has exactly five ones, apply this test again after complementing. The other five positions are now center ones. The new $(x,C,U,V)$ is $(z,18-C,V,U)$. No two passing cases with complementary $C$ values meet both bounds on the pair lows. This is the verifier's five-position check.

If the center has $t\ge7$ ones, each of its five-subsets contains at least two lows. Each low contained in the center appears in $t-4$ such subsets. This requires at least $2\binom{t}{5}/(t-4)\ge14$ lows, leaving at most four highs. But $C\ge8$ then requires at least four lows in each five-subset, giving at least 28 lows.

## The remaining center has six ones

Let $X$ be those six positions, with complement $Y$. Each low contained in $X$ omits a pair. These pairs form a simple graph $G$ on $X$ with $l$ edges. Let $r$ count the remaining lows, so there are $q=18-l-r$ highs. Let $h,u,v$ count highs omitting respectively zero, one or two members of $X$. Thus $h$ is zero or one.

### Counting the possible restrictions

At position $i\in X$ write $d_i$ for its degree, and $u_i,v_i$ for the numbers among the $u,v$ highs that omit $i$. Let $r_i$ count lows omitting exactly three positions of $X$, one of them $i$. For $A=X\setminus\{i\}$ the five-position quantities are

$$
x=d_i,\qquad C=d_i+q-h-u_i,\qquad U=u-u_i+v_i,\qquad V=l-d_i+r_i.
$$

Thus $k_i=\max(0,N(x,C,U)-l+d_i)$ is a lower bound on $r_i$. We have $k_i\le r$, $u_i\le4$ (the added position lies in $Y$), and $d_i+u_i+v_i+k_i\le7$ by the mark bound. Also

$$
\sum_i(d_i,u_i,v_i)=(2l,u,2v),\qquad \sum_i k_i\le3r.
$$

The profile check tries all nonnegative $l,r,h,u,v$ with $l\le15$, $h\le1$ and sum at most 18. For each it lists the allowed single-position tuples, choosing six with repetition by minimizing the sum of $k_i$ for the prescribed three totals. This relaxation ignores whether the choices actually fit together on one graph. Every surviving case has $6\le l\le13$.

| $h$ | $r=0$ | $r=1$ | $r=2$ | $r\ge3$ |
|---:|---:|---:|---:|---:|
| 0 | 188 | 91 | 21 | 0 |
| 1 | 59 | 4 | 0 | 0 |

If $h=0$, fix any three members of $Y$ to zero. Every surviving high must contain the fourth member of $Y$. Some surviving low must also contain it, or this test separates the labels. This requires four distinct lows outside $X$, contradicting $r\le2$. We have $h=1$ and $r\le1$.

### A small covering check

For each three-subset $P$ of $X$, fix $X\setminus P$ to one. The remaining problem is hard at depth two, with lows of weight one and highs of weight three on $P\cup Y$.

* A low singleton $i\in P$ occurs exactly when $P\setminus\{i\}$ is an edge of $G$. If $r=1$, the extra low can contribute a singleton in $Y$ for at most one $P$. Allow it for a chosen $P$ even if it would never survive. Adding a low preserves hardness.
* The center high contributes $P$. Each other surviving high omits some nonempty $W\subseteq P$ and adds $|W|$ positions of $Y$. Count these highs by $W$ only. At most $17-l-r$ such masks can be purchased, with repetition, shared across all $P$. Highs omitting more than three members of $X$ never help.

Apply the following necessary conditions to each $P$.

1. There must be a low and at least one high besides the center high. A sole high is identified by asking two of its ones. With at most two lows we need at least **two** additional highs by the four-row bound and the impossibility of a hard two-versus-two split.
2. For each missing low singleton $i\in P$, asking $i$ gives a pure one branch. Hence at least one purchased $W\subseteq P$ must contain $i$. Without an extra low in $Y$ at this $P$, at least two must do so. A unique surviving high after $i=0$ would be isolated by its added position in $Y$.
3. For two missing singletons $i,j$ some $W\subseteq P$ must contain both. Otherwise asking $i,j$ separates the labels.

The verifier lists one graph per orbit under all permutations of six vertices, requiring degree at least two by $x\ge2$ and $6\le l\le13$ by the profile check. There are 60 graphs satisfying both restrictions. For each it tries no extra low and each of the 20 possible locations for an extra low. To check the conditions, select an unmet requirement and branch on **every** mask that would contribute to it. Subtract its contribution from all requirements, then recurse with one less unit of budget. A solution must contain at least one of the tried masks, so order is immaterial. No choice among the 1,260 cases fits the budget. This finishes the exclusion of 18 histories.
