# Excluding 97 histories at adaptive depth eight

The [construction](README.md#constructions) needs 98 rows. The reverse inequality is a computer-assisted argument. [critical.py](critical.py) checks the finite steps below in a few seconds. This argument is specific to the two weights and to exact prediction at every row.

## Recursion

Use $n=a+b+2$ unfixed bits. Low words have $a$ ones and high words have $b$ zeros. Call a support critical if it is hard at depth $n-2$. A chosen one at the first coordinate leaves parameters $(a-1,b)$ and a chosen zero leaves $(a,b-1)$. Here a chosen answer means one for which the remaining support is critical. Such an answer must exist at every coordinate. The choices together form the center. Its weight $t$ counts chosen ones. A complete binary decision tree can choose its next coordinate separately on each branch, which is exactly why this recursion is necessary and sufficient.

With $a=0$, the sole low is the zero word and highs are pairs. To resist $n-2$ queries all pairs must be present. If a pair is absent, ask all other positions. If all pairs occur, two untouched positions always hide one. Thus only the full support works, and for $n>2$ all chosen answers must be zero. Complementation exchanges $a,b$, both labels and both center bits. At $n=2$ the terminal test is the presence of both words.

## Counting possible child sizes

For each $(a,b,t)$ keep a list of pairs $(p,q)$ such that every possible critical support with those parameters has at least one listed pair below or equal to its low and high counts coordinatewise. The list can include impossible cases. Discard any pair dominated by a smaller pair. For a union of lists concatenate and discard dominated pairs. For sums take all pairwise sums before discarding. These operations preserve the lower-bound property.

For a candidate count $(p,q)$ consider all $t$ selected one-branches together and then all $n-t$ selected zero-branches. For a weight $w$ word with $j$ ones on the chosen one-positions, its contributions to these sums are $j$ and $n-t-w+j$ respectively. Exactly

$$
\binom{t}{j}\binom{n-t}{w-j}
$$

words have that profile. Summing the largest $p$ contributions for weight $a$, or the largest $q$ for weight $a+2$, gives an upper bound for each label's available total. Each child consumes a pair from its list and can use no more than $(p,q)$ individually. Reject unless some sum of the required number of child pairs fits both totals for that group.

Two refinements use the same counts.

- If $a=1$, fixing any selected one leads to the complete boundary case. All high triples touching at least one chosen one-position must therefore be present. Apply the complementary test when $b=1$.
- Consider fixing position $i$ and then position $j$. If the chosen answer at $j$ inside this child differs from the original chosen answer at $j$, the resulting grandchild and the original $j$-child are disjoint. Their count lists must have a sum fitting $(p,q)$. Test each direction separately. A forbidden one-to-zero switch gives a lower bound on the child's center weight equal to the number of remaining chosen ones. A forbidden zero-to-one switch gives that same number as an upper bound. Union the child lists over the permitted interval. No consistency between other switches is assumed.

The tests become weakly easier when either count increases. Available totals rise, permitted center intervals can widen and any old fitting pair still has a representative below it. For each increasing $p$ the checker binary-searches the minimum $q$ only below the best previous value. The first small consequence needed next is that $(1,2)$ needs at least 11 of its 15 words.

## Six and seven bits

A **hole** is a missing word in the two layers. On $(1,1)$ at most one hole is allowed. Two distinct holes differ somewhere and both answers there would leave an incomplete boundary problem. One hole can be avoided in every column.

More generally on $(1,b)$ for $b>1$, in each column either no hole has a one or the holes with zero must be admissible for $(1,b-1)$. This follows directly from the complete boundary condition on the one-branch. Apply the reverse rule for $(b,1)$. At $(1,2)$ the previous count also limits the number of holes to four.

1. For $(2,2)$, enumerate hole subsets of the 30 words in increasing index order. After adding a hole, require at every position an admissible one-branch or zero-branch by the thin-layer rule above. An inadmissible set stays inadmissible when enlarged. There are 272,697 admissible sets, with at most nine holes. Thus **21 rows are required**.
2. Use that bound in the count recursion. At $(2,3)$ it gives at least 31 rows overall and at least 33 if $t\ge4$.
3. For $(2,3)$ with $t=3$, fix the first three chosen answers to one by permutation. Enumerate every critical support of size 31 or 32. The four selected zero-branches each need 21 rows. At most three words contribute four incidences to these branches, at most sixteen more contribute three, and the rest contribute at most two. Thus their total is at most $3\cdot4+16\cdot3+13\cdot2=86$. The smallest branch has size 21, the next at most 22, and neither remaining branch exceeds 23.
4. Assign the two smallest branches to positions 6 and 5. Enumerate both by the six-bit catalog, requiring identical membership on their overlap. The unfixed membership concerns exactly the eleven words with ones in both positions. Try every completion to the required size. Check the two other zero-branches against the catalog and the three one-branches by the $(1,3)$ rule. Restore all permutations of the four zero positions. This gives **3 supports of size 31 and 75 of size 32** for this fixed center.

## Eight bits, then ten

Consider $(3,3)$ at $t=4$. It suffices to exclude size 49, since enlarging a critical support preserves its chosen answers. Each selected child has at least 31 rows, so each unselected branch has at most 18. In a chosen one-child, a different chosen one cannot switch to zero. That would require a $(2,2)$ grandchild of size at least 21 in an unselected branch. Thus its center weight is at least three. If the child has at most 32 rows, the previous count forces weight exactly three, with the original remaining ones. For a zero-child use complementation. Hence the seven-bit catalog covers every child of size at most 32.

At most eight words agree with the center at seven positions. All others agree at most five times, by parity. The total size of all chosen children is therefore at most $8\cdot7+41\cdot5=261$. If at most one were of size at most 32, the total would be at least $31+7\cdot33=262$. Choose any two small children.

By permutation and complementation there are two cases, equal chosen bits or different bits. Reinsert their fixed bits into the 78 catalog supports and test all pairs. Membership must agree on their intersection. No pair with different bits agrees. For each of the 1,020 agreeing pairs with equal bits, let $U$ be the union of the two children. Some chosen branch contains fewer than 31 words even if **all** $49-|U|$ remaining rows were put into it. Thus 49 rows are impossible at this center weight.

Finally use 50 as the floor at $(3,3,4)$ in the count recursion. The following are necessary lower bounds in order of center weight starting at zero.

| $(a,b)$ | Bounds by $t$ |
|---|---|
| $(2,2)$ | 24, 22, 21, 21, 21, 22, 24 |
| $(2,3)$ | 35, 33, 31, 31, 33, 35, 36, 39 |
| $(2,4)$ | 48, 47, 43, 43, 46, 50, 52, 55, 58 |
| $(3,3)$ | 65, 58, 55, 54, 50, 54, 55, 58, 65 |
| $(3,4)$ | 90, 83, 81, 79, 69, 75, 80, 84, 88, 99 |

The final test uses the full pairs of counts, including the tradeoff between the labels. For $(4,4)$ **none** of the 96 splits $(p,97-p)$ passes at any $t$ from zero to five. Complementation covers all other center weights. Padding covers every smaller size. This proves the lower bound of 98.
