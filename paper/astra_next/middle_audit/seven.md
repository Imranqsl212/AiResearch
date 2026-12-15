# Seven-query audit with a counting proof

**Fifty distinct ten-bit words are necessary and sufficient** to force one mistake by every deterministic adaptive tree using at most seven bit queries. Labels are weights four and six. No other input varies, and no balance constraint is needed.

I worked from the [proposed proof](../adaptive_middle/seven.md) before inspecting its implementation. The argument below is self-contained. In particular, it bypasses the previous ten-bit thresholds, the table with a distinguished bit and the searches over seven-bit supports and local counts. The [offline checker](seven.py) provides separate numerical checks. Run `python3 -I -B -S paper/astra_next/middle_audit/seven.py` from the repository root with Python 3.10 or newer.

## A support of size 50

Split the coordinates into five ones and five zeros of a center. On each side take a triangle and a disjoint edge. Include every single flip and, for each such flip, the four words obtained by also flipping an edge of the other side. The 50 words split evenly between the labels.

Follow the center answers. Until a side is exhausted a single flip of each label still agrees. At the query exhausting the first side follow the single flip there instead. At least five queries on this path are spent on that side. At most two queries on the entire path can be on the opposite side, too few to hit every edge there. The triple flip using a missed edge is indistinguishable and has the other label.

## Smaller problems

Write $H(n,s)$ for the minimum size of a set of weights $s,s+2$ on $n$ bits that is **hard** at depth $n-3$, meaning that every such tree errs. At each position choose an answer whose child is hard one depth lower. Such an answer exists or querying that position solves the problem. The chosen answers define a center, and disagreements are marks. Write $X,Y$ for the center ones and zeros, $t=|X|$, and $p,q$ for the numbers of lows and highs. A mark on $Y$ is an addition. Padding by distinct words preserves hardness.

We will prove the following lower bounds.

| $n$ | $s=1$ | $s=2$ | $s=3$ |
|---|---|---|---|
| 5 | 7 | 7 | |
| 6 | 10 | 11 | |
| 7 | 13 | 16 | |
| 8 | | 19 | 23 |
| 9 | | | 27 |

### Five bits

For weights one and three let $S$ be the low singletons, $M$ the remaining vertices, and $E$ the graph of pairs omitted by the highs. For each query $i$ at least one of these requirements holds.

* For answer one to stay hard, $i\in S$ and the edges avoiding $i$ must cover all four other vertices. Otherwise a common extra one separates the highs.
* For answer zero to stay hard, $i$ needs a neighbor for a high to survive. It must be adjacent to every member of $M$ other than itself, since a missed member would occur in all surviving highs and no low.

Thus $M$ is a clique, and at most one vertex of $E$ is isolated. We show $q\ge7-p$.

* With one low the clique needs six edges. With two lows it needs three. If $q\le4$ neither low vertex can be adjacent to all of $M$, so each needs its own edge into $M$ for the other vertex's one branch.
* With three lows suppose $q\le3$. Beyond the edge inside $M$ there are at most two edges. No low vertex can meet both of $M$ or the other two lows would be isolated. Thus deleting any low vertex must leave the other two covered. Each low vertex needs a neighbor in $M$ or two low neighbors. Counting a low-low edge as half at each end and a low-to-$M$ edge as one at its low end requires three extra edges.
* With four lows and $q\le2$, at least two low vertices miss the sole member of $M$. Each would require two edges avoiding it to cover all four others, making both isolated. With five lows a sole high is identified by two of its ones.

Complementation gives the same bound for weights two and four.

### Six bits with weights one and three

Suppose nine rows suffice. Each center zero has at most two marks by the five-bit bound. Each center one $i$ must have its singleton and at least four incident highs. Their pairs outside $i$ have no two-vertex cover, and any three edges on five vertices have such a cover. In particular at least two of these highs avoid any specified other position.

* At $t=0$ we have $9+2q\le12$, allowing only one high. At $t=1$ at least $8+q$ additions exceed ten slots.
* At $t=2$ at least seven rows need an addition. At least four highs containing just one center bit need another, exceeding eight slots.
* At $t=3$ only three lows and one high can avoid an addition. Each $i\in X$ needs a high containing no other center one, or those other two positions cover its pairs. This needs at least $5+3$ additions in six slots.
* At $t\ge4$ we would have $4t\le3q\le3(9-t)$.

We will also use that **one low requires ten highs**. All ten pairs on the other five bits must occur with the singleton. If one pair is missing, leave that pair and the singleton unqueried. Asking the other three positions hits every high.

### Six bits with weights two and four

Represent lows by edges of $G$ and highs by their omitted edges in $J$. Use degrees $g_i,j_i$. For $x\in X$ the one child has low set $N_G(x)$ and omitted edges $J-x$. For $y\in Y$ the complemented zero child has low set $N_J(y)$ and omitted edges $G-y$. Both descriptions use the five-bit problem, so
$$
g_x-j_x\ge7-q,\qquad j_y-g_y\ge7-p.
$$

First exclude **eleven rows with $p\le4$**. Complementation handles $q\le4$ too. Write $D=\sum_{y\in Y}(j_y-g_y)$.

* If $t\le2$, then $D\ge4(7-p)$. But at most $p+1$ low incidences lie in $X$, giving $D\le2q-2p+p+1=23-3p$.
* At $t=3$, at most three edges of either graph can lie entirely on one side. Thus $3(7-p)\le D\le q+3-(p-3)=17-2p$. Equality is necessary with $p=4$. The lows form a triangle on $X$ plus one crossing edge. At its endpoint $y\in Y$, the graph $G-y$ has two isolated vertices, impossible.
* At $t\ge4$ each $x\in X$ has positive low degree. If all have degree at least two, $G$ is a four-cycle on $X$. The nonneighbors of each $x$, excluding $x$, must form a clique in $J$ by the five-bit argument. These cliques require the edge on $Y$ and all eight crossing edges, exceeding $q=7$.
* Otherwise take a leaf $x\in X$ of $G$ with neighbor $z$. Then $J$ contains the complete graph on the other four vertices, so $j_x\le q-6=5-p$. For each $i\in X\setminus\{x,z\}$ its nonneighbors in $G$ include $x$ and form a clique in $J$. Thus $4-g_i\le j_x$, giving $g_i\ge p-1$. There are at least two such $i$. All $p-1$ remaining low edges must join those two, forcing $p\le2$. Two disjoint edges are then needed to cover $X$. Their complementary four-vertex cliques require eleven edges in $J$, exceeding nine.

It remains to exclude ten rows with $p=q=5$. Complement to $t\le3$. Now $D=\sum_{x\in X}(g_x-j_x)$. For $t\le2$ it is at least eight but at most six. At $t=3$ it is at least six and at most $(5+3)-(5-3)=6$. Thus $G,J$ each have a triangle on their own side and two crossing edges, with equal crossing degrees at each vertex of $X$.

Choose $z\in X$ missed by both crossing edges of $J$, and let $x,i$ be the others. In the child at $x=1$, the graph $J-x$ has $z$ isolated, so the one branch at $i$ cannot stay hard. If $x$ has crossing degree $c$, the missing low singletons are $3-c$ vertices in $Y$. The zero branch at $i$ would require it to meet them all in $J$, but only $2-c$ crossing edges remain. This proves the bounds eleven overall and twelve when either class has at most four rows.

### Seven bits

**Weights one and three.** Suppose twelve rows suffice. Each center zero has at most two marks. Each center one must have its singleton and at least six incident highs. Indeed their pairs on the remaining six positions must meet every triple in an edge, or the complementary three positions hit all pairs. The missing pairs form a triangle-free graph with at most nine edges. For $m$ edges the sums of endpoint degrees are at most six per edge, giving $(2m)^2/6\le\sum d_i^2\le6m$.

For $t=0$ at most 14 marks allow only one high. For $t=1$ at least $11+q$ additions exceed twelve slots. For $t=2$ the ten slots force every high to contain both center ones. For $t=3$ the eight slots force every high to contain at least two center ones, since at most three lows and one high avoid additions. In either case after a chosen one the other center ones distinguish the singleton. For $t\ge4$, $6t\le3(12-t)$ requires eight distinct triples inside four bits at equality.

**Weights two and four.** Suppose fifteen rows suffice. Each center one carries at least ten ones. Each center zero carries at most four, and carrying four requires at least five surviving rows of each class. There are $30+2q$ ones, with $q\ge2$ since three questions identify a sole high.

* At $t=0$ there are at most 28 slots. At $t=1$ at most $15+24$ slots force $q\le4$, reducing capacity to $15+18$.
* At $t=2$ additions number at least $p-1+2q=14+q$. Thus $q\le6$ and $q\le4$ would allow just fifteen slots. So $q=5$ or $6$, requiring at least nineteen additions. At least four of the five center zeros carry four marks each, including at most $q-5\le1$ high apiece. This gives at most eight high additions, fewer than $2q$.
* At $t\ge5$ any five center ones need fifty incidences. At most five highs lie inside those positions, giving at most $2p+3q+5=50-p$.
* At $t=4$ additions number at least $q-1$ and at most $2q-10$. Hence $q\ge9$, and $q\ge11$ would allow just nine slots. There is at most one addition beyond $q-1$. Asking all four center ones works unless a single high has only two center ones. Then all lows lie inside $X$. Ask that high's two missing center bits first. On two zeros one of its outside positions identifies it. Otherwise finish reading $X$.

At $t=3$ additions number at least $p-3+2q-4=8+q$, since only four highs can contain $X$. They number at most $\min(16,2q)$. Thus $q=8$ with equality everywhere. All three inside lows and four highs containing $X$ occur. The other lows and highs use one and two center bits respectively. Write $m_i$ for the high count missing $i\in X$. The ten ones at $i$ force exactly $m_i$ lows using $i$ and an outside bit.

After $i=1$, ask the other center bits $j,k$. If $m_j,m_k\le1$, each mixed answer has just a singleton and one high, separated by the last test. So at least two counts are at least two. They sum with the third to four, giving $(m_i,m_j,m_k)=(2,2,0)$ after relabeling.

After $i=1$ every high contains $k$. Ask $j$. On one ask $k$. On zero the lows are singleton $k$ and two outside singletons. The two highs add distinct outside pairs to $k$. Choose two outside tests hitting both pairs, the last test outside the two singleton lows. This is possible since the union has size at least three. A one on the first test is resolved by asking $k$. After a zero, the last test distinguishes the labels.

### Eight and nine bits

**Eight bits, weights two and four.** With eighteen rows each center zero has at most two marks, each center one at most five. The total cap is $16+3t$. For $t\le2$ at least seventeen additions are needed. For odd $t$ each row has odd mark count and only eight may have one mark, requiring at least 38 marks. At $t=4$ at least 34 marks are needed. For $t\ge6$ the minimum $18(t-4)$ exceeds the cap.

**Eight bits, weights three and five.** Suppose 22 rows suffice. Each column has at most six marks by the seven-bit bound and complementation. Complement to $t\le4$. At four, oddness requires $8+3\cdot14=50$ marks in 48 slots. At $t\le1$ the $22(3-t)$ required additions already exceed $6(8-t)$.

At two, $22+2q\le36$ gives $q\le7$. At three, $21+q\le30$ gives $q\le9$. Each high adds at least $5-t$ bits of $Y$. Leave $5-t$ of them unqueried, choosing a set that contains no high's entire addition set. There are twenty choices at two and ten at three, and each high forbids at most one. Ask the remaining three bits of $Y$. Three zeros imply low. A first one at step one, two or three leaves at most six rows at weights two and four, easy by the seven-, six- or five-bit bounds respectively.

**Nine bits, weights three and five.** With 26 rows the mark cap is $7t+3(9-t)=27+4t$. At $t\le5$ even the minimum 50 marks exceed it. Indeed for odd $t$ only the center can have fewer than two marks, and for even $t$ at most nine rows have a single mark, requiring at least 60. This also excludes $t=6$. At $t\ge7$ every center one needs a low containing it, so $p\ge3$. The $26(t-5)+2p$ required marks exceed capacity.

## Forcing three common answers

Suppose 49 ten-bit words are hard at depth seven. Each column has at most 22 marks by the nine-bit bound and complementation. Fixing any center one to one leaves depth-six hardness. At another center one, switching to zero would need 23 rows by the eight-bit bound on weights three and five. Thus fixing any two center ones to one leaves depth-five hardness.

If the rows agreeing at three center ones were easy at depth four, the three patterns disagreeing in just one of those positions would each need sixteen rows by the seven-bit bound on weights two and four. One such pattern together with the agreeing rows needs nineteen by the eight-bit bound. The total $19+16+16$ exceeds 49. Hence any three center ones fixed to one preserve hardness at depth four. By complementation the same holds for three center zeros fixed to zero.

## Five or at least seven center ones

Complement to $t\ge5$. Choose any five center ones $A$. Group rows by the exact subset omitted from $A$. Write $x_i$ for the size of singleton group $i$ and $z_{ij}$ for pair group $ij$. A singleton group can contain just one low, $A\setminus\{i\}$, and its highs add pairs outside $A$ to that low. Call $i$ protected if its low occurs and the pairs have no two-vertex cover. Otherwise call it weak.

If $i$ is weak, fix $A\setminus\{i,j\}$ to one and ask $j$. The one branch is solved by asking $i$ and, if needed, hitting its pairs with two tests. The zero branch, consisting of groups $j,ij$, must stay hard on six bits with weights one and three. Hence
$$
x_j+z_{ij}\ge10.
$$

For two weak positions $i,j$, their two groups and joint pair cost at least $10+\max(x_i,x_j)$. Each remaining $k$ costs a disjoint $x_k+z_{ik}+z_{jk}\ge\max(10,20-x_k)$. If three singleton lows were missing, choose the two largest singleton groups among those three as $i,j$ and the third as $k$. The first two charges together cost at least 30 and the remaining two at least twenty. Thus **every five-subset contains at least three lows**.

If $t\ge7$, take any seven center ones. Each inside low lies in three of their 21 five-subsets, so $p\ge21$. Each of the 35 triples must preserve thirteen rows. A low occurs at most four times. At most seven highs occur twenty times each and all others at most ten times. This requires $455\le4p+10(49-p)+70\le434$.

Now $t=5$. Apply the same analysis to the other side by complementation. A weak $i$ gives four disjoint branches $j,ij$ of size at least ten. Each protected position of the other side supplies three further rows. Its singleton low becomes a high containing $A$. At least two of its pairs avoid $i$, or $i$ and another vertex cover them all. These give lows omitting pairs away from $i$, distinct for different opposite positions. Thus at most three opposite positions are protected. If any position is weak there must be two weak positions on each side.

Choose such $i,j$. Count at least ten for their joint charge, $20-x_k$ for each other $k$, and three opposite singleton lows, whose original highs contain $A$. Thus $\sum_{k\ne i,j}x_k\ge24$. The opposite side also supplies at least 24 singleton rows. The two sides' singleton groups are disjoint. A singleton row on the first side has four ones in $A$, while a singleton row on the other side has just one.

The hard branch $j,ij$ needs at least three highs. Two highs can be split by one test and a sole high identified by two of its ones. These three highs are additional to the two collections of 24. Those in group $j$ were excluded from the first count, and those in group $ij$ have three ones on each side. This would need at least $24+24+3$ rows.

With all positions protected, each singleton group requires its low and at least four highs. The ten groups already require fifty rows.

## Six center ones

For each triple $P\subset X$, fix $X\setminus P$ to one. On $P\cup Y$ the surviving lows are singletons and the highs are triples. Use the following counts.

* Let $a_i$ indicate a low at $i\in P$, $a=\sum a_i$, and $b$ count lows in $Y$.
* Let $h$ indicate the original high $X$. Count highs omitting exactly $i$ from $X$ by $u_i$, those omitting exactly $P\setminus\{i\}$ by $v_i$, and those omitting exactly $P$ by $w$. Put $U=\sum_{i\in P}u_i$ and $V=\sum_{i\in P}v_i$.

Define
$$
F(P)=5a+2U+5V+20(b+w).
$$
A row omitting one, two or three bits of $X$ appears in ten, four or one triples respectively. Its total charge is twenty. Other rows are uncharged, so $\sum_P F(P)\le20(49-h)$.

### A local inequality

For each $i\in P$ choose an answer keeping the child hard. Let $r$ count chosen ones.

* A chosen one requires $a_i=1$. The high pairs outside $i$ cannot be hit by three vertices. Every three of the six remaining vertices must therefore contain an edge. Within $Y$ this requires $v_i\ge2$. Also $u_j+v_i\ge4$ for either other member $j$ of $P$. Indeed the third member $k$ is adjacent to $u_j$ vertices in $Y$, so its $4-u_j$ nonneighbors there form a clique. For $u_j=0,1$ this needs six or three pairs, and for $u_j\ge2$ use $v_i\ge2$.
* A chosen zero requires $s=a+b-a_i\ge1$ lows and $u_i+V-v_i+w\ge10-s$ highs by the six-bit bound. For $s=1$ strengthen the high count to ten.

We claim
$$
F(P)\ge51+6b+17\,\mathbf{1}_{a=0}-5\,\mathbf{1}_{a=2}.
$$

**No chosen ones.** Adding the zero inequalities gives $U+2V+3w\ge30-2a-3b$. Thus $F\ge60+a+14b$. For $a=0$ use $b\ge1$.

**One chosen one.** Adding the two zero inequalities gives $U+2V+2w\ge19-a-2b$, hence
$$
F\ge38+3a+16b+V+16w.
$$
Since $V\ge2$ this suffices for $b\ge1$. At $b=0$ consider the three possible values of $a$.

* At one, both zero inequalities gain one high each, improving this bound by four. Also $v_i=6$ for the sole singleton $i$. Otherwise ask the other two members of $P$ and the two positions of $Y$ outside a missing pair. These tests hit all highs and avoid the low. Thus $F\ge51$.
* At two, one zero inequality gains one high. This gives $F\ge48$.
* At three, a zero inequality needs eight highs, of which at most four come from $u_i$. Thus $V+w\ge4$ and $F\ge51$.

**Two chosen ones $i,j$.** Add $u_j+v_i\ge4$, $u_i+v_j\ge4$ and the zero inequality at $k$. This gives $U+2(V-v_k)+w\ge16-b$. Therefore
$$
F\ge32+5a+18b+V+4v_k+18w\ge36+5a+18b.
$$
For $a=2$, equality in the claimed bound is possible only here and requires $b=w=0$, $(v_i,v_j,v_k)=(2,2,0)$ and $(u_i,u_j,u_k)=(2,2,4)$.

**Three chosen ones.** Sum three cyclic inequalities to get $U+V\ge12$. Now $a=3,V\ge6$ yield $F\ge57+20b$.

### Summing without assuming triangle freedom

Form a graph on $X$ with edge $ij$ when the low $X\setminus\{i,j\}$ is absent. Let $T$ count triangles and $L$ count triples spanning one edge. These correspond to $a=0$ and $a=2$ respectively. For an edge $ij$ there are $6-d_i-d_j+|N(i)\cap N(j)|$ vertices adjacent to neither endpoint. Hence
$$
L=\sum_i d_i(3-d_i)+3T\le12+3T.
$$

Writing $B=\sum_P b$, the local bound gives
$$
20(49-h)\ge\sum_P F(P)\ge1020+6B+17T-5L\ge960+6B+2T.
$$
If $h=0$, fixing any three zeros of $Y$ leaves every surviving high containing the fourth position. A low must contain just this member of $Y$ or that query separates the labels. These four distinct lows contribute once each to $B$, exceeding the budget.

If $h=1$, equality forces $T=0$, $L=12$ and every degree one or two. Each edge belongs to at least two one-edge triples. Their equality pattern requires $u=2$ at both endpoints and $u=4$ at the third vertex. Every vertex is an endpoint, a contradiction. This excludes 49 rows and by padding every smaller support.

## Independent numerical checks

The checker minimizes mistakes over all first queries, also collecting every possible unique mistake at cost one. It finds $25,18,13,8,5,3,2,1,0$ mistakes at depths zero through eight. Every word can be the unique mistake at seven, so every single deletion is solvable.

For the five- and six-bit checks, order the columns by decreasing low incidence, allowing every tie. For each low family test **all** high families simultaneously. Bit $h$ of a Python integer records the result for the family with incidence mask $h$. At a leaf with a low present, hardness is the union of flags for the surviving high words. At each earlier node take the union over answers and the intersection over questions. Intersect with flags for each family size to read the minimum high count.

| Bits | Weights | Minimum highs as the low count starts at one |
|---|---|---|
| 5 | 1, 3 | 6, 5, 4, 3, 2 |
| 6 | 1, 3 | 10, 8, 7, 7, 6, 4 |
| 6 | 2, 4 | impossible, 11, 10, 9, 6 |

For the seven-bit case $(m_i,m_j,m_k)=(2,2,0)$ the same truth tables directly check every child after $i=1$. There are six choices for the two outside lows and fifteen choices for the two pairs added to $k$, giving 90 solvable children.

For the last local inequality, put the $r$ chosen ones first, then the other inside low singletons. Try every $(a,r,b,w,v)$ within the count limits, using the smallest $u_i$ allowed by the branch inequalities independently. The 56,058 admissible tuples give just one equality pattern at $a=2$. Of all 32,768 labeled missing-edge graphs, 750 reach the numerical lower limit 960 with $B=0$. Every one requires some $u_i$ to equal both two and four.
