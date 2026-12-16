# Depth six audit

**Thirty distinct histories are necessary and sufficient** to force one error from a deterministic adaptive reader of six bits. The two classes have weights four and six on ten positions. No other input varies. Run `python3 -I -B -S paper/astra_next/middle_audit/six.py` with Python 3.10 or newer. The [checker](six.py) reads no other files.

I used the [proposed argument](../adaptive_middle/six.md) and made the calculation before inspecting its implementation. The independent reduction uses intersections of conflicting pairs, five linear prices on the singleton counts, eight inequalities on six-position incidences, and a final weighted matching bound. It avoids enumerating allocations of the global incidence totals.

## Upper bound and conventions

Start with five ones and five zeros. For each position include its single flip and two more words that also flip either of two fixed disjoint pairs on the other side. Following center answers leaves both classes possible until a side is exhausted. Follow the single flip of its last queried position instead. This path has spent five questions on that side, leaving at most one on the opposite side. A pair there is missed, so a triple flip of the opposite class still agrees.

The exact minimum mistakes at depths zero through seven are $15,11,6,5,3,2,1,0$. Deleting any row permits zero at six. The checker uses four deletion representatives, distinguishing single and triple flips and whether the singled-out position lies on a matching edge. Permutations of matched pairs and endpoints and exchanging sides with complementation give the remaining cases.

Use [the earlier audit](README.md) for the depth-five minimum 19, depth-three minimum seven, nine-bit depth-four lower bound eleven, and the four-row description at depth two. Hardness means that no tree of the indicated depth succeeds everywhere. Choose an answer per column that leaves a hard child one depth lower. These answers form a center and disagreements are marks. Restoring fixed coordinates preserves hardness.

## Two restrictions

**Seven bits, weights two and four.** Suppose eight rows are hard at depth three. A hard six-bit child at depth two needs five rows since three disjoint pairs cannot fit on the required side of a row. Each column therefore has at most three marks.

First suppose at most two marks occur per column. Outside the midpoint case, complement so the center weight $t$ is at most the low weight $a$. At least three highs are needed since two tests hitting all highs would suffice. If $t<a$, at least $8(a-t)+6$ marks on center zeros exceed their capacity $2(7-t)$. At $t=a$ at least seven rows mark a zero and each high marks another. This forces $t=2$ and three highs. Two of those highs share an addition so two tests hit the class.

At the midpoint there are at most three columns marked by both classes, by counting pairs of changes beyond the first per row. As in the earlier audit, for a class of size $s$ with $m$ disjoint pairs sharing marks in a maximum matching, $s-m\ge3$. At equality all marks of unmatched rows must be shared across classes.

* For four lows and four highs, the three center ones force a matched pair of lows. Both unmatched lows have singleton marks by oddness. Highs therefore need six additions among four positions. They too have a matched pair and two unmatched singletons. Four shared columns would be needed.
* For sizes three and five, make the smaller class low. Its three unmatched rows are singleton deletions. Eight high additions are needed, saturating four positions or exceeding capacity. In the saturated case all five highs share additions with other highs, each high having at most two additions. There are two disjoint pairs since the endpoints of one edge and their neighbors cover at most four vertices. An unmatched high cannot share its addition with any low.

Thus there is a three-mark column. Normalize one low and one high of its five-row hard child by their overlap and enumerate the other three rows. Removing coordinate duplicates leaves one shape at weights one and three and two shapes at weights two and four. All 9,260 completions by three opposite-answer rows fail. The depth-two check splits on each first bit and intersects the XOR masks of all low-high pairs in each child. A common bit separates that child. A pure child imposes no constraints.

**Eight bits, weights two and four.** Suppose eleven rows are hard at depth four. A center zero has at most two marks by the seven-bit bound and a center one at most four by the general depth-three bound. For center weight $t\le2$ there must be three or more highs. At $t=2$ ten noncenter rows plus one more addition per high exceed twelve slots. For $t<2$ use $11(2-t)+6>2(8-t)$.

At $t\ge3$, four marks at a center one would leave a seven-row hard child of weights one and three. It inherits the other center answers. Changing a center one would require five rows at depth two and changing a center zero needs four. The child has at least two center ones. If all columns have at most two marks, test two center ones to hit all lows. Otherwise three marks force a four-row configuration at a center one $i$, with singleton low $i$ and three highs adding a perfect matching. A second center one $j$ needs four occurrences and thus gives a second such configuration. Test the third bit of their unique common high to isolate it. The remaining two perfect matchings on four vertices have a common two-vertex cover, finishing at depth three.

All columns consequently have at most three marks. Ask any three center ones in any order. The first two marked branches can be solved in two more questions. The last marked branch must contain both a low and a high. At $t=3$ this requires three distinct highs making two additions each. At most three rows make no addition, so eleven additions are needed in ten slots. At $t\ge4$ at least three distinct lows and a high must omit the same last position. This proves the lower bound twelve.

## Restricting 29 putative hard rows

Padding preserves hardness. In 29 rows hard at depth six each column has at most ten marks. Fixing any two center ones leaves a hard depth-four restriction since changing the second answer would need at least eleven rows on weights three and five, by restoring one fixed zero. If the set $S$ agreeing at three center ones were easy at depth three, the three branches disagreeing at just one of those positions would each need at least nine rows. Each branch with $S$ needs twelve by the eight-bit result. Hence $|S|\le2$ and $2|S|+29\ge36$, impossible. Every such triple leaves depth-three hardness, likewise for three center zeros.

Choose five center ones. Index rows by their exact omissions there. Write $x,U,V$ for singleton lows, singleton highs and pair lows. Let $C$ equal $x$ plus the number of highs with an omission. A singleton state records the presence of its unique possible low and its high count capped at four.

Fix three of the five to one, leaving $i,j$. If singleton $i$ lacks a low or has fewer than two highs, asking $j$ leaves an easy one branch at depth two. Its zero branch must therefore be hard. This branch has weights one and three on six positions. Rows containing $i$ are the singleton rows for $j$. The others are pair rows for $ij$.

For each singleton state below the cap, fix the other low singletons by symmetry and try every high set to obtain minimal feasible counts of other lows and highs. At the cap impose nothing if a singleton low is present. Otherwise the branch omitting $i$ must resist one question, requiring at least one low and two highs or three lows and one high. In particular **at most two lows require at least four highs** at depth two on these six bits.

For each pair impose both applicable directions. For each price $(a,b)$ in $(0,1),(1,0),(1,1),(2,1),(1,2)$, minimize $a$ times pair lows plus $b$ times pair highs independently at each pair. The sum $T$ must satisfy

$$
aV+b(C-x-U)\ge T.
$$

Loop over sorted singleton states within the low-present and low-absent groups, allowing truncated highs totaling at most $U$. The least integer lower bound on $V$ over these configurations is $N(x,C,U)$. Keeping $N\le29-C$ gives 481 entries. Minimum $C$ at $x=0,\ldots,5$ is respectively impossible, impossible, 19, 15, 12, 13.

Complement to at least five center ones. At exactly five, complementation swaps $U,V$ and replaces $C$ by $29-C$. No two entries permit both bounds. For $t\ge7$ center ones, two lows per five-subset force at least $2\binom t5/(t-4)\ge14$ lows. Then $C\le x+15$ excludes $x=2$. Repeating gives at least 21 lows and excludes $x=3$, then at least 28 lows, violating $C\ge12$.

## A single charge for six center ones

Let $X$ be the six ones. The $l$ lows contained in $X$ omit pairs defining a graph $G$. Let $r$ count outside lows, $h$ indicate the center high, and $H=29-l-r-h$. If $h=0$, fixing three of the four center zeros forces a surviving low containing the fourth or that test separates the labels. Hence $r\ge4$.

Among the $H$ highs let $u$ omit one member of $X$ and $A=H-u$ omit at least two. Let $w$ omit at least three. For each triple $P$ in $X$, fix $X\setminus P$ to one. At least $20-r$ triples have no outside low since each outside low can survive at most once. At such a triple all lows are singletons in $P$. At least two highs must omit two or more members of $P$. Otherwise testing $P$ works unless a unique high omits a pair. Ask that pair first. On two zeros at most one low and this high survive. Else ask the remaining position. Summing gives

$$
40-2r\le4(A-w)+w=4A-3w.
$$

For vertex $i$ use degree $d$, singleton-high omissions $a$, and incidences $n$ among highs omitting exactly two vertices. On $X\setminus\{i\}$ the arguments of $N$ are $d,d+H-a,u-a+n$. Of the pair lows $l-d$ are internal. Thus $k=\max(0,N-l+d)$ bounds below the number of outside lows omitting exactly three vertices including $i$. Require $a\le4$, $k\le r$ and $d+a+n+k\le10$.

Over these possible local states, for every $p,q\in\{1,2\}$ and $s\in\{0,1\}$ require

$$
6\min(pd-qa+sn)\le 2pl-qu+2sA.
$$

This follows by summing over vertices. We get 37 profiles $(l,r,h,u)$, all with $h=1$ and $r\le1$. The count combines all values of $w$.

If $r=1$, skip a triple contained in the omissions of that low. Test all labeled graphs, so relabeling lets us fix which triple to skip. Every other $P$ must contain an edge of $G$ for a low to survive.

At $i$ match as many disjoint absent edges $jk$ as possible with $P=\{i,j,k\}$ unskipped. Let $b$ be this matching size. No low singleton $i$ occurs in that restriction. Asking $i$ leaves a pure one branch, so its zero branch needs depth-two hardness. The six-bit result requires four highs since at most two lows remain.

Let $E$ count the $n$ pair incidences plus the highs omitting exactly a matched triple at this vertex. Each singleton omission $i$ can help $b$ times. A pair mask through $i$ can help only once by disjointness. Therefore

$$
E\ge e=\max(n,b(4-a)),\qquad \sum_i E_i\le2A.
$$

Indeed each triple mask helps at most two vertices since its unskipped triple contains a graph edge. Let $z$ indicate membership in the skipped triple, zero if none. We can require $k\le z$, $d+z+a+e\le10$, and $3(e-n)\le4A-40+2r$ since $E-n\le w$.

The final test minimizes $4e+3a$ independently at each vertex subject to those constraints. The summed minima cannot exceed $8A+3u$. The coefficients were chosen to separate these finite cases and the inequality follows from the two incidence totals. Among 12,068 labeled graphs of minimum degree at least two, 9,089 graph and skip cases enter 24,594 profile comparisons. Every comparison violates the bound, by at least one unit or by an empty local state set. This excludes 29 histories.
