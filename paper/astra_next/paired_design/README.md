# How many histories are needed when letter counts are fixed?

**Twenty histories test four reads. Forty exclude every perfect mixed five-position rule at the same four-read limit.** The [ten-column calculation](../balanced_history/README.md) extends to every odd group size. This note gives the sharp minimum for arbitrary weights. It also shows why scoring only the direction of switches can reward a rule that inspects a single letter.

This result concerns the design of a test. It involves no model answers.

## Setup and answer

Fix the request row and all context. There are $m=2h+1$ requests for A and as many for B, $h\ge1$. The executed row also has $m$ of each letter. Read the row as an agreement vector in groups A and B. The number of agreements **in each group** is $h$ on a low row and $h+1$ on a high row. To see why the groups tie, count the executions of A among requests for A and subtract the executions of B among requests for B. The difference is zero. Correct decisions invert the producer at low and follow at high.

A design is a probability distribution on these rows. We allow arbitrary real weights and count distinct positive-mass rows. A reader knows the design and its fixed context. It may inspect at most $k$ individual agreement bits on every path. Free access to the histogram gives no extra information. A fixed reader chooses all positions before seeing a bit. An adaptive reader may choose the next one based on the bits already seen. Accuracy averages over the design. The maximum is unchanged by independent randomization.

A **mixed** set of $m$ positions uses at least one position from each group. The reader on it may compute any function of those bits.

| Positions per group | Three-read ceiling | Adaptive $m-1$ ceiling | Minimum support at the latter ceiling | Minimum also defeating every fixed mixed $m$ |
|---:|---:|---:|---:|---:|
| 3 | 1 | 2/3 | 6 | 12 |
| 5 | 7/10 | 7/10 | 20 | 40 |
| 7 | 22/35 | 5/7 | 70 | 140 |
| 9 | 25/42 | 13/18 | 252 | 504 |

**Theorem.** The smallest achievable ceiling for an adaptive $m-1$ reader is $1-(h+1)/(2m)$. At that ceiling every design uses at least $2\binom{m}{h}$ rows. If no mixed set suffices for perfect classification, the minimum is exactly $4\binom{m}{h}$. Both minima hold for equal slots too. The second proof uses the restriction on adaptive readers.

## A reader that never switches the wrong way

For an odd budget $k=2r+1\le m$, the minimax accuracy for both fixed and adaptive readers is

$$
A_k=\frac{1}{2}\left(1+\frac{\binom{h}{r}^2}{\binom{m}{2r+1}}\right).
$$

An even positive budget has the same minimax value as the preceding odd budget. Zero queries give a minimax value of one half.

Choose a uniform $k$-subset within group A and use majority. Couple low and high A vectors by changing one zero to one. The answer changes precisely if the sample contains that bit, $r$ of the other $h$ zeros and $r$ of the $h$ ones. Its probability is the ratio in the formula. There are no changes in the other direction. By permutation symmetry and complementation, the probability of choosing correctly is the same on every row of either class and equals $A_k$. Some fixed subset therefore does at least this well on any given design.

For the converse, choose the class fairly. Within group A draw a uniformly random vector with the specified number of ones. In B copy the A bits through any one permutation. Even with the permutation supplied, repeated reads of the same underlying bit supply nothing. An optimal rule can take $k$ distinct samples without replacement because the remaining A positions are exchangeable conditional on every previous observation. At $s$ observed ones the likelihood ratio of high to low on the common support is

$$
\frac{\binom{h+1}{s}\binom{h}{k-s}}{\binom{h}{s}\binom{h+1}{k-s}}
=\frac{h+1-k+s}{h+1-s}.
$$

Where only one class is possible use that class. Otherwise majority is optimal. For even $k$, resolving ties with a fair coin is equivalent in expectation to discarding one uniformly chosen sampled bit and taking majority. This proves the converse for all budgets. Any mixture over permutations **independent of the class and A vector** retains the bound even if the mixture component is revealed. Substituting $k=m-2$ gives the stated $m-1$ value.

For the copy mixtures, each fixed odd subset in A has accuracy $A_k$. In **any** complete pairing of equally weighted low and high rows by correcting two mismatches, one in each group, the majority rule cannot reverse the wrong way. Its fraction of pairs with the desired switch is therefore exactly $2A_k-1$. With $m=5$, a single position switches correctly on four of twenty pairs and a triple on eight. Both are perfect conditional on switching. Reading all five makes all twenty switches.

The reduction to sampling without replacement uses the standard two-weight argument for symmetric Boolean promises. See [Xu et al., §4, preprint v1](https://arxiv.org/html/2611.38909v1) and the [literature comparison](../related/design.md). Here symmetry in one group gives a sharp bound across designs. The next argument concerns what **any** design at that bound must look like.

## Why no smaller design works

Let $U,V$ denote the minority $h$-sets in A and B. They mark ones on low histories and zeros on high ones. Write $C=\binom{m}{h}$ and $d=1/(2C)$. Assume the adaptive $m-1$ ceiling is attained.

**1. Uniform marginals are forced.** Drop a uniformly random A position and break ties fairly among the remaining $2h$ votes. Every row incurs error $(h+1)/(2m)$. No fixed omission can improve the average, so every fixed omission ties. No particular observed tie cell can have unequal class masses, since changing its answer would improve the score. Consequently the low mass at $U=S$ equals the high mass at $U=T$ whenever $S,T$ are disjoint. Omit the one position outside $S\cup T$.

Any two $h$-sets differing by one element share a disjoint $h$-set, the complement of their union. Successive replacements connect all $h$-sets. Thus every set in each class has marginal mass $d$. The same applies in B. This proves the first minimum since a single copy attains it.

**2. An adaptive last read forces additive conditional means.** Fix a B position $q$. Define $a(S),b(S)$ as the joint masses at $U=S,\ q\in V$ in the low and high classes, respectively. Query $q$ and $2h-2$ A positions. Then query one more A position and take the majority of the $2h-1$ A bits, ignoring the value of $q$ in that final vote. Every choice of a fixed last position attains the ceiling by step 1.

Consider the branch where $q$ returns one and the queried A positions have ones on $H$ and zeros on $G$, each of size $h-1$. If the last position is $i$, the mass of errors on this branch is

$$
a(H\cup\{i\}) + d - b(G\cup\{i\}).
$$

A low error needs the last A bit to be one. A high error needs it to be zero. The B bit at $q$ records minority membership for the former and its complement for the latter. Every choice among the three remaining A positions must have the same branch loss. Otherwise we could make an adaptive improvement solely on that branch. This equality also holds on an empty branch.

For remaining positions $i,j$, the difference $a(H+i)-a(H+j)$ thus equals $b(G+i)-b(G+j)$, using $+$ for adjoining one position. Among the $2h-1$ positions outside $i,j$, any two neighboring $(h-1)$-sets again share a disjoint $(h-1)$-set. Consequently both differences depend only on $i,j$. When $h=1$ both sets are empty.

These differences telescope by using a common $(h-1)$-set avoiding any three specified positions. They therefore equal $t_i-t_j$ for some numbers $t_i$. On subtracting $\sum_{i\in S} t_i$ from each array, only a constant per array remains. Both constants are the same since the two totals are equal by B uniformity. Distribute the common constant over the $h$ summands and divide by $d$. For either class $c$,

$$
\Pr(q\in V\mid U=S,c)=\sum_{i\in S} x_{iq},\qquad \sum_{i=1}^m x_{iq}=1.
$$

The last equality follows by averaging over uniform $S$ and using $\Pr(q\in V\mid c)=h/m$. We need no sign assumption on individual coefficients.

**3. A unique partner would give a perfect mixed reader.** With fewer than $4C$ positive-mass rows, at least one of the $2C$ class and A-set combinations has a single B partner. Say $U=e$ forces $V=f$ in one class. Set $X=|U\cap e|$ and $Y=|V\cap f|$. Define $r_i=\sum_{q\in f}x_{iq}$. Then $\sum_i r_i=h$ and $\sum_{i\in e}r_i=h$ by the forced partner. Step 2 uses the same coefficients for both classes.

Within either class, conditional on $X=t$, the uniform $U$ includes each element of $e$ with chance $t/h$ and each element outside with chance $(h-t)/(m-h)$. The coefficients outside sum to zero. Hence

$$
E[Y\mid X=t,c]=E\left[\sum_{i\in U}r_i\mid X=t,c\right]=t.
$$

The two overlaps have identical marginal distributions by step 1. It follows that $E[XY\mid c]=E[X^2\mid c]=E[Y^2\mid c]$. The squared difference has expectation zero. Thus $X=Y$ on **every** supported row. Replace the $h$ A positions of $e$ by the $h$ B positions of $f$. This mixed set preserves the total number of minority bits in A, and hence the total number of ones, in either class. Its majority is always correct.

**4. Two copies suffice.** Mix the identity copy with a copy through a full cyclic shift, equally. Their supports are disjoint since no nonempty proper subset is invariant under the shift. A fixed mixed set covers all $m$ underlying bits in at most one component. Otherwise the nonempty proper set of omitted A positions would equal both the chosen B indices and their cyclic translate. In the other component some A bit goes unseen. Change just that underlying bit from zero to one in a low vector with $h$ ones elsewhere, updating both copies. The observed mixed positions stay unchanged while the target reverses. This proves the second minimum.

For $m=1$ there is no mixed set. The optimal zero-query design simply gives the two outcomes equal weight. For larger groups, a mixed-set restriction differs from forbidding a reader from consulting all $m$ A bits. Reading all of A or all of B is always perfect. No assertion here excludes a more general computation on the whole log.

## Reproduce and try to break the calculation

~~~sh
python3 -B -S -m paper.astra_next.paired_design
python3 -B -S -m unittest -q paper.astra_next.paired_design.test_proof
~~~

The first command checks [the recorded sizes](sizes.json) without opening responses. For $m=3,5,7,9$ it counts correct decisions by the larger of two hypergeometric masses at every sample count. For $m\le7$ it separately minimizes errors over adaptive trees on the explicit two-copy schedule, without giving the tree the shift. For all four sizes it constructs and verifies a low and high collision for **every** fixed mixed $m$-subset, 52,316 projections in total.

A second check writes the linear equations for all adaptive last-read choices of step 2, using two arrays of $C$ variables. Their ranks modulo two are 2, 14, 62 and 242. A nonzero minor modulo two is nonzero over the rationals. Thus at most $m+1$ dimensions remain before equating totals. Shared additive coefficients and two intercepts already supply that many, since adding the same amount to every coefficient can be canceled in both intercepts. This check uses no positivity constraints.

The tests compare the actual 40-row schedule to the construction, verify all within-group one-, three- and five-bit majorities and include a broken example. A rotation by three is a full cycle on five letters. On nine letters it preserves positions 0, 3 and 6 as a set. The mixed rule replacing those three A bits by their B counterparts then classifies every row. Merely taking two different permutations is insufficient.
