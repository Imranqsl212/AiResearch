# Seven adaptive queries require exactly 50 histories to force an error

Use the [same ten positions, weights four and six, and deterministic adaptive trees](README.md). The minimum number of distinct histories forcing one error at depth seven is **50**. Balance is optional. The [construction](../adaptive_once/README.md#constructions) has 25 words of each label.

Take a center with five ones and five zeros. Include every single flip. For each, add four more words by also flipping an edge on the opposite five positions, using a triangle and a disjoint edge. If the tree never exhausts either side along the center answers, it cannot tell apart two opposite single flips. Otherwise follow the actual path of the last single flip on the first exhausted side. At most two questions on the other side occur on this path. They cannot hit all four edges, so an opposite-label neighbor is still indistinguishable.

The [checker](seven.py) verifies this construction by direct tree recursion. The lower bound below uses finite counts and the previous two thresholds. Reproduce all three stages from the repository root with standard-library Python 3.10 or later.

~~~sh
python3 -I -B -S paper/astra_next/adaptive_middle/verify.py
python3 -I -B -S paper/astra_next/adaptive_middle/six.py
python3 -I -B -S paper/astra_next/adaptive_middle/seven.py
~~~

## Six-bit branch counts

Recall that a set is hard at depth $d$ if every tree of that depth makes an error. At a positive depth choose one answer per position that preserves hardness one depth lower. The chosen answers define a center, and disagreements are marks. We first need two small tables independent of the ten-bit center.

**Weights one and three, depth three.** Distinguish one of six bits. Write $(l,h)$ for the counts of low and high words containing it and $(w,v)$ for the counts omitting it. For each $l\in\{0,1\}$ and $0\le h\le10$, the checker computes a list $B(l,h)$ of componentwise minimal $(w,v)$ admitting hardness at depth three.

The low singletons outside the distinguished bit can occupy the first $w$ available positions by symmetry. Try all choices of $h$ high triples containing that bit and $v$ high triples omitting it. The test uses direct binary splitting. At depth one a mixed set is solvable exactly when some column separates the labels. For each $w=0,\ldots,5$ the minimum feasible $v$ cannot increase, by adding a low. Starting from 11 for impossibility, test one below the last minimum and decrease while feasible. A failure rules out all smaller values by monotonicity. Record each new minimum. This gives the following global counts.

| Low count | 1 | 2 | 3 | 4 | 5 | 6 |
|---:|---:|---:|---:|---:|---:|---:|
| Minimum high count | 10 | 8 | 7 | 7 | 6 | 4 |

In particular at least ten rows are needed.

**Weights two and four, depth three.** At least eleven rows are needed, rising to thirteen if either class has at most four rows. A single low can be distinguished by querying three of its four zeros. The statement for a single high follows by complementation. For the finite check, complement to make the smaller class low. Try $p=1,\ldots,4$ lows with $12-p$ highs, and five lows with five highs. Adding highs suffices to pad any smaller candidate for either exclusion. The low pairs form a graph on six vertices. Use one graph per orbit under all vertex permutations, and test every allowed high subset for that graph. None of the 135,356 cases is hard.

## Two seven-bit restrictions

**Weights one and three, depth four.** At least **thirteen** rows are needed. Suppose there are twelve. Each chosen zero has at most two marks by the first table. Each chosen one must have its singleton low and at least six highs containing it by the [seven-row bound at depth three](../adaptive_once/README.md#small-lower-bounds). Write $t$ for the number of chosen ones.

* At $t=0$, the total mark cap is 14, permitting at most one high. Two of its bits identify it.
* At $t=1$, at least six highs add two positions apiece, and every row except the center needs an addition. This exceeds twelve slots.
* At $t=2$, ten rows outside the two singleton lows require at least ten additions. Equality is forced, making every high contain both center ones. Asking both solves the set.
* At $t=3$, all except the three singleton lows and the possible center high require an addition. Equality in the eight available slots forces each high to use at least two center ones. After any chosen one, the other two suffice to separate all surviving highs from the singleton low.
* At $t\ge4$, counting incidences gives $6t\le3(12-t)$. Equality at four would require eight distinct triples inside four positions.

**Weights two and four, depth four.** At least **sixteen** rows are needed. For a possible set of 15, fix center weight $t$ and counts $p,q$ of lows and highs. Classify each row by how many of the $t$ center ones it contains. For weight $s$, class $i$ has capacity $\binom{t}{i}\binom{7-t}{s-i}$. Try every allocation within these capacities. Write $A,C$ for the sums of $i$ over lows and highs respectively, and $D,E$ for the corresponding sums of $i(i-1)$.

The $7-t$ chosen zero children have label counts totaling

$$
(A+(5-t)p,\ C+(3-t)q).
$$

This pair must be a sum of $7-t$ count pairs meeting the weights-two-and-four six-bit bounds. In particular if either parent class has at most four rows, each such child needs thirteen rows.

The $t$ chosen one children have label counts totaling $(A,C)$. This total must be a sum of pairs satisfying the weights-one-and-three six-bit bounds. Checking the two label totals leaves six allocations, one at $t=3$ and five at $t=4$. The verifier excludes them in two ways.

First, it tries the actual supports. Use one low set per orbit under permutations preserving the center, then try every high set meeting the allocation. None of these 44,231 cases is hard by direct tree recursion.

Second, it checks an additional incidence count. For a child obtained by choosing one with $p',q'$ lows and highs, let $k=t-1$ be the number of other center ones. Among these $k$ positions let $m$ count low singletons and $s$ count high incidences. For each of the six child positions, try every incidence count $h$ such that $(p'-l,q'-h)$ dominates an entry of $B(l,h)$, where $l$ indicates its low singleton. Sum the choices on the $k$ positions and on the remaining positions separately. Require totals $s$ and $3q'-s$. If $k=2$ and $s=2q'$, both bits occur in every high, so two questions would solve the child. Discard this case.

This gives a list of possible records $(p',q',m,s)$, allowing choices that need not be jointly realizable. The full records must sum to

$$
(A,C,D,E).
$$

Indeed a row hitting $i$ center ones appears in $i$ such children and contributes $i-1$ more incidences in each. No allocation passes this second check. The verifier bounds each child's size by $A+C-10(t-1)$ since every other chosen one child needs ten rows.

## Three equal center answers

An eight-bit problem of weights three and five needs at least **twenty** rows at depth five. Otherwise pad to nineteen. Every chosen answer leaves a seven-bit child with weights two and four or their complements. Thus at most three rows mark each column. Complement the center to weight at most four. At weight two or below, at least $19(3-t)>3(8-t)$ additions are needed. At weight three all but a possible center must add a bit, exceeding fifteen slots. At weight four each row has odd mark count and at most eight can be singletons, exceeding the total cap of 24.

Now suppose 49 ten-bit histories are hard at depth seven. The [depth-six threshold](six.md) limits marks to 19 per column. After fixing one center one to one, a second center one cannot switch to zero since that would need twenty rows by the eight-bit bound. Thus each pair of center ones fixed to one leaves a hard set at depth five.

If three center ones fixed to one leave an easy set at depth four, each of the three patterns omitting just one of the three must be hard at depth four. Each pattern therefore contains at least sixteen rows by the seven-bit bound. One pattern together with the fully agreeing rows forms a hard depth-five child and needs [at least nineteen rows](README.md). Adding the other two requires $19+16+16=51$ rows. So every triple of center ones fixed to one leaves a hard set at depth four. The corresponding statement for three center zeros follows by complementation.

## Five center ones

Complement to give the center at least five ones. Choose any five of them $A$. As in the [previous accounting](six.md#five-center-ones), let $(l_i,h_i)$ count the lows and highs omitting exactly $i$ from $A$, with $(l_{ij},h_{ij})$ the corresponding counts omitting exactly a pair. The $h_i$ highs add pairs among the other five positions. Call $i$ protected if the singleton low is present and no two positions hit all its high pairs. Otherwise call it weak.

If $i$ is weak and $j$ is any other position of $A$, fix the other three to one. This leaves a hard set at depth four. Ask $j$. The answer one can be solved in three further questions by asking $i$ and, if necessary, hitting the high pairs with two tests. Thus the answer zero leaves a hard set at depth three. In the six remaining positions, the distinguished bit $i$ has counts $(l_j,h_j)$, so $(l_{ij},h_{ij})$ must dominate an entry of $B(l_j,h_j)$.

Suppose $i,j$ are both weak. Their two singleton groups and their joint pair group require at least eleven rows. The verifier checks this by summing the two singleton counts and the componentwise maximum of the two requirements for the same pair, minimizing over all table entries. Each of the other three positions $k$ requires a further

$$
l_k+h_k+2\min_{(w,v)\in B(l_k,h_k)}(w+v)
$$

rows, counting its singleton group and the two pairs with $i,j$. These charges are disjoint. The minimum is 17 if $l_k=0$. The only values at most 13 are 11 at $(1,10)$ and 13 at $(1,6)$. These facts follow by scanning the table.

Consequently every such five-subset contains at least **three** low words. Three missing singleton lows would need at least $11+17+11+11=50$ rows.

**Five center ones in total.** Apply the same argument on the other five positions after complementation. If either side has two weak positions, at least three opposite singleton lows must also be counted. These are original highs containing all of $A$, disjoint from the charges above. The minimum charges total $11+3\cdot11+3=47$. At most two units remain. At least two of the three other positions must therefore have state $(1,10)$, and the third has at least seven singleton rows. This side alone requires at least 29 singleton rows.

If there is a weak $i$ on one side, its four branches $j=0$ above are disjoint and each requires at least ten rows. Each protected position on the opposite side supplies another three rows outside these branches. Its singleton low in the complemented problem contains all of $A$ in the original problem. At least two of its high pairs avoid $i$, since otherwise $i$ and one more position would hit all its pairs. In the original problem these are low rows omitting two positions other than $i$. Thus at most three positions on the other side are protected.

Any weak position therefore gives at least two weak positions on the opposite side and, by symmetry, on both sides. The two sets of singleton groups are disjoint, so this would require at least 58 rows. With no weak position every singleton low requires at least four high pairs, since three edges on five vertices can be hit by two vertices. This requires at least 50 rows across the two sides.

**Seven or more center ones.** Take any seven. Their five-subsets each contain at least three lows. Each low inside the seven lies in three such subsets, so there are $p\ge21$ lows overall. Count the surviving rows when each triple of the seven is fixed to one. Each restricted problem needs thirteen rows by the seven-bit weights-one-and-three bound. A low contributes at most four times. At most seven highs lie entirely inside the seven, each contributing twenty times. All other highs contribute at most ten times. This gives

$$
455=35\cdot13\le4p+10(49-p)+70\le434,
$$

a contradiction.

## Six center ones

Let $X$ be the six ones and $Y$ the four zeros. Write $h$ for the indicator that $X$ itself occurs as a high. For each triple $P\subset X$, fix the other three members of $X$ to one. The surviving low singletons and high triples on $P\cup Y$ are hard at depth four.

* Write $a_i$ for the indicator of a low singleton $i\in P$, let $a=\sum_i a_i$, and let $b$ count low singletons in $Y$.
* Write $u_i$ for the number of highs omitting only $i$ from $X$, and $v_i$ for the number omitting $P\setminus\{i\}$ from $X$. There are at most four and six respectively. Let $w$ count highs omitting exactly $P$, at most four.

Assign the triple the integer

$$
F(P)=5a+2\sum_{i\in P}u_i+5\sum_{i\in P}v_i+20(b+w).
$$

A row omitting one, two or three positions of $X$ contributes to ten, four or one triples respectively, with coefficients chosen to give a total of twenty. Larger omissions never appear. Thus $\sum_P F(P)\le20(49-h)$.

### Local lower bounds

The verifier enumerates the indicated counts, permuting $P$ so that its low singletons come first. At least one low is required. It uses two tests.

1. If $b=0$, there must be two distinct $i$ with $a_i=1,v_i\ge2$ or one with $a_i=1,v_i=6$. Otherwise ask all three positions of $P$. Any mixed branch has a singleton $i$ and the $v_i$ highs that agree there. When $v_i\le1$ one further test suffices. If there is just one exceptional $i$ with $2\le v_i<6$, ask the other two first. Unless both answers are zero the preceding plan still works. On two zeros the only possible low is $i$. Leave an absent pair of its $v_i$ additions in $Y$ unasked and query the other two positions of $Y$. These tests also hit all triples in $Y$.
2. For each ordering $i,j,k$ of $P$, ask $i$. For the one branch to be hard at depth three, $a_i=1$ and there must be at least six highs. Each triple of the six remaining positions must contain one of the high pairs. Otherwise the complementary three tests hit all pairs. In particular among the four positions of $Y$ at least two pairs are needed. Among $Y$ positions avoiding the $u_j$ neighbors of $k$, every two must form a pair, by considering those two with $k$. Likewise for $j$. This requires

$$
v_i\ge\max\left(2,\binom{4-u_j}{2},\binom{4-u_k}{2},5-u_j-u_k\right).
$$

If either condition fails, the zero branch must be hard at depth three. With distinguished bit $j$ its counts are $(a_j,u_i+v_j)$ and $(a_k+b,v_k+w)$. Require that the second pair dominate an entry of $B(a_j,u_i+v_j)$, and impose the symmetric requirement distinguishing $k$.

Testing all integer counts that could violate the following bounds, and all equality candidates for the second row, gives

| Case | Required $F(P)$ |
|---|---:|
| $a=0$ | at least 107 |
| $a=2,\ b=0$ | at least 46 |
| All others | at least $51+6b$ |

The sole equality pattern at 46 has $(a_i,a_j,a_k)=(1,1,0)$, $(u_i,u_j,u_k)=(2,2,4)$, $(v_i,v_j,v_k)=(2,2,0)$ and $w=0$.

### Counting the triples

No triple can have $a=0$ because $107+19\cdot46>980$. Form a graph on $X$ with edge $ij$ when the low $X\setminus\{i,j\}$ is **absent**. This graph has no triangle. A triple with $a=2$ contains exactly one edge. For an edge $ij$ with endpoint degrees $d_i,d_j$, there are $6-d_i-d_j$ choices of third vertex adjacent to neither, since the two neighborhoods are disjoint. The number of such triples is therefore

$$
\sum_i d_i(3-d_i)\le12,
$$

with equality requiring every degree to be one or two.

Consequently $\sum_P F(P)\ge12\cdot46+8\cdot51+6\sum_P b=960+6\sum_P b$. If $h=0$, fixing any three positions of $Y$ to zero leaves all surviving highs at one on the fourth position. A low containing just this one member of $Y$ is necessary too. Each of these four distinct lows appears in exactly one triple's $b$ count, contradicting the upper limit of 980.

With $h=1$ the upper limit is 960. Equality requires twelve triples at 46 and all degrees one or two. Each edge belongs to at least two such triples. At its endpoints the equality pattern requires $u_i=u_j=2$, while the third vertex requires $u_k=4$. Every vertex is itself an edge endpoint, so every $u_k$ must be two. This contradiction excludes 49 histories.
