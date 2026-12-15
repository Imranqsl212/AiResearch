# Independent withholding check

The first two sections of the [retention protocol](../retention/PROTOCOL.md) hold under the sampling assumptions below. This check uses synthetic inventories only.

Run `python3 -I -B -S paper/astra_next/retention_audit/verify.py` from the repository root with Python 3.11 or later. The [module](verify.py) takes integers or `fractions.Fraction` values. The self-test checks 501 acceptance levels, every 40-context inventory split and direct enumeration of the 64 veto patterns on six-context panels.

## Common policies at fixed preservation

`bounds(s, r, P)` returns maximum **absolute expected repair** under `blind`, `one_card` and `full_b`. Subtract the relevant entry from observed repair to obtain signed excess. For a five-point gain use $P=s+1/20$. A target outside $[s,1]$ returns `None`. At $P=s$ every bound is $r$. At $P=1$ every bound is zero, including the only feasible case when $s=1$.

For each history with $b=k/10$, cross ten equally likely truth tickets with ten equally likely card draws. Exactly $k$ tickets are faulty and $k$ draws give a positive signal. The five histories have equal weight. Counting separately over 250 working and 250 faulty cases gives these numerators.

| Information | Signal order | Working | Faulty |
|---|---|---|---|
| Blind | Single bin | 250 | 250 |
| One card | Negative, positive | 159, 91 | 91, 159 |
| Exact $b$ | .1, .4, .5, .6, .9 | 90, 60, 50, 40, 10 | 10, 40, 50, 60, 90 |

Equivalently $E[b]=1/2$ and $E[b^2]=159/500$. The positive-card probabilities are $2E[b(1-b)]=91/250$ on working starts and $2E[b^2]=159/250$ on faulty starts.

Let $u,v$ be the corresponding working and faulty probability vectors, and $a$ the probabilities of admitting the old delivery. Holding back preserves working starts and repairs no faulty ones. Thus preservation is $1-(1-s)u\cdot a$ and repair is $r\,v\cdot a$. Set $q=(1-P)/(1-s)$ when $s<1$.

The verifier intersects every edge of the acceptance cube with $u\cdot a=q$. At a vertex at most one component can be fractional, since otherwise a small offset between two fractional components preserves the constraint in both directions. A linear objective reaches its maximum at a vertex. This enumeration checks 1, 4 and 80 edges respectively without assuming an optimal signal order.

As a second check, any slope $t$ gives $v\cdot a\le tq+\sum_i\max(0,v_i-tu_i)$. Taking the least bound at the ratios $v_i/u_i$ reproduces the vertices' envelope. The blind repair is $rq$. One-card repair is

$$r\min\left(\frac{159q}{91},\frac{68+91q}{159}\right).$$

## Strict margins

`expected_change(s, r, lam)` returns $(\lambda(1-s),-\lambda r)$. For gain $g>0$ and margin $m>0$, `window(s, r, g, m)` gives the closed lower endpoint, upper endpoint and whether the upper endpoint is included. It returns `None` for an empty interval. A window exists exactly when $1-s\ge g$ and $gr<m(1-s)$. Start at $g/(1-s)$ and stop at $m/r$ exclusively if $r\ge m$. Otherwise include 1.

`draw_probability(installed, alternative, neither, lam, g, m)` propagates integer mass over gains and repairs lost, one independent veto per context reused across its five histories. For $N$ equally weighted contexts it counts gains at least $Ng$ and losses strictly below $Nm$. Installed deliveries have no effect. Both functions with thresholds default to $g=m=1/20$.

| Synthetic counts in argument order | Margin at $g=1/20$ | Passing in expectation | Probability of passing in one draw |
|---|---|---|---|
| 0, 39, 1 | $1/20$ | $[1/20,2/39)$ | $39\lambda^2(1-\lambda)^{38}$ |
| 38, 1, 1 | $1/20$ | $\{1\}$ | $\lambda^2$ |
| 36, 2, 2 | $1/40$ | Empty | $\lambda^2(1-\lambda)^2$ |
| 40, 0, 0 | $1/20$ | Empty | 0 |

The second row passes in expectation only when no repairs survive. The third can pass in a draw despite having no feasible expected point.

## Scope

The bounds need the same conditional signal law for every fixed proposal. The card must be drawn independently of the latent start given the history. The marginal chance $b$ alone would also permit a signal equal to the hidden truth. Unequal context weights are compatible with the expectation formulas if $s,r$ use those weights, but the draw calculation then needs the individual weights.

A positive excess rules out a common acceptance policy in expectation under these restrictions. For example, take one alternative and one failed file. At preservation $1/2$ even the exact-$b$ bound is $13/30$. A rule able to identify the failed file could withhold just that file and reach repair $1/2$ without reading history.
