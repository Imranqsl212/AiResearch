# Short tests for five, six and seven fixed positions

The fewest distinct ten-bit histories that force at least one error are **9, 12 and 16** at the three budgets. Requiring equal label counts changes only the first minimum, to **10**. The table lists every possible split at the unrestricted minimum, up to exchanging the labels.

| Positions read | Minimum rows | Class sizes at that minimum | Minimum with equal counts |
|---:|---:|---|---:|
| 5 | 9 | 3 + 6 | 10 |
| 6 | 12 | 5 + 7 or 6 + 6 | 12 |
| 7 | 16 | 8 + 8 | 16 |

Low histories have weight four and high histories have weight six. The rule chooses one common set of at most $d$ positions before seeing any values, then uses any deterministic function of the bits there. Everything else available to the rule stays constant. The result concerns perfect classification on the given rows. It gives no lower bound for adaptive reads. The [eight-position result](../eight_min/README.md) uses the same objective. No model outputs or datasets enter either calculation here.

## Witnesses

In the table a low block lists the positions of its four ones. A high block lists the positions of its four zeros. Positions run from 0 to 9. For example, the high block `0678` means ones at positions 1, 2, 3, 4, 5 and 9.

| Reads | Low blocks | High blocks | Groups of positions |
|---:|---|---|---|
| 5 | `0123 0145 2345` | `0678 1678 0169 0179 0189 6789` | `019 23 45 678` |
| 5 | `0123 0124 0125 0345 2345` | `1678 0169 0179 0189 6789` | `09 12 345 678` |
| 6 | `0123 0145 2345 0246 1357` | `0246 1789 3789 5789 0689 2689 4689` | `0246 1357 89` |
| 6 | `0123 0124 0125 0345 1345 2345` | `0678 1678 0169 0179 0189 6789` | `0129 345 678` |
| 7 | `0123 0124 0125 0345 1345 2345 0136 0347` | `4578 2678 1269 5679 4689 2589 1789 6789` | `01269 34578` |

Each line partitions the ten positions into $9-d$ groups. Every pair of positions in the same group occurs as the **entire difference** of some low and high history. For example, in the last line low `0123` and high `4578` differ exactly at 6 and 9. There are $10-d$ omitted positions, so two lie in one group. Their histories agree on every observed position and require different answers. The same argument works with fewer reads.

For a direct check, group the rows by their observed bits and sum the smaller label count in each group. This is the minimum possible number of mistakes for that projection, attained by choosing a majority label separately in each group. In particular, the absence of any opposite-label collision lets a rule classify every row correctly. The five lines respectively have 198, 144, 136, 161 and 102 projections with exactly one mistake at their stated budget. Every other projection at that budget forces more.

## Excluding smaller tests

Complementing every bit interchanges the two labels and preserves all projection collisions. Write $a$ for the smaller class size, take it to be low, and write $b$ for the larger. Both must be positive. Adding distinct rows preserves the existence of a collision on every projection. Consequently an exclusion at $(a,b)$ rules out any smaller or equal size in each class.

The finite calculation excludes all the following pairs.

| Reads | Excluded $(a,b)$ |
|---:|---|
| 5 | (1,8), (2,7), (4,5) |
| 6 | (1,11), (2,10), (3,9), (4,8), (5,6) |
| 7 | (1,15), (2,14), (3,13), (4,12), (5,11), (6,10), (7,9) |

For instance, a five-read witness of size 8 with a 3 + 5 split could be enlarged to 4 + 5, which is excluded. The same table rules out all unlisted splits at the unrestricted minima. For five reads equal counts also require even size. These deductions are checked in [run.py](run.py).

### Enumerating the low family

[bound.cc](bound.cc) generates low families of sizes 1 through 7. The following two reductions retain at least one representative of every family under permutations of the ten coordinates.

1. In a family $A$ give each block $u$ the score $s_A(u)=\sum_{v\in A,\ v\ne u}8^{|u\cap v|}$. Append a block only when it attains the minimum score in the enlarged family, allowing all ties. The score is invariant under permutations of positions. Every nonempty family has a minimum-score block that can be deleted, so induction on size gives an admissible order.
2. Among adjacent columns identical on the rows so far, put the new ones before the new zeros. Each run of identical columns can be permuted freely while fixing the earlier rows. In the program bit $i$ of `same` records equality of columns $i$ and $i+1$. A new row keeps an equality precisely when the corresponding new bits agree.

Through size five, the default run also skips duplicate families. For each possible order of the $a$ rows, sort the ten resulting $a$-bit columns and concatenate them, then take the least value over all orders. The encoding uses at most 50 bits. Equal keys witness an actual row and column permutation between the two families. A retained representative can undergo every extension up to coordinate relabeling by the preceding argument. The plain run omits this cache.

### Checking how many families the enumeration represents

Both runs check the weighted family total at every size $a$ against $\binom{210}{a}$. At size seven this is 3,230,129,794,320 families with the coordinates labeled and the rows unordered.

For a fixed ordered list of rows, the number of distinct column arrangements is $P=10!/\prod_i r_i!$, where $r_i$ are the lengths of the runs of identical columns. Equal columns remain consecutive because each new row splits each run into ones followed by zeros. Assign the list weight $P$ divided by the product of the numbers of tied minimum-score rows at each deletion. For a given labeled family, choosing uniformly from the tied rows at each deletion defines a probability distribution over all admissible row orders. Their probabilities sum to one.

When the cache keeps just one representative, start its weight at $P/q$ instead, where $q$ is the number of row orders attaining the least key. Every attainable key has the same number of orders, since a fixed row permutation maps all orders for one key bijectively to the orders for another. Thus each unordered labeled family appears $q$ times among the $P$ arrangements. For subsequent uncached extensions, retain $q$ as the initial divisor and multiply by the new tie counts. Every arrangement of a parent admits the same number of extensions of a given type, equal to the ratio of the child and parent values of $P$. The check uses exact integer arithmetic with a common denominator.

### Searching for the high family

Let $F$ be the ten positions, $L$ a low block and $H$ a high block. The set of differing positions of those two histories is

$$D(L,H)=F\mathbin{\triangle} L\mathbin{\triangle} H.$$

A projection omitting $T$ cannot separate those rows exactly when $D(L,H)\subseteq T$. For a fixed low family and every candidate high block $H$, form a mask of all $(10-d)$-sets $T$ satisfying that relation for some low block. This uses **all** possible differences, including those of size four at five and six reads. The target is to cover every omission by at most $b$ of the 210 high masks. Checking exactly $d$ reads suffices since a perfect rule with fewer reads could ignore additional positions.

At a search node, start with the uncovered omissions. Pick one with the fewest candidate masks and remove from the working pool every omission that shares any mask with it. Repeat on the pool. The selected omissions require distinct masks, so more selections than the remaining budget exclude that node. An omission with no candidate also excludes it. Otherwise branch on every mask containing the first selected omission, remove its coverage from the original uncovered set and decrement the budget. This explores every possible cover, since one of those masks must be used. No selected mask can recur once all its omissions have been removed.

## Reproduce

From the repository root use Python 3.11 or newer and a C++17 compiler supporting the GCC or Clang bit operations and unsigned 128-bit integers. The witness check needs only Python. The full runs compile in a temporary directory and perform a single-threaded search.

~~~sh
python3 -I -B -S paper/astra_next/fixed_short/run.py --witness-only
python3 -I -B -S paper/astra_next/fixed_short/run.py
python3 -I -B -S paper/astra_next/fixed_short/run.py --plain
~~~

Each full run first verifies that the cover search accepts the low family of each displayed witness within the stated high budget. Then it executes all 15 exclusions. The family counts below include repeated representatives whenever the generation rules allow them.

| Low size | Default families | Plain families |
|---:|---:|---:|
| 1 | 1 | 1 |
| 2 | 4 | 4 |
| 3 | 23 | 31 |
| 4 | 210 | 510 |
| 5 | 2,861 | 13,093 |
| 6 | 80,034 | 394,674 |
| 7 | 2,471,946 | 12,096,279 |

Both modes use the same generation rules and cover recursion. Their agreement checks the additional cache reduction. The direct projection check of the witnesses is separate from the exclusion algorithm.

## Check the independent enumeration

The [second verifier](../fixed_short_audit/README.md) enumerates low families up to all coordinate permutations. It checks those counts with Burnside's lemma, uses different branching and recomputes all completions for the positive families. For seven reads there are just two shortest designs up to permutation and global bit complementation. Both have the same error distribution in all 120 projections.

The [saved certificate](certificate.json) binds both native sources and the [full orbit output](orbits.txt). Standard replay verifies the positive example in each of 537 families, recounts projections and checks the coverage of the exclusion tables. Use the full search command to regenerate and compare every native output. Classification from the saved examples needs Python only.

~~~sh
python3 -I -B -S paper/astra_next/fixed_short/certificate.py
python3 -I -B -S paper/astra_next/fixed_short/certificate.py --exhaustive
python3 -I -B -S paper/astra_next/fixed_short_audit/classify.py < paper/astra_next/fixed_short/orbits.txt
~~~

For the cross-budget comparison and a working example see [seven fixed positions versus four adaptive reads](../depth_lab/fixed.md).
