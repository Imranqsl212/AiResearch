# When to retry a shared result

**With a known distinguishing count and payment per draw, stop now or run until the first hit.** The best expected net gain over guessing is

$$\max\left\{0,\ v-c\frac{N+1}{D+1}\right\}.$$

Here $1\le D\le N$, $c\ge0$, and $N$ counts only inputs remaining after the shared result. The displayed cost applies if the run continues. Stopping immediately costs zero.

## Information and timing

The requested program has equal prior odds. A fixed producer matches it with probability $q$ and answers every retry. A hit identifies that producer, so following it for $q\ge1/2$ and reversing it otherwise gains $v=|q-1/2|$ under unit error loss. The random test order is independent of the customer and producer. Literal independence of the producer and customer would imply $q=1/2$.

The order is uniform without replacement and independent of any hidden layout of distinguishing inputs. A missed input reveals no information about the customer or producer reliability. Even if its name updates beliefs about which inputs distinguish, the next draw among $n$ remaining inputs still hits with probability $D/n$. Choosing inputs freely, changing producers, or learning about the requested program from misses would require a new calculation.

## Proof and exact check

With $D$ fixed, the value after any string of misses depends only on $n$. Comparing the next draw to stopping gives

$$V_n=\max\{0,\ -c+(D/n)v+(1-D/n)V_{n-1}\}.$$

At $n=D$ the next draw hits for sure. Equivalently, consider a cap of $k$ draws with early stopping at a hit. Increasing the cap by one changes expected net gain by

$$\Pr(T>k)\left(\frac{Dv}{N-k}-c\right),$$

where $T$ is the first hit position and $0\le k\le N-D$. The sign can change only from negative to positive. A cap of zero or $N-D+1$ therefore maximizes gain. Ties are possible. Randomization cannot improve this maximum. By symmetry the $N-D$ misses split into $D+1$ gaps of equal expected size around the hits, so $E[T]=1+(N-D)/(D+1)$. If $D=0$, no hit is possible and stopping is optimal.

## Paying for a fixed number up front

For $0\le k\le N$ the expected payoff becomes

$$v\left(1-\frac{\binom{N-D}{k}}{\binom Nk}\right)-kc.$$

The $k$th marginal payoff is $v\binom{N-k}{D-1}/\binom ND-c$, with impossible binomial coefficients zero. These marginals decrease weakly even after averaging over a prior on $D$, so buy the positive ones and optionally any zero ones. The endpoint rule can fail. With $(N,D,v,c)=(3,2,2/5,1/5)$, buying just one draw uniquely maximizes prepaid gain at $1/15$. Metered retries earn $2/15$.

A positive prepaid gain requires $c<vD/N$. The metered threshold is $c<v(D+1)/(N+1)$. If only a lower bound $D\ge d>0$ is known and the criterion is worst-case gain, both guarantees are sharp at $D=d$. More distinguishing inputs help the policies chosen for $d$, and the allowed case $D=d$ caps any guarantee.

## Hidden counts and informative misses

* **Count uncertainty.** Let $N=10$, $D$ equally likely 1 or 10, $v=2/5$ and $c=7/50$. The first draw hits with probability $11/20$. A miss leaves one hit among nine, making five further draws necessary on average to reach it. Stop after that miss. One draw earns $2/25$, while insisting on a hit earns $-11/200$.
* **Miss identities.** Let $N=4$, $v=2/5$, $c=11/50$. Choose one of two equally likely layouts independently of the customer. The miss sets are $\{a\}$ and $\{b,c,d\}$. A hit returns the producer label and a miss returns a shared symbol. With only miss counts, caps zero through four give $0,-1/50,-3/100,-7/200,-1/80$. With names, try once. A miss on $a$ guarantees a hit next. Any other miss leaves one hit among three and makes stopping optimal. The resulting gain is $-1/50+(1/8)(9/50)=1/400$. Names matter here because they reveal the hidden count.

## Reproduce

Run `python3 -I -B -S paper/astra_next/retry_audit/verify.py` with Python 3.10 or later. [verify.py](verify.py) has no imports or data inputs. `known(N, D, v, c)` accepts nonnegative integers, fractions or numerator-denominator pairs. It returns reduced pairs under `sequential` and `upfront` plus all maximizing `upfront_sizes`. `hidden(N, layouts, v, c)` takes equally weighted integer hit masks, with repetitions allowed. It sums over surviving layouts and remaining orders for each subset of inputs. This second calculation is exponential in $N$ and intended for small examples.

The self-test compares the recurrence against all hit-position sets through ten inputs across 9,085 price cases. It checks name invariance on 2,223 families of layouts with fixed count through five inputs, then compares the hidden-layout calculation to all 1,024 ordered-history policies on each of 127 nonempty three-input families.
