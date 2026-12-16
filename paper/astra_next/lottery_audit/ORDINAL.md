# Exact joint probabilities for a fixed number of S positions

Each of 40 independent blocks uniformly permutes 18 distinct messages.
Exactly $k$ positions in each block deliver S. The positions are fixed before
the permutation, and the same $k$ is used throughout. The other positions
deliver D. This calculation concerns that fixed-$k$ model only.

| Event summed over 40 blocks | Unique maximizing $k$ | Probability rounded to 15 decimal places |
| --- | ---: | ---: |
| $x\ge 50,\ y>-50$ | 7 | 0.058157754631936 |
| $x\ge 50,\ y>-25$ | 8 | 0.023512119674457 |

[The full table](ordinal_counts.tsv) gives both exact numerators and their
common denominator for each $k$ from 0 through 18. The two decimal columns
use 30 significant digits. The verifier compares fractions exactly.

## Reproduce offline

Run this command from the repository root with Python 3.9 or newer and a C99
compiler available as `cc` or through the `CC` environment variable.

```sh
python3 paper/astra_next/lottery_audit/ordinal_verify.py --check
```

The command compiles [the filter](ordinal_filter.c) in a temporary directory,
recomputes all entries, and checks the saved table byte for byte. Omit
`--check` to print the table. On an arm64 Mac with Python 3.14.7 and Apple
Clang 16 the single-threaded check took about three seconds, including
compilation. The [driver](ordinal_verify.py) uses only standard libraries.

## Counting argument

Every set of $k$ messages delivered S has exactly $k!(18-k)!$ permutations.
The denominator is therefore $\binom{18}{k}^{40}$. When all messages receive
D the Raw weights on D sum to 25 and cancel the Masked contribution. Switching
a Raw message of weight $w$ to S changes the score by $(w,w-10)$. Switching
the Masked message changes it by $(-25,25)$. The remaining 12 messages do
not change the score. For $W=\{1,4,5,6,9\}$ the single-block count polynomial is

$$
F_k(u,v)=[z^k]\,(1+z)^{12}(1+z u^{-25}v^{25})
\prod_{w\in W}(1+z u^w v^{w-10}).
$$

By independence, the coefficient of $u^xv^y$ in $F_k^{40}$ counts the
desired assignments at $(x,y)$. The filter evaluates $F_k$ at pairs of
roots of unity and raises each evaluation directly to the 40th power.

### Why 401 frequencies on each axis suffice

For one block, $(x+y)/2$ is the sum of a subset of $-4,-1,0,1,4$. Also
$(x-y)/10$ is the number of Raw S messages minus five times the Masked S
indicator. Both are integers in $[-5,5]$. The corresponding totals are
therefore in $[-200,200]$. If two admissible score pairs agree modulo 401,
both of those integers agree modulo 401 because 2 and 10 are invertible.
Two integers in this interval can only agree modulo 401 if they are equal.
Thus no two distinct admissible score pairs collide.

Let $B$ equal 50 or 25 and write $d=(x-y)/10$. Under $x\ge50,\ y>-B$ the
lower bound on $x+y$ is automatic. The upper bound $x+y\le400$ and both
event conditions give precisely the following ranges for the indicator,
allowing points whose coefficients may be zero.

$$
-30\le d\le \left\lfloor(199+B)/5\right\rfloor,\qquad
\max(50,10d-B+1)\le x\le 200+5d,\qquad y=x-10d.
$$

In particular, the $+1$ excludes equality at the second cutoff. Call this
set $E_B$. Its points satisfy the integer bounds used above.

### Exact arithmetic

For each prime $p\equiv 1\pmod{401}$ the driver constructs a root $\omega$
of order $N=401$ modulo $p$. Summing a power of $\omega$ over all $N$
frequencies gives zero unless its exponent is divisible by $N$, in which
case the sum is $N$. Applying this identity twice gives the numerator modulo
$p$ as

$$
N^{-2}\sum_{a,b=0}^{N-1}
F_k(\omega^a,\omega^b)^{40}
\sum_{(x,y)\in E_B}\omega^{-ax-by}.
$$

The implementation uses $h=a+b\bmod N$ and evaluates the inner sum by
prefix sums of $\omega^{-hx}$ multiplied by $\omega^{10bd}$. All primes
are below 400,000,000. Even the largest sum before reduction fits in 64
unsigned bits because $80(400000000)^2<2^{64}$.

The product of 22 distinct primes has 629 bits, exceeding the largest
possible count $\binom{18}{9}^{40}$, which has 623 bits. The Chinese
remainder theorem thus determines each numerator uniquely. A further
prime checks all reconstructed counts. Separately, the driver enumerates
all ordered triples of scored-message subsets for three blocks, weighting
each by its choices of unscored S messages. It computes the D score directly
from the messages assigned D and checks both events for all 19 values of
$k$ against the three-block filter.
