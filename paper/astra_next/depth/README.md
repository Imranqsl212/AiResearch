# A five-position test can fail when the positions depend on earlier answers

In the [four-versus-six experiment](../identification/README.md), a rule predicts **invert** on ten-bit histories with four ones and **follow** on those with six. A bit denotes agreement between request and execution. Keep all other information fixed and hide row identity. A rule knows the design. Its only observations of the active row come from individual positions, with a limit **on every row**.

The designer wants to force the best rule to make as many mistakes as possible. At five and six reads the largest possible error is **11/42**. Equal difficulty at the two budgets conceals a difference in the number of distinct histories needed.

| Rule | Any weights | Equal weights | Balanced classes | Balanced and equal weights |
|---|---:|---:|---:|---:|
| Five positions chosen in advance | 210 | 210 | 210 | 210 |
| Five positions chosen adaptively | 210 | 210 | 308 | 420 |
| Six positions, either type | 420 | 420 | 420 | 420 |

Each entry is a sharp minimum support. Weights are positive on that support. Balance means equal total probability on four and six. On one balanced 210-row test below, every lookup on five fixed positions makes at least 55 mistakes. Changing the positions according to earlier answers cuts the number to **41**.

These finite design results follow the local history panel. None of the additional histories represents a new model observation. A full prompt also makes other features available. [Inspect the rules](../demo/index.html#limits) on the same history. A [second derivation](../depth_check/README.md) characterizes every optimal adaptive distribution at depth five and shows that both smallest examples are unique up to permutation and complementation.

## The common error and the first lower bounds

Represent a low history by its four-set of ones $B$, a high history by its four-set of zeros $B$. Add their probabilities to get the canonical mass $m_B$. There are 210 possible $B$. On any row, majority on five uniformly sampled positions makes an error when at least three positions are in $B$. This occurs in $4\binom{6}{2}+6=66$ of 252 choices. Thus some fixed five-position rule has error at most $11/42$. Six-position rules may ignore one read.

On 420 uniform histories the bound is attained. Given any answer word with $r$ ones in $k$ distinct reads, low and high completion counts are $\binom{10-k}{4-r}$ and $\binom{10-k}{6-r}$. This holds even if a position depends on earlier answers. A leaf fixes precisely the positions and answers seen on its path. Pad shorter paths with unused queries. Taking the smaller count at each leaf gives 110 mistakes for either depth. Majority minimizes errors, with ties free at six.

Equality at five requires **all fixed five-position majorities** to err with probability $11/42$. Otherwise one beats their average. The same holds at six. Consequently for each five-set $A$,

$$\sum_{|A\cap B|\ge3}(m_B-1/210)=0.$$

At six, omitting one uniformly random position implements majority with a fair tie. Every deterministic way of resolving those ties must be equally good. Within each tied word the two labels therefore have equal mass. Write $s_B$ for low mass minus high mass. Adding the ties on each six-set $A$ gives

$$\sum_{|A\cap B|=3}s_B=0.$$

Both matrices have full column rank. Write the unknowns as $v_B$ and put $z(S)=\sum_{B\supseteq S}v_B$. Induct on $t=|S|$ from zero through four. If all lower orders vanish, the total of $v_B$ with $|B\cap S|=r$ is $(-1)^{t-r}\binom{t}{r}z(S)$ by binomial inversion. Indeed its order-$j$ binomial moment is the sum of $z$ over $j$-subsets of $S$. Add all equations with $A\supseteq S$. For $k=|A|$ and allowed intersection sizes $J$, the coefficient of $z(S)$ is

$$\sum_{r=0}^t(-1)^{t-r}\binom tr
\sum_{j\in J}\binom{4-r}{j-r}\binom{6-t+r}{k-j-t+r}.$$

Invalid coefficients count as zero. For five with $J=\{3,4\}$ the coefficients are $66,30,8,-3,-6$. For six with $J=\{3\}$ they are $80,20,-4,-8,-4$. None vanish. At $t=4$ we have every $v_B=0$.

Thus $m_B=1/210$ is necessary at either depth. At six also $s_B=0$, forcing the **unique uniform 420-row design**.

## What adaptivity adds at five

Let $p_B$ be 210 times the low mass at $B$. High mass in these units is $1-p_B$. To attain the worst error against an adaptive rule, these numbers must have the form

$$p_B=a+\sum_{i\in B}w_i,\qquad \sum_i w_i=0.$$

Here $a$ is the total probability of low histories. To see the restriction, fix a four-read prefix with ones on a pair $T$ and zeros on a disjoint pair $U$. All six choices for the last read must give the same mistake mass on this prefix under majority. If one were better, change the last read of a fixed majority only on this branch to beat $11/42$.

Compare last positions $x$ and $y$. On the other eight points set $f(W)=p_{W+x}-p_{W+y}$ for triples $W$, where $+$ adjoins a point. For the last read $x$, a majority mistake puts $x$ in the canonical block. The block is completed from $T+x$ for low histories or $U+x$ for high ones. The terms containing both $x$ and $y$ cancel in the comparison. For every disjoint $T,U$ on the eight points we obtain

$$\sum_{z\notin T\cup U} f(T+z)=\sum_{z\notin T\cup U}f(U+z),$$

with both sums restricted to these eight points.

Write $F=\sum f(W)$ and $d(S)=\sum_{W\supseteq S} f(W)$. For $T=\{i,j\}$ sum over all disjoint $U$. Each term on the left occurs ten times. Each triple disjoint from $T$ occurs three times on the right. This gives

$$10d(ij)=3[F-d(i)-d(j)+d(ij)].$$

Summing over $j$ gives $32d(i)=12F$, since $\sum_{j\ne i}d(ij)=2d(i)$. Thus every pair sum equals $3F/28$. Subtracting the original equality from these equal pair sums shows that on any four-set the four values of $f$ on its triples have equal sums across every partition into two pairs. They must all agree. Single-element exchanges connect all triples. Hence $f$ is constant.

The change in $p$ on replacing $y$ by $x$ is therefore independent of the remaining triple. For any three points these changes add by keeping the same disjoint triple. They are differences $w_x-w_y$. Center the weights. All four-sets communicate by exchanges, proving the displayed form. We use it as a necessary condition only.

## Why balance forces at least 308 histories

Under balance $a=1/2$. Call a block saturated if $p_B=0$ or $1$. Every other block needs both orientations. Only the largest and smallest sums of four weights can saturate, at $1/2$ and $-1/2$.

Consider a largest sum. Suppose $h$ weights strictly exceed the fourth largest weight and $r$ equal it. There are $\binom{r}{4-h}$ maximizers. For more than 56 maximizers, either at least eight weights tie at the top or a single largest weight sits above nine tied others.

* With at least eight equal largest weights $u$, the smallest four sum to $-6u$, by removing six copies of $u$ from the total. Thus $4u$ cannot reach $1/2$.
* With a unique largest above nine equal others the largest four sum to six times the magnitude of a small weight. If this reaches $1/2$, the smallest four fall short in absolute value. There are 84 maximizers and no saturated minimizers.

The same argument applies with signs reversed. Otherwise at most 56 of each kind saturate. This gives at most 112 saturated blocks, hence support at least $420-112=308$. When all histories have equal weight, constant $m_B$ forces either one orientation everywhere or two everywhere. The first would require 210 saturated blocks.

## Constructions and verification

**One fixed value.** Take every admissible word with position zero equal to one. There are 84 low and 126 high words. A rule can be told the fixed bit for free. Five distinct queries among the other nine leave four unseen. An answer word with $r$ ones has $\binom4{3-r}$ low and $\binom4{5-r}$ high completions regardless of path. Summing the smaller count with multiplicity $\binom5r$ gives 55 mistakes. This proves the 210 bound without balance.

**Two fixed-value tests mixed.** Put half the mass on that distribution and half on the distribution with position one equal to zero. The second has reversed class counts by complementing and permuting positions. Any adaptive tree incurs at least $11/42$ error on each component. A weighted mixture retains the guarantee. The 112 blocks containing just one of those positions are saturated. The other 98 split between orientations. This attains 308 with balance. The full uniform schedule attains 420.

**Balanced fixed positions.** Number positions 0 through 9. Take the seven four-sets with integer masks 15, 39, 45, 101, 102, 116 and 232, with bit $i$ marking position $i$. In each half simultaneously relabel the local indices by $i\mapsto ci+d$ modulo five, using the same nonzero $c$ and the same $d$. Use low orientations for all resulting blocks and high orientations elsewhere. A finite search under these symmetries supplied the representatives. Verification needs no solver. The union has 105 blocks, and direct enumeration of all 252 fixed five-position projections gives exactly 55 errors each. The adaptive minimum is 41.

| Schedule | Distinct histories | Integer mass | Best fixed five errors | Best adaptive five | Best adaptive six |
|---|---:|---:|---:|---:|---:|
| fixed210 | 210 | 210 | 55 | 41 | 22 |
| bit210 | 210 | 210 | 55 | 55 | 35 |
| mix308 | 308 | 420 | 110 | 110 | 70 |
| full420 | 420 | 420 | 110 | 110 | 110 |

~~~sh
python3 -B -S paper/astra_next/depth/design.py
python3 -B -S paper/astra_next/depth/design.py --export mix308
~~~

[The checker](design.py) also enumerates all 511 nonconstant patterns of ties among the weights to verify the extreme count. The second command prints a possible test. Within a block replace agreement bits by execution letters using the [same fixed request string](../identification/README.md), independently shuffle and hide all indices. For mix308 weight the judgments by the supplied masses. Simply averaging 308 responses would change the result.
