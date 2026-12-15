# Exact horizons for the private history test

## From bit queries to binary scores

For a fixed public context, all the information relevant to distinguishing four matches from six resides in a binary word. Let $d$ be the maximum number of bits read on a single trial. Give the reader the displayed producer for free. Complete short paths to $d$ fresh distinct queries, ignoring those extra answers when necessary. With uniform input from the two weight layers, a particular sequence of replies with $j$ ones occurs on exactly $\binom{10-d}{w-j}$ words of weight $w$. For a fixed tree that sequence specifies its entire list of queried positions. The count applies even with adaptive queries.

Thus the largest conditional probability of a correct choice on a fresh trial is

$$
p_d = \frac{1}{420} \sum_{j=0}^d \binom{d}{j}
\max_{w\in\{4,6\}}\binom{10-d}{w-j}.
$$

Use zero for infeasible binomial coefficients. At depth eight the only ambiguous case has four ones among the eight reads. The 70 possible answer strings at that weight each leave one word of either type. This gives $350/420=5/6$.

**The bound cannot be reduced by changing how the private history is chosen.** Consider a reader that samples $d$ distinct positions uniformly, predicts high on a majority of ones, low on a majority of zeros and flips a fair coin on ties. These are likelihood-maximizing decisions on the uniform design by the symmetry and unimodality of the binomial coefficients. On a fixed word the success probability depends only on its weight, and complementation shows the probabilities agree for the two weights. The uniform average is $p_d$, so every word has that probability. Independent reader coins make this true conditional on the entire past even if the auditor changes the history distribution in response to that past. The word must be fixed before seeing the new reader coins. The tests [enumerate](test_challenge.py) all eight depths, all 420 words and all position sets.

This is a fixed-input certificate question related to the [fractional design problem](../related_update/README.md). A support that no allowed tree labels perfectly witnesses nonrealizability for this particular target. The *dual Helly number* in [Bousquet et al., Definition 2](https://proceedings.mlr.press/v125/bousquet20a/bousquet20a.pdf#page=5) instead asks for a bound covering every unrealizable labeling. No equality to that class-wide number is asserted.

## Ordered rejection regions

Let $X_i=1$ be a correct decision. Under the proposed private uniform sampling, every strategy in the comparison class has $\Pr(X_i=1\mid\text{past})\le p_d$. The alternative for planning is $\Pr(X_i=1\mid\text{past})\ge q=19/20$. A trial with an invalid answer earns zero.

On a probability space with independent uniforms $U_i$, generate each score by comparing $U_i$ with its conditional success probability given the earlier scores. Under the null the resulting string is coordinatewise bounded above by $\mathbf 1\{U_i\le p_d\}$. Under the alternative it is bounded below by $\mathbf 1\{U_i\le q\}$. Rejecting on fewer than $k$ errors or exactly $k$ with no error in the first $s$ trials is an increasing event in successes. Its extreme probabilities therefore equal its probabilities for independent scores at the two boundaries. For an independent success rate $u$ the rejection probability is

$$
\sum_{j=0}^{k-1}\binom{n}{j} u^{n-j}(1-u)^j+
\binom{n-s}{k}u^{n-k}(1-u)^k.
$$

The stated early stops make the same decisions as observing every score. No repeated comparison to an unadjusted significance level occurs. The [planner](design.py) computes the stopping probabilities separately by counting all still-open prefixes and verifies equality with the displayed formula. The first $s$ trials are merely a convenient preassigned subset. At $n=57$, selecting three instead of four gives size 0.025034, just above the 0.025 limit.

## Lower bounds for shorter horizons

It suffices to exhibit two laws that no shorter test can separate at the specified errors. Take independent success rates $p=p_d$ and $q=.95$. A test using fewer observations on some paths can always ignore the remaining scores. For one ordered score string with $j$ errors its probabilities are

$$
a_j=p^{n-j}(1-p)^j,\qquad b_j=q^{n-j}(1-q)^j .
$$

The ratio $r_j=b_j/a_j$ decreases strictly. For randomized tests, spend the available null mass on strings of largest ratio first. Any swap of equal null mass from a lower ratio to a higher one increases power. This is the finite [Neyman–Pearson argument](https://online.stat.psu.edu/stat415/lesson/26/26.1). The increasing rule, with a coin at the boundary, attains the bound for the conditional classes by the coupling above. Searching over integer $n$ gives the randomized column in the [comparison](README.md).

**No coin.** Let $j$ be the fractional boundary and $t+\rho$ the number of boundary strings covered in the randomized optimum, with $t$ integer and $0\le\rho<1$. Let $V$ be the power there. An arbitrary deterministic rejection region on the score string, including a nonmonotone one, must meet one of two bounds.

1. If it omits a string with $h<j$ errors, the best possible replacement value per unit of null mass is $r_j$ after filling the other better strings. The power is at most $V-(b_h-r_j a_h)$. Take the largest such bound over $h$.
2. Otherwise it includes all better strings. At most $t$ boundary strings fit. Even if the remaining null mass may be spent fractionally at ratio $r_{j+1}$, power is at most $V-\rho(b_j-r_{j+1}a_j)$. Taking fewer boundary strings only lowers this upper bound.

| Reads | Horizon one short | Maximum power bounded by, rounded up |
|---|---:|---:|
| 1–2 | 10 | .726533 |
| 3–4 | 14 | .797292 |
| 5–6 | 23 | .799554 |
| 7–8 | 56 | .797252 |

The exact fractions are in [bounds.json](bounds.json). Failure at $n-1$ implies failure at all smaller horizons because the extra scores could be ignored. This restriction is on a deterministic function of the ordered binary scores alone. Random history identifiers and timing could supply an extra coin.

**Only the count.** Suppose a deterministic test depending only on the number of errors rejects at some counts and $k$ is the largest. Under the conditional null a reader can use independent success probability $p$ until reaching $n-k$ successes and deliberately fail thereafter, for instance by returning an invalid answer. It thereby reaches exactly $k$ errors whenever a full independent sequence has at most $k$. Size control requires the entire lower tail at $k$ to fit. The ordinary threshold then also satisfies the size constraint and contains every count the original test rejects. These thresholds give the final column. The [separate audit](../challenge_audit/README.md) also treats limited randomization.

No new model observations enter these calculations. The guarantees concern a specified probe interface and the stated probability classes. They do not imply frequent correctness for a model meeting a marginal rate in one historical collection.
