# Partial lower bounds at depths five through seven

The [constructions](README.md#constructions) use 20, 30 and 50 histories. Here we give lower bounds of **15, 19 and 33**, respectively. These are intermediate bounds. The later analyses at [five](../adaptive_middle/README.md), [six](../adaptive_middle/six.md) and [seven](../adaptive_middle/seven.md) close these gaps at 19, 30 and 50. The exact depth-eight proof does not depend on these intermediate results.

Use the [same parameters](eight.md#recursion) $n=a+b+2$ for a restriction of the ten-bit problem. We always have $a,b\le4$. The center consists of answers preserving hardness for the remaining budget. Marks are differences from that center.

## When each column has at most two marks

Suppose the center has weight $a+1$. Every low needs one net deletion, and every high needs one net addition. In particular every row has an odd positive number of marks. With $s$ rows, the total number of low additions and high deletions is at most $\lfloor(2n-s)/2\rfloor$. Every column marked by both classes uses one of these changes. Call such a column shared.

For a class of $r$ rows, form the graph joining two when both mark a column. Take a maximum matching with $u$ edges. One can test that class in $r-u$ queries by testing each matched pair together and each unmatched row individually. A marked answer leaves at most two rows and needs at most one further query. Consequently hardness at depth $d$ requires $r-u\ge d$ for **both** classes.

If $r-u=d$, every mark of an unmatched row must be shared. Otherwise place that row last. Any same-class neighbor is matched and has already been removed on the path of unmarked answers. A nonshared mark now isolates the row in the final query. Moreover, two unmatched rows cannot share marks with the same opposite row. One could test the first via its mark with that opposite row and leave the second until last, when its corresponding mark would isolate it.

Two consequences will be used below.

- For $(n,d,s)=(8,3,7)$, the classes must have three and four rows. Call the smaller one low by complementation. Its three unmatched rows require only shared marks. There are at most four shared columns, so all three odd mark counts are one. Hence the highs require at least seven additions. They have at most five positions available, giving at least one matched pair. Exactly one pair is possible by the inequality. The two unmatched highs would require a shared addition, impossible since every low mark is a deletion.
- For $(n,d,s)=(9,4,10)$, the classes have sizes five and five or four and six. Again at most four columns are shared. In the equal case choose the low side so the center has four ones. Five lows need at least one matched pair and at most one. Its three unmatched lows each have just one mark by the same odd-count argument. The five highs then need at least eight additions, so they also have a matched pair. Their three unmatched rows likewise have a single mark each. These six singleton rows need six distinct shared columns, impossible.

  In the unequal case take four lows. All are unmatched singletons sharing marks with four distinct highs. The six highs require ten additions, exhausting all five possible addition positions at two per column. The high graph has no isolated vertices and maximum degree two, since each high needs one or two additions and the four shared columns exhaust the allowance for high deletions. It contains two disjoint edges. Indeed the endpoints of one edge and their neighbors occupy at most four vertices. Two matched pairs leave two unmatched highs which cannot share an addition with any low.

## Two restrictions near the middle weight

The preceding consequences assumed at most two marks per column. For the indicated center weight we can remove that assumption.

**Eight positions, seven rows, depth three.** At most three marks can occur in a column by the four-row lower bound at depth two. If there are three, the remaining four rows must have the [disjoint-pair configuration](README.md#small-lower-bounds). Complement if necessary to put the sole low $L$ at its center. The six zeros used by the opposite pairs require $b=4$ and a chosen one at the initial position $i$. Thus $a=2$ and $L$ has ones at $i$ and one more position $u$.

Both $i,u$ have at least four ones in the original seven rows. Exactly one other position $z$ is chosen one since the center has weight three. In the four-row configuration only one high has a one at $z$. Thus all three outside rows have a one there. The four rows at $z=1$ form another configuration, with a different sole low $R$. The common high has ones at $i,u,z,z'$ for some $z'$. It contains $R$, which avoids $i$. If $R$ used $z'$, then all four rows at $z=1$ would have a one at $z'$, contradicting the center weight. Thus $R$ uses $u,z$.

Ask $z'$ to isolate the common high. The four remaining high rows add two perfect matchings on the other four positions to $L$ and $R$. Two positions hit both matchings, since their union is a four-cycle or a repeated matching. Those two tests separate all remaining highs from both lows. This contradicts hardness.

**Nine positions, ten rows, depth four.** Every column has at most three marks by the seven-row depth-three bound. A three-mark column would leave a seven-row hard child whose remaining chosen answers must agree with the original center. Switching any one would need at least four rows at depth two in a branch containing at most three. The child would have center weight one above its new low weight. The eight-position exclusion just proved rules this out.

## Excluding thirteen rows at depth five

Pad to 13 rows. By the depth-four bound, each column has at most three marks. Complement so that center weight $t\le5$.

If $t=5$, each selected child inherits all remaining chosen answers since a switch would need at least seven rows at depth three. The nine-position exclusion rules out a child of size ten. All columns therefore have at most two marks. Each class needs at least five members and at most three columns can be shared. A class of five has five unmatched rows, impossible. For sizes six and seven, the six rows need a matched pair since they require six changes in the same direction on five positions. There is room for at most one pair, leaving four unmatched rows that require shared marks. This too is impossible.

Otherwise every high marks a center zero. Three columns covering all highs suffice because a marked branch has at most three rows, requiring at most two further queries. Thus there are $q\ge4$ highs. At $t\le3$, the positive-mark count requires

$$
13(4-t)+2q\le3(10-t).
$$

This forces $t=3,q=4$ and equality. The nine lows would each add just one position to the center, which has only seven zeros.

At $t=4$, the center zeros receive at least $12+q$ marks, giving $q\le6$. Choose two such marks from each high as an edge on the six center zeros. If three vertices hit all edges we are done. Otherwise every three vertices contain an edge. Every vertex must have degree at least two. A vertex of degree one would have four nonneighbors forming a clique, already requiring six edges apart from its own, and an isolated vertex would require a five-clique. Thus there are exactly six edges, every vertex has degree two and $q=6$. All positive-mark slots are used, so every high contains the center and each zero position has two high marks and just one low mark. Four vertices hit the edges by omitting a nonadjacent pair. Query them until a mark appears, then use one center bit missing from that unique low to distinguish it from all surviving highs. This fits five queries.

## Excluding fourteen rows

At most four rows mark any column. A selected child inherits all remaining center answers because a switch needs at least seven rows. Complement as before. For center weights zero through three the count test below already excludes size 14 using only lower depths. Its respective lower bounds are 20, 18, 18 and 17.

**Center weight four.** Each of the six center zeros has at most three marks. To see this, four marks would leave ten rows at depth four on nine positions with low weight four and the same four center ones. In this child at most three rows mark each position. The five center zeros thus have at most 15 marks, so there are at most six highs by counting at least one positive mark per noncenter row and two per high.

Choose two additions from each high as an edge on the five zeros. There is an edge disjoint from a nonedge. Otherwise every pair disjoint from an edge is an edge, forcing the graph to be complete. Indeed two intersecting pairs have a common disjoint pair. Query the three vertices outside that nonedge, putting one endpoint of the selected edge last. These queries hit all highs. The first two marked branches have at most three rows each. On the last query at most two rows can mark the position since the high for the selected edge has already been removed. This fits four queries, a contradiction.

Back on ten bits, at most 18 positive marks are available. At least 13 rows make one and each high makes another, giving at most five highs. As in the thirteen-row argument, three vertices hit their edges so five queries suffice.

**Center weight five.** The nine-position middle-weight exclusion limits every column to three marks. Write $A$ for the five center ones and $B$ for the zeros. Call $i$ in $A$ protected if the single flip at $i$ and a high obtained by flipping $i$ and a pair in $B$ are both present.

Suppose $i$ is unprotected. Ask all positions of $A$, putting $i$ last and an arbitrary other $j$ fourth. The first three marked answers can each be resolved in at most two more questions. After four unmarked answers, the last test suffices since no two opposite rows agree on all of $A$ with only $i$ flipped. Thus the fourth marked branch must require more than one query. All three possible marks at $j$ must occur there, including both labels. Each such row can delete only $j$ or $j$ and $i$ from $A$.

If at least two positions are unprotected, every $j$ outside a chosen unprotected pair can delete only $j$ in its three marked rows, by applying the argument with both choices of last position. There is at most one such low. Hence all three outside positions are protected and require at least six high triple flips in total. With one or zero unprotected positions we need at least four or five high triple flips, respectively. The same argument on $B$ applies to low triple flips.

There can be at most eight triple flips because the total mark count is at most 30 and every row has at least one mark. Consequently each side needs exactly four triple flips and has four protected positions. Their eight required single flips bring the total to at least sixteen rows, impossible.

## Further counts

[The intermediate checker](middle.py) uses the [label-count recurrence](eight.md#counting-possible-child-sizes) with a separate remaining depth parameter. At depth zero both labels must occur. Impossible parameters contribute no count pair. The small lower bounds apply to restrictions because restoring fixed bits gives valid ten-bit histories and constant bits cannot help a tree. A hard set at depth $d$ must also have at least one more row than the lower bound for $d-1$, by asking an informative first query. The checker uses this weak initial floor above depth five, the two middle-weight exclusions above, and the impossibility of two lows and two highs at depth two from the disjoint-pair argument.

With one low, make an edge for each high by choosing two additions to that low. In the graph on $v=b+2$ available positions, independence number must be at most $k=v-1-d$, or the complement of an independent set hits all edges with $d$ queries. In a random vertex ordering, vertices preceding all their neighbors form an independent set of expected size $\sum_i1/(1+\deg i)\ge v^2/(v+2e)$ for $e$ edges, by Cauchy–Schwarz. Hence $2ke\ge v(v-k)$. Apply the complementary bound with one high as well.

All queried budgets are at most 50 per class. Child budgets can never exceed the parent's. The count test gives minima 15, 19 and 33 across the eleven possible center weights. Passing a count test supplies no construction.
