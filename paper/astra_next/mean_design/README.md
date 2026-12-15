# Which histories make four mean reads hardest?

**All 420 histories are necessary, with equal probability.** The largest possible error is $143/695$. Under a [hard cap of four reads](../identification/README.md), just 60 histories suffice to attain the largest error of $1/3$.

The designer chooses a distribution on ten-bit words of weight four (low) or six (high). A reader knows the distribution, can inspect individual bits adaptively and must predict the class. It may draw a tree at random independently of the word. The budget $t$ bounds the mean number of reads over **both** the word and the reader's coins. All other information is fixed. A hardest distribution maximizes the minimum error at that budget.

The support result holds throughout $1<t<55/7$. Between consecutive vertices in this range the uniform distribution is uniquely hardest. At the four interior vertices, the two classes can carry slightly different total probabilities.

## The uniform bound

Here are the [lottery frontier](../stopping/tables.md) and simple policies attaining its vertices. Scan in any fixed order. Stop when either bit has appeared five times, or when the larger and smaller counts reach a listed pair. Predict high for a majority of ones and low otherwise. The totals $R,E$ sum reads and mistakes over the 420 words. The price $c$ is in units of a **classification error** per read.

| Additional stopping pairs | $R$ | $E$ | Price tying the next row |
|---|---:|---:|---:|
| (0,0) | 0 | 210 | 1/10 |
| (1,0) | 420 | 168 | 9/139 |
| (2,0) or (4,1) | 2088 | 60 | 10/177 |
| (3,0) or (4,1) | 2796 | 20 | 5/116 |
| (4,0) or (4,1) | 3028 | 10 | 1/24 |
| (4,0) | 3220 | 2 | 1/40 |
| None | 3300 | 0 | End |

For a prefix with $a$ ones and $b$ zeros, the numbers of low and high completions are $L=\binom{10-a-b}{4-a}$ and $H=\binom{10-a-b}{6-a}$. All unread positions are equivalent under uniform sampling. The minimum remaining total of errors plus priced reads satisfies

$$
D(a,b)=\min\{L,H,\ c(L+H)+D(a+1,b)+D(a,b+1)\}.
$$

Use zero once either count reaches five. At each listed price, $D(0,0)=E+cR$ for both adjacent rows. These lower bounds and mixtures of consecutive policies give the full frontier. For example, $139E+9R\ge27132$. Choosing the 2088-read policy with probability $105/139$ and the one-read policy otherwise gives $R/420=4$ and $E/420=143/695$.

Randomly permuting the coordinates and independently complementing all bits with probability $1/2$ makes any input uniform. Reverse the prediction when complementing. Thus the reader can attain the uniform cost and error under **any** distribution. The question is when it can improve.

## Saving a read forces equal weights within a class

Fix $1<t<55/7$. Start with the randomized order and complement above, mixing adjacent policies to use mean $t$. With positive probability the selected policy has $R\ge2088$. Every such policy reaches the prefix **1010101** when given those answers. From there it continues to certainty.

On the three remaining positions, the possible completions are

| Class | Completions |
|---|---|
| Low | 000 |
| High | 011, 101, 110 |

Reading a one settles the class. After a zero the policy reads one more bit. Thus the low word always costs two more reads, and exactly one high word does. **The reader can choose which high word pays the extra read** by querying its zero position first.

If any two high masses differ, some order with positive probability charges the extra read to a heavier word. Change that order only at this prefix to charge a lighter one. This reduces expected reads strictly and changes no predictions. Since the frontier error is positive, spending the slack by mixing in a little perfect classification strictly improves it. This contradicts hardness.

The seven positions can be any four prescribed ones and three prescribed zeros, ordered alternately. Any two high words differing by a single exchange share five ones and three zeros. Fix four of those common ones and all three common zeros to put both words in the same comparison. Exchanges connect all six-sets, so all high masses agree, including any zeros. Complementation gives the same conclusion for low words. Both classes must occur because otherwise a constant prediction is perfect. This proves the support lower bound.

## When the two class masses must agree

Take $t$ strictly between neighboring mean costs in the range from one read to $55/7$. Write $e,r$ for expected error and reads under the proposed hardest distribution. At the price $c$ joining the vertices, both endpoint policies attain the same value of $e+cr$ under this distribution. Indeed each policy has identical conditional rates on the two uniform classes by complement symmetry. A policy with smaller $e+cr$ would improve the error at $t$ by mixing with the endpoint on the opposite side of $t$.

For each adjacent pair starting with the one-read policy, choose a prefix where the shorter policy predicts high and the longer one continues. In order down the table these can be **1**, **11**, **111**, **11101** and **1111**. Replace just that branch of the shorter policy by the longer continuation. Under uniform weights this leaves $e+cr$ unchanged. Both policies minimize the same objective, and the branch can be substituted in either direction.

The change in $e+cr$ on high words is strictly positive because stopping there already predicts high correctly and continuation costs a read. The change on low words is therefore equally negative. If low has more mass, the substitution gives a strict improvement. If high has more mass, use the complemented prefix. This proves uniqueness, in particular at four mean reads.

At $t=R/420$ for $R$ in $\{2088,2796,3028,3220\}$, class balance can vary. For example, give each low word weight 99 and each high word weight 101. At the midpoint of the neighboring prices, the recurrence with $L,H$ replaced by $99L,101H$ yields $D(0,0)=100(E+cR)$. The vertex policy attains this bound. Swapping the weights works by symmetry. Every tree's priced cost is linear in the weights, so the same lower bound holds throughout the intervening high-class probability interval $[99/200,101/200]$. This is a sufficient interval.

## Reproduction

Run from the repository root with Python 3.11 and the standard library.

~~~sh
python3.11 -I -B -S paper/astra_next/mean_design/verify.py
~~~

[The checker](verify.py) enumerates the words, executes the stopping rules, verifies the supporting prices and biased examples, and checks the branch comparisons and exchange connectivity.
