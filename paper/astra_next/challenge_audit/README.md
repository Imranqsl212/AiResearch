# Minimum horizons for a binary decision

Write a success as 1. After every reachable score history the null requires conditional success probability at most $p$, and the alternative requires at least $q=19/20$. Size must be at most $\alpha=1/40$ and minimum power at least $4/5$. Each row is a separate test. Fix the maximum number of trials before sampling. A stop determined by a score prefix extends to the same decision on every completion. No covariates, timing information or ancillary randomness enter a deterministic decision.

| $p$ | Randomized minimum | Deterministic minimum $(n,k,s)$ | Size | Power | Count threshold minimum $(n,k)$ |
|---|---:|---:|---:|---:|---:|
| $3/5$ | 11 | (11,1,3) | 0.022977147 | 0.808294868 | (12,1) |
| $2/3$ | 14 | (15,1,0) | 0.019411095 | 0.829047464 | (15,1) |
| $31/42$ | 23 | (24,2,3) | 0.024574528 | 0.830672377 | (25,2) |
| $5/6$ | 57 | (57,4,4) | 0.023884559 | 0.802453142 | (59,4) |

The displayed risks are for the deterministic witnesses. Reject with fewer than $k$ errors. At exactly $k$, reject only if all first $s$ trials succeeded. With more errors, retain the null. The number of admitted boundary strings is $\binom{n-s}{k}$. A count threshold uses $s=0$. The unrestricted deterministic lower bound covers every mapping from binary strings to decisions.

## Why the conditional bounds suffice

Use fresh independent uniforms to generate scores sequentially, marking success when a uniform is below the current conditional probability. Using those same uniforms with fixed probability $p$ gives coordinatewise larger or equal scores under the null. Fixed $q$ gives smaller or equal scores under the alternative. For increasing rejection probabilities the worst cases are thus the independent endpoints, which themselves satisfy the constraints. Any boundary selection is increasing if all strings with fewer errors reject and all with more errors do not. Randomization uses independent coins after observing scores. For arbitrary tests the independent endpoints still give necessary constraints.

For deterministic decisions depending only on the error count, let $k$ be the largest count causing rejection. Under a valid null, draw independent scores with probability $p$ until $n-k$ successes, then force failures. Exactly $k$ errors occur whenever the underlying independent sequence would reach that target. Thus the full threshold through $k$ has size at most the original test's size and dominates its power pointwise. Checking every shorter horizon handles even nonmonotone count decisions.

## Exact bounds for ordered strings

At $j$ errors there are $M_j=\binom nj$ strings with individual null cost $c_j=p^{n-j}(1-p)^j$ and alternative value $v_j=19^{n-j}/20^n$. The value per cost decreases by factor $\rho=p/[19(1-p)]<1$ per added error. Fill whole layers in order until layer $h$ would exceed size. Let $B$ denote the value already filled and $T$ the remaining budget divided by $c_h$. The best threshold power is $B$. The randomized optimum is $B+Tv_h$, attained by a boundary coin with probability $T/M_h$. To prove the upper bound write $x_j$ for the sum of rejection probabilities in layer $j$ and $\lambda=v_h/c_h$. Every feasible value obeys

$$
\sum_j v_jx_j \le \lambda\alpha+\sum_j(v_j-\lambda c_j)x_j
\le \lambda\alpha+\sum_{j<h}(v_j-\lambda c_j)M_j=B+Tv_h.
$$

With at most $b$ independent fair bits, layer $j$ admits multiples of $d_j=2^{-b}$ equivalent strings. For decisions whose rejection probability depends only on count, use $d_j=M_j2^{-b}$. Deterministic decisions have $b=0$. Put $L=d_h\lfloor T/d_h\rfloor$.

1. If every earlier layer is full, at most $L$ boundary strings fit. Later layers have at most $\rho$ times the boundary value per cost. Hence power is at most $B+v_h[L+\rho(T-L)]$.
2. Omitting any earlier decision block in layer $j<h$ loses at least $d_j(v_j-c_jv_h/c_h)$ from the randomized optimum. This is the missing positive term in the second inequality. Take the smallest such loss across earlier layers.

Use the larger of the two upper bounds, omitting case 2 if $h=0$. For $p=2/3$ at 14 trials and $p=31/42$ at 23, deterministic power is bounded above by 0.797292 and 0.799554 respectively. The corresponding randomized optima exceed 0.810989 and 0.800041. All decisions in the audit use exact fractions.

## Fair bits at the randomized minimum

| $p$ | $h$ | Minimum bits with order | Equivalent boundary strings | Minimum bits by count | Boundary probability by count |
|---|---:|---:|---:|---:|---:|
| $3/5$ | 1 | 0 | 8 | 2 | $3/4$ |
| $2/3$ | 1 | 1 | $12+1/2$ | 3 | $7/8$ |
| $31/42$ | 2 | 3 | $141+5/8$ | 12 | $2293/4096$ |
| $5/6$ | 4 | 0 | 315558 | 2 | $3/4$ |

With order available, admit the indicated whole strings in a predetermined lexicographic order and toss for the next string using the fractional part. These bit budgets suffice for the target power. They need not attain the full randomized optimum.

## Replay

Run from the repository root with Python 3.11 or newer. Add `--exact` to the first command for the rational certificates.

```sh
python3 -I -B -S paper/astra_next/challenge_audit/audit.py
python3 -I -B -S paper/astra_next/challenge_audit/test_audit.py -q
```

The audit also computes conditional extrema by backward recursion. The tests independently search integer layer counts, then exhaust small decision spaces. The result concerns maximum trial count under the stated conditional assumptions. Marginal bounds alone fail. If every score copies one Bernoulli draw of mean $p$, each null marginal is correct but each displayed deterministic rule rejects with probability $p$.
