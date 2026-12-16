# The smallest hardest test at seven reads

[Export a test locally](../depth_lab/README.md) · [Earlier results and scope](../depth_sources/README.md)

A history is a ten-bit string with either four ones (low) or six ones (high). A rule may inspect up to seven positions on each history, choosing the next position from the answers so far. It knows the distribution. Its task is to predict the class. Other information stays fixed.

**The largest possible minimum error is $1/6$.** Here are the fewest distinct histories needed to attain it against adaptive rules. Balance means equal total probability for the two classes.

| Requirement | Arbitrary positive weights | Uniform on the support |
|---|---:|---:|
| None | 210 | 210 |
| Both values occur at every position | 308 | 420 |
| Balanced classes | 308 | 420 |
| Each position has probability $1/2$ of being one | 420 | 420 |

Every optimum below 308 histories is uniform on all 210 histories having one specified bit fixed to one specified value. The [five- and six-read analysis](../depth/README.md) discusses the related support bounds at smaller budgets. The [eight-read result](../identification/README.md) requires all 420 histories.

## The bound and a smallest example

Encode a low history by its four ones and a high history by its four zeros. Call this four-set $B$. Majority on seven positions misses exactly when the positions contain $B$. Choosing seven uniformly gives each history error probability $\binom{6}{3}/\binom{10}{7}=1/6$. Some fixed majority therefore does at least as well on any distribution.

Fix bit 0 to one and take all remaining histories equally often. There are 84 low and 126 high histories. The nine other bits have weight three or five. Skip the known bit and pad any tree to seven distinct queries among those nine. Each of the $\binom{7}{3}=35$ answer words with three ones admits one completion of each class, by filling the two unread positions with zeros or with ones. The answers determine the positions on that path, so both completions really reach the same leaf. This forces 35 errors out of 210.

## Why every optimum has an additive form

Let $L(B)$ and $H(B)$ denote the two masses of $B$, taking zero for missing histories. At the optimal error, **all** fixed majorities must have the same loss, since their average is $1/6$.

Take a six-read prefix with ones on a triple $T$ and zeros on a disjoint triple $F$. Choosing an unused position $x$ last and following majority costs exactly

$$
L(T\cup\{x\}) + H(F\cup\{x\})
$$

in unconditional error mass on this prefix. This sum cannot depend on $x$. Otherwise start with a fixed majority using the worse choice and change just that prefix. This gives an adaptive improvement. An unreachable prefix has all sums zero.

For distinct $x,y$, abbreviate $T\cup\{x\}$ by $Tx$. The equality says

$$
L(Tx)-L(Ty) = H(Fy)-H(Fx).
$$

Any two triples $T,T'$ differing by one exchange among the other eight positions admit a common disjoint $F$, since $T\cup T'$ has size four. The left side is therefore the same for all triples by successive exchanges. So is the right side. Consequently $L+H$ is constant on adjacent four-sets and hence everywhere. Scale this constant to one, giving total mass 210.

For a fixed reference position $o$, set $w_o=0$ and $w_x=L(Tx)-L(To)$ for any eligible triple. Taking a common triple outside $o,x,y$ shows that $L(Tx)-L(Ty)=w_x-w_y$. Thus $L(B)-w(B)$ is unchanged by an exchange, where $w(S)=\sum_{i\in S} w_i$. For some constant $a$,

$$
L(B)=a+w(B), \qquad H(B)=1-L(B).
$$

Every four-set is represented, proving the lower bound of 210. With uniform weights the common combined mass forces either one history per four-set or both histories per four-set.

## Which additive weights work?

In addition to $0\le L(B)\le1$, the exact condition is

$$
1 \le 4a+w(X)+2w(T) \le 3
\quad\text{for each triple }T,\qquad X=\{0,\ldots,9\}.
$$

Indeed, if seven reads show three ones on $T$ and four zeros on $F$, put $R=X\setminus(T\cup F)$. Majority is optimal in that cell precisely when $\sum_{r\in R} L(Tr)\ge H(F)$. Moving $L(F)$ to the left gives the lower inequality. Swapping the classes gives the upper one. A violation would improve a fixed majority by changing one prediction. All other answer weights besides three and four determine the class.

For sufficiency, remove repeated reads and pad a tree to seven distinct queries on every path, including unreachable paths. Follow majority at every leaf. The 35 words with four ones each contribute the constant $a$ to the error mass, and the 35 with four zeros each contribute $1-a$. At any node querying $i$ after $t$ ones and $f$ zeros, the coefficient of $w_i$ from this query is

$$
\binom{6-t-f}{3-t} - \binom{6-t-f}{3-f}=0.
$$

The first term counts completions after a one giving four ones in total. The second counts completions after a zero giving four zeros. Out-of-range coefficients are zero. The cancellation gives 35 errors in total mass 210, and the cell inequalities show that no leaf prediction can improve it. Fixing a random tape and averaging gives the same lower bound in expectation for randomized trees independent of the history.

### Balancing classes and positions

Center the weights so $w(X)=0$, adjusting $a$ to keep $L$ unchanged. Then $a$ is the low-class probability. Averaging the triple inequalities gives $1/4\le a\le3/4$, with every value attained by taking all $w_i=0$.

Requiring fair bits at **each position** is stronger than balancing the classes. Among blocks through $i$, summing $w(B)$ gives $84w_i+28\sum_{j\ne i}w_j=56w_i$. The probability of a one at $i$ is therefore $(84a+126(1-a)+112w_i)/210$. If every such probability is $1/2$, all $w_i$ agree and hence vanish. Then $a=1/2$, forcing the uniform distribution on all 420 histories.

### Five and seven can favor different distributions

With balanced classes, the [five-read condition](../depth_check/README.md) bounds the absolute sum on every **pair** by $1/2$. At seven the same bound applies to every **triple**. Even with valid four-set masses neither condition implies the other. In the table, each coefficient list has ten entries and $a=1/2$. Errors use integer mass units, with the optimal error for that budget in bold.

| Coefficients | Total mass | Five reads | Seven reads |
|---|---:|---:|---:|
| Three copies of $-7/36$, seven of $3/36$ | 3780 | **990** | 627 |
| Two copies of $2/7$, eight of $-1/14$ | 2940 | 765 | **490** |

The three negative entries in the first row violate the triple bound. The two positive entries in the second violate the pair bound. The fixed-bit and balanced minimum examples in this note attain both optima.

## Why the next support size is 308

A missing orientation requires $L(B)=0$ or $1$, hence an extreme sum among four-sets. If all $w_i$ coincide, the triple condition gives $1/4\le L(B)\le3/4$, so none are missing. Otherwise sort the ten coefficients in increasing order.

* If ranks four and seven differ in value, each extreme has at most $\binom{6}{3}=20$ realizations. For the minimum, only the choices tied with rank four can vary and that tie has at most six members. The maximum follows by reversal.
* If ranks four and seven coincide, every minimizing set includes all positions strictly below the common level and excludes all strictly above it. Maximizers do the reverse. Two exceptional positions on opposite sides allow at most $2\binom{8}{3}=112$ extreme sets. Two on the same side allow at most $\binom{8}{2}+\binom{8}{4}=98$.
* With just one exceptional position $i$, interchange $L,H$ if needed and write $L(B)=u+v\,\mathbf{1}_{i\in B}$ with $v>0$. The triple condition gives $4u+v\ge1$ and $4u+3v\le3$. If $u=0$ then $v=1$. If $u+v=1$ then $u=0$. Thus any missing orientation forces exactly the fixed-bit example or its complement.

Except for the fixed-bit case, at most 112 orientations can be missing, leaving at least $420-112=308$ histories. Mix the uniform tests fixing bit 0 to one and bit 1 to zero with equal probabilities. They share 112 histories, since there are $\binom{8}{3}+\binom{8}{5}$ ways to complete the two bits. Both component tests force error $1/6$, so their mixture does too. This mixture is balanced and all positions vary. The 210-history examples are unbalanced. The only remaining uniform possibility is the full 420, attained for instance by mixing the two settings of a single position.

Equality at 308 requires just two exceptional positions on opposite sides of the common level. A third would exclude some of the 112 candidate extreme sets. Shift the common coefficient to zero. The minimum and maximum must both be attained at 0 and 1, so the two exceptional coefficients must be $-a$ and $1-a$. This is precisely a mixture of the two opposite fixed-bit tests on different positions. Class balance makes their mixing probabilities equal.

## Where fixed and adaptive rules differ

A fixed rule must choose all seven positions before seeing the answers. Two examples show why checking every such projection does not certify an adaptive lower bound.

* **Parity on five bits.** Keep all histories with odd parity on positions 0 through 4. Each four-set has one orientation, since complementation reverses parity on an odd number of positions. For any fixed seven, an erroneous majority has three unread bits all equal. Two of these positions are either both inside the parity set or both outside it. Flipping those two preserves parity and gives a history of the other class with the same seven answers. Each ambiguous cell has only one possible history on the minority side, so majority is optimal. All fixed choices cost 35 errors out of 210. An adaptive rule needs only 15.
* **Both orientations of 150 blocks.** Remove both orientations of the [60-block uniform design](../related_update/five.md) from the full 420. Each triple occurs in five retained blocks. Each omitted triple misses exactly $150-3\cdot60+3\cdot20-5=25$ retained blocks by inclusion and exclusion. Thus majority costs 50 errors out of 300. In an ambiguous cell the triple on the minority side of the observed bits has three possible extensions on the unread positions, and at most two are deleted. This supplies at least one correct majority history to match each error. The optimal adaptive loss drops to 16.

For **uniform tests** against fixed rules, the second example is [smallest possible when every history is paired with its complement](paired.md). Without pairing the first example is smallest. The lower bound combines a [local counting argument for sizes below 180](uniform.md) with a [finite exclusion of 180](../fixed_180/README.md). Both the parity example and the test fixing one bit attain 210. Only the latter also forces the same error against adaptive policies.

## Reproduce the finite checks

Run from the repository root with Python 3.11 and the standard library.

~~~sh
python3.11 -B -S paper/astra_next/seven/verify.py
python3.11 -B -S paper/astra_next/seven/uniform.py
python3.11 -B -S paper/astra_next/seven/paired.py
~~~

[The main checker](verify.py) constructs only synthetic histories. It compares every fixed majority with the best prediction in each cell, checks the additive criterion and computes the exact adaptive optimum by minimizing over every next split and the option to stop. Integer masses count repeated copies in the mixture. The other two checks reproduce the fixed-read exclusions.
