# Independent check of the 98-history minimum

**The minimum is 98.** Every set of at most 97 distinct ten-bit histories of weights four and six admits a perfect deterministic tree using at most eight bit reads on each path. There exists a set of 49 histories of each weight on which the best tree makes one mistake. On this set any specified row can be the sole mistake.

This uses the agreement bits in [the paper](../article/blind.md). Four agreements call for inversion and six for following. All other information available to the rule is fixed. The tree can be tailored to the support and can choose each next position after seeing the earlier answers. The result concerns a hard cap on each path. It gives no bound for free global features, an average query budget, model behavior or realized contract success.

## Reproduce

Run the following command from the repository root with Python 3.10 or later.

~~~sh
python3 -I -B -S paper/astra_next/adaptive_verify/verify.py
~~~

[The verifier](verify.py) includes its tests, imports only the standard library, runs in one process and needs no data files. It took about four seconds of CPU time and under 50 MiB of peak memory on the test machine with Python 3.14.7. Leave assertions enabled.

This is a second implementation of the [eight-read argument](../adaptive_once/eight.md). It shares the critical-child principle and the reductions to six, seven and eight positions. It constructs six-bit supports by joining optimal five-bit tree results, tries all six choices of the two smallest zero branches on seven bits, and tests all 28 coordinate pairs on eight bits. Its count proof uses scalar inequalities and a final weighted sum. It has no dependency on the original hole predicate, support lists, count-pair convolutions or binary searches.

## Why 98 rows suffice

Use a center with five ones on a set A and five zeros on B. Distinguish one position in each part. Include the ten single flips. For each position include all flips of that position and a pair in the other part, subject to one exception. If the single position is distinguished, the pair must contain the opposite distinguished position. This gives $10+2(4\cdot10+4)=98$ rows. Complementing and exchanging A and B swaps the labels, so each has 49 rows.

The verifier filters all 420 permitted words by these conditions. It computes optimal loss directly on residual supports. A leaf pays the smaller label count. With reads left, minimize the sum of the two child losses over all splitting columns. Both children choose their own subtrees. Constant columns can be omitted and a tree can always ignore new information. Thus the recursion gives the exact minimum at each budget.

For a loss of one, each minimizing split has a perfect child and a child with loss one. Taking the union of possible sole errors from all such children gives all achievable sole errors. At a leaf, either singleton label class can supply the error. The check obtains loss one with all 98 sole errors attainable at depth eight, and loss zero at depth nine.

## Critical supports and terminal cases

On $n=a+b+2$ remaining positions a low word has $a$ ones and a high word has $b$ zeros. Call a support **critical** if no perfect tree of depth $n-2$ exists. Adding allowed words preserves criticality. At $n=2$ both labels must be present. At larger $n$ every coordinate must have some answer leaving a critical support. Otherwise the two perfect subtrees for one coordinate combine into a perfect tree. Conversely, a critical child for each coordinate defeats every first query.

Select such an answer at each coordinate. Their vector is a center with $t$ ones. The center need not occur in the support. A selected one leads to $(a-1,b)$ and a selected zero to $(a,b-1)$. At $a=0$ the sole low is the zero word, and every pair of positions must occur as a high. If a pair is absent, test all other positions. If all pairs occur, the all-zero transcript always leaves an unseen pair. Thus the full support is required, and only zero can be selected when $n>2$. Complementation gives the $b=0$ case. At $n=2$ the code allows every formal center weight since there is no remaining query.

The built-in small tests cover all 70,180 supports over these layer pairs on two through five positions. They check the boundary rule and that every actual critical support passes the scalar tests for every admissible center weight. They also verify sole-error tracking by deleting rows through four positions and compare the incidence bounds below with brute-force subset maxima through five positions.

## Six positions by direct joins

For $(2,2)$ there are 30 words. Either selected answer at a coordinate gives a five-bit problem on 15 words. For each of $(1,2)$ and $(2,1)$, direct optimization over all 32,768 supports gives 146 critical supports, each of size at least 11.

Choose the selected bits at coordinates 0 and 1 in all four ways. Insert each specified bit into every five-bit critical child. Join the children only when membership agrees on their intersection. Enumerate all subsets of the words belonging to neither branch. Test every remaining coordinate by direct membership in the five-bit lists. When both answers at coordinate 0 or 1 work, count the support only under the answer one. This tie rule affects only duplicate counting.

| Size | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 |
|---|---|---|---|---|---|---|---|---|---|---|
| Critical supports | 150 | 3,450 | 22,140 | 72,520 | 142,506 | 27,405 | 4,060 | 435 | 30 | 1 |

The total is 272,697. The minimum of 21 supplies the first input to the counting argument.

## Scalar bounds

Write $(p,q)$ for the counts of low and high rows. For each layer pair and center weight, retain all count pairs passing necessary tests. For every weight vector $(x,y)$ in the following list, independently minimize $xp'+yq'$ over the retained child pairs across all child centers.

~~~text
(1,1)  (1,0)  (0,1)  (1,2)  (2,1)  (1,3)  (3,1)  (1,4)  (4,1)  (2,3)  (3,2)
~~~

For parents with at most seven positions, also require $p'\le p$ and $q'\le q$. Dropping those caps for larger parents can only weaken the tests. An empty child list rules out this parent. Different weight vectors can use different minimizing pairs.

For a group of $r$ selected positions of the same bit, let $P$ be the sum of the largest $p$ numbers of matches with these positions among all low words. Define $Q$ similarly for $q$ high words. The program enumerates the words directly. If $z$ is the child minimum for $(x,y)$, every parent must satisfy

$$
xP+yQ \ge rz.
$$

Indeed each actual child costs at least $z$, and each parent row appears once per match. The two groups are tested separately. Induction from the terminal cases proves that these relaxations can never remove a genuine critical support.

Two extra elementary tests enter before seven-bit enumeration.

* At $a=1$, every high triple touching any selected one is forced by the full boundary child. This requires at least $\binom n3-\binom{n-t}3$ highs. Apply the complementary test at $b=1$.
* At $(2,3)$ and $t\ge4$, at least 16 highs are necessary. In any $(1,b)$ problem with $n\ge4$, a selected one forces $\binom{n-1}2$ highs. If all selected bits are zero, the same bound follows by induction by summing the zero children. For $n=4$ each zero child forces one high, and for $n>4$ we have $(n-3)q\ge n\binom{n-2}2$. In particular $(1,3)$ needs 10 highs and $(1,2)$ needs six. Suppose there were at most 15 highs in the seven-bit parent. In any selected one-child at $i$, another originally selected one at $j$ cannot select zero. Its zero-grandchild would need six highs disjoint from the 10 in the original one-child at $j$. Hence at least three selected ones remain in the six-bit child, forcing at least $\binom63-\binom33=19$ highs. This contradiction proves the test. Complementation covers $(3,2)$.

With only the six-bit floor, the lower bounds at $(2,3)$ for $t=0,\ldots,7$ are **35, 33, 31, 31, 33, 35, 36, 39**. The eight-bit floor enters only after the next two steps.

## Seven and eight positions

By permuting positions, fix the seven-bit center to 1110000 in position order. In a support of size 31 or 32 the four selected zero children have total size at most $3\cdot4+16\cdot3+13\cdot2=86$. There are three low words matching all four zeros. Exactly twelve lows and four highs match three. All other words match at most two.

Each of the four children needs at least 21 rows. Consequently **at least two have exactly 21**, and none has more than 23. Try all six pairs of positions for the two size-21 children. Join exactly as before, then fill the remaining 11 possible words to the desired support size. Check the other two zero children against the six-bit catalog and the three selected one children by optimal decision trees.

There are 1,740 compatible joins, 91,890 completions and 360 passes of all four zero tests, counting repeated descriptions. After all seven tests and deduplication there are **3 supports of size 31 and 75 of size 32**. The script directly retests every selected branch of all 78.

Now consider $(3,3)$ with $t=4$. By padding it suffices to exclude 49 rows. Each selected child needs at least 31 rows, leaving at most 18 unselected. In a selected one-child another original one cannot switch to zero, since the resulting $(2,2)$ grandchild needs 21 rows. A child of size at most 32 must therefore retain exactly the other three selected ones by the seven-bit bounds. Complementation gives the same catalog for small zero children.

Only eight words can agree with this center in seven places, and all others agree in at most five by parity. Thus the eight child sizes sum to at most $8\cdot7+41\cdot5=261$. If fewer than two were small, the sum would be at least $31+7\cdot33=262$.

The verifier inserts the fixed bit into the 78 supports in each of the eight orientations and rechecks their chosen branches by direct trees. Try all 28 pairs of small children and all $78^2$ assignments per pair. No mixed-bit pair agrees on the overlap. Each same-bit pair has 1,020 compatible assignments. For their unions the maximum number of rows disagreeing with any one selected bit is 19, 20 or 21 in respectively 1,332, 5,688 and 5,220 cases. All exceed 18, so no union is possible. This proves the floor of 50 at $(3,3,4)$.

## The final gap is one weighted incidence

Run the scalar bounds with both proved floors. At $(3,4)$ the lower bounds on $3p+2q$ by center weight are

~~~text
225  200  192  185  170  182  186  203  216  238
~~~

Each selected one-child of the ten-bit problem therefore contributes at least 170 when each low is counted three times and each high twice. The same bound holds at a selected zero-child with weights reversed. The ten children together require **at least 1,700**.

For a low word matching $u$ selected ones and $v$ selected zeros, its score is $3u+2v$. A high scores $2u+3v$. The sum of the top 97 scores over the 420 distinct words at each center weight follows directly by sorting.

| Center weight up to complementation | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Maximum sum for 97 rows | 1,164 | 1,442 | 1,608 | 1,657 | 1,635 | **1,699** |

At the largest value ten single flips score 22 each and the next 87 words score 17 each. This misses the required total by one. Padding excludes all smaller supports. The 98-row construction completes the proof.

As a check, the program also scans all 11 center weights and all positive label splits of sizes 97 and 98. At 98 only center weight five and low counts 43 through 55 survive these necessary conditions. The construction realizes the balanced split. The other surviving splits remain undecided by this check. The proof establishes the minimum with or without a balance constraint. It does not classify all minimizers or settle the separate minima at depths five through seven.
