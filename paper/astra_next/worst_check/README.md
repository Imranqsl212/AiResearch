# Independent check of the uniform power question

For the [draft scoring scheme](../registration/README.md), let $X,Y$ be one
owner's raw minus masked preservation and repair contrasts. Write $\mu_X,\mu_Y$
for the equally weighted averages of their expectations across $J$ independent
owners. Allow arbitrary laws of complete grade vectors, including dependence
within an owner. Require size at most $1/40$ whenever $\mu_X\le0$ or
$\mu_Y\le-0.05$. The power target is 80% at $(0.05,0)$.

* At **4,122 owners** every such decision, even a randomized one observing
  all grades, has power **at most 0.799789015144150964** under one admissible law.
* At **4,200 owners** a randomized construction has uniform joint power
  **at least 0.800182680603773838**, using the CDF comparison stated below.

Thus the least sufficient even size for this class of tests lies between
4,124 and 4,200 inclusive. This is a theoretical bracket for the primary claim
alone. It gives no guarantee for missing grades, an observed point target, an
absolute repair floor or a feasible sampling frame.

The draft's own rule requires positive sample variance. At every owner, assign
F to every primary cell except for a single K at raw rate 5 in one context.
This legal constant vector yields $(0.05,0)$ and zero sample variance, so the
draft rule has zero power at this law for every $J$.

The [sharper obstruction](../triple/README.md) and [sufficient test](../owner_limit/README.md) now identify 4,126 as the minimum. The calculations here verify the earlier bracket independently.

## A three-vector obstruction

Each string gives the grades at raw rates 1, 4, 5, 6 and 9 followed by masked,
confirm-keep and confirm-change. The two context types each occur twice.

| Vector | Start equals producer | Start differs from producer | $(X,Y)$ |
| --- | --- | --- | --- |
| A | KKKKKRKR | KKKKKRKR | $(1,-1)$ |
| B | RRRRRKKR | RRRRRKKR | $(-1,1)$ |
| C | RRKKKFKR | KKRRRFKR | $(0.7,0.7)$ |

In C, K receives all raw preservation weights above five and two of the four
weights of five. R receives the complementary repair weights. Each total is
70 out of 100, and masked F contributes zero. Confirmations are fixed throughout.

Use the following one-owner probabilities in A, B, C order, independently and
identically at every slot. Write $c=1/28-12/10000$ and $d=1/28-13/10000$.

| Law | Probabilities | Mean condition |
| --- | --- | --- |
| $P$ | $(277,263,20)/560$ | $(\mu_X,\mu_Y)=(0.05,0)$ |
| $Q$ | $(0.5-0.85c,0.5-0.15c,c)$ | $\mu_X=0$ |
| $R$ | $(0.525-0.15d,0.475-0.85d,d)$ | $\mu_Y=-0.05$ |

For an ordered sequence $s$ let $p_s,q_s,r_s$ be the three product probabilities,
and let $\phi_s\in[0,1]$ be the conditional probability of rejection. Level at
the two nulls implies

$$
\begin{aligned}
E_{P^J}\phi
&= 3E_{Q^J}\phi+3E_{R^J}\phi+\sum_s\phi_s(p_s-3q_s-3r_s)\\
&\le 6/40+\sum_s(p_s-3q_s-3r_s)_+\\
&= 6/40+1-\sum_s\min(p_s,3q_s+3r_s).
\end{aligned}
$$

Sequences with the same counts have the same product probabilities. The
multinomial multiplicity can be taken inside the minimum. This groups the sum
exactly even for decisions that depend on order. The bound also applies to
smaller sizes, since a decision on fewer owners can ignore the extra i.i.d.
draws and retain its rejection probabilities under these three laws.

### Certified arithmetic

The [verifier](verify.py) works with integer lower bounds on multinomial
probabilities multiplied by $S=10^{32}$. For probabilities $(u,v,w)/D$, it
starts at $a=\lfloor Ju/D\rfloor$, $k=\lfloor Jw/D\rfloor$, $b=J-a-k$ and takes
the floor of

$$
S\binom Jk\binom{J-k}a u^a v^b w^k/D^J.
$$

It first varies the count of C against B with A fixed. From each of these
anchors it varies A against B with C fixed. For a pair of counts $(i,m-i)$
with weights $u,v$, the next mass to the right is the current mass times
$(m-i)u/((i+1)v)$. To the left the ratio is $iv/((m-i+1)u)$. All factors are
positive. Flooring after each step preserves a lower bound, and all skipped
cells get lower bound zero. Only one row per law is needed at a time.

Taking the minimum of these lower masses gives a lower bound on overlap and
therefore an upper bound on power. Let $\delta_P,\delta_Q,\delta_R$ denote
the three differences between one and the summed lower probabilities. The
overlap error is at most $\delta_P+3\delta_Q+3\delta_R$, by bounding the change
of a minimum by the sum of the argument increases. This brackets the **dual
expression** to the interval in [the certificate](certificate.json). Its lower
endpoint gives no lower bound on attainable power.

## A sufficient randomized design

For each owner, generate Bernoulli indicators with conditional probabilities
$(1+X)/2$ and $(1+Y)/2$ using fresh independent randomization. Each endpoint's
sum $T$ has an unconditional Poisson-binomial law, since the owners are
independent. Its average success probability is $(1+\mu)/2$. The two sums
may be dependent. For each component reject if $T>k$, or with probability
$\gamma$ using a fresh random draw if $T=k$. Require both rejections.

Using $B_0\sim\mathrm{Binomial}(J,p_0)$, choose $k$ so
$\Pr(B_0>k)\le1/40\le\Pr(B_0\ge k)$. Use the exact fraction

$$
\gamma=\frac{1/40-\Pr(B_0>k)}{\Pr(B_0=k)}.
$$

The displayed decimals below are approximations. The verifier uses exact
binomial integer masses and rational arithmetic for these calculations.

| Endpoint | Null $p_0$ | Alternative $p_1$ | $k$ | $\gamma$ | Power at binomial $p_1$ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Preservation | .500 | .525 | 2164 | .993290289 | .900071856 |
| Repair | .475 | .500 | 2058 | .047854064 | .900110824 |

The CDF comparison follows from [Hoeffding, Theorem 4, equations (24) and (26), UNC report 128](https://repository.lib.ncsu.edu/bitstream/1840.4/2268/1/ISMS_1955_128.pdf).
For a sum of independent Bernoulli variables with mean $m$, its CDF at integer
$t$ is at least the CDF of $\mathrm{Binomial}(J,m/J)$ for $t\ge m$ and at
most that CDF for $t\le m-1$.

The component rejection probability is a convex combination of upper tails
above $k-1$ and $k$ with weights $\gamma$ and $1-\gamma$. Under a true null
$m\le Jp_0\le k-1$. Both tails are bounded above by their binomial values at
$m/J$, hence at $p_0$ by monotonicity. This gives size at most $1/40$, and a
joint rejection requires rejection of every true component. Under the planning
alternative or larger means, $k\le Jp_1-1\le m-1$. Both tails are bounded
below by their binomial values at $p_1$. Subtracting one from the sum of the two
component bounds gives the claimed joint lower bound by the union bound on
failures. No independence between endpoints is needed.

## Replay

Run from this directory with Python 3.11+ and the standard library. The script
reads no data, imports no project code and uses no simulation. JSON intervals
are rounded outward to 18 decimal places.

~~~sh
python3 -I -B -S verify.py | diff - certificate.json
~~~
