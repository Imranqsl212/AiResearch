# Independent check of the shortest fixed-position tests

[verify.c](verify.c) searches from scratch without input files, existing witnesses or model outputs. It confirms the [fixed-position result](../fixed_short/README.md) and counts the low families that can occur at the minimum. Up to permuting positions and complementing all bits, there are **30, 453 and 2** minimum tests at five, six and seven reads respectively.

| Reads | Minimum total | Splits at that total, up to exchange | Balanced minimum |
|---:|---:|---|---:|
| 5 | 9 | 3 + 6 | 10 |
| 6 | 12 | 5 + 7 or 6 + 6 | 12 |
| 7 | 16 | 8 + 8 | 16 |

Each history is a distinct ten-bit word. Its label is its weight, four or six. A deterministic rule reads the same positions on every history. For a fixed projection, perfect prediction is possible exactly when no low and high words have identical projected bits. In that case a lookup table suffices. Testing every projection of exactly $d$ positions also handles fewer reads, since an extra position can be ignored.

## Reproduce

Use Clang or GCC with C11 from the repository root. The optional classification uses Python 3.11 or newer with the standard library. Each step runs on one thread.

~~~sh
work=$(mktemp -d)
cc -std=c11 -O3 paper/astra_next/fixed_short_audit/verify.c -o "$work/verify"
"$work/verify"
"$work/verify" --all > "$work/full.txt"
tail -n 10 "$work/full.txt"
python3 -I -B -S paper/astra_next/fixed_short_audit/classify.py < "$work/full.txt"
~~~

The first run proves all minima and splits. It stops each balanced search after finding one witness and marks partial counts with an asterisk. The full run additionally counts all extendible low families and prints one completion of each. The Python step uses those 537 examples to classify whole tests. Both verifier modes print histories as decimal integers, using their actual ten bits for both labels. For example, 15 has ones at positions 0 through 3, and 63 has ones at positions 0 through 5. The verifier rechecks each successful construction by comparing the actual projected rows.

## What the counts mean

An orbit is a family up to permutation of the ten positions. A low family is extendible for a given split if some family of high words within that budget forces an error on every projection. These counts distinguish low families only. A low family is counted once even if many high families work.

| Low size $a$ | All low orbits | Extendible at 5 reads | At 6 reads | At 7 reads |
|---:|---:|---:|---:|---:|
| 1 | 1 | 0 | 0 | 0 |
| 2 | 4 | 0 | 0 | 0 |
| 3 | 23 | 3 | 0 | 0 |
| 4 | 210 | 0 | 0 | 0 |
| 5 | 2,861 | 471 | 3 | 0 |
| 6 | 53,953 | — | 56 | 0 |
| 7 | 1,168,056 | — | — | 0 |
| 8 | 25,727,859 | — | — | 4 |

Let $M$ denote the proposed minimum total for a read budget. Complementing every bit exchanges the classes and preserves all collisions. We may therefore take the smaller class to be low. For each $2a \le M$, the verifier tries all low orbits with high budget $b=M-a$. In the five-read column it also tries the first balanced size above nine, namely $a=b=5$.

If a smaller counterexample existed, its low size would satisfy $2a<M$ and it would use at most $b-1$ high words. Failure at budget $b$ already excludes this. For every successful low family with $a<b$, the verifier separately checks failure at $b-1$. Thus a single balanced witness suffices in the shorter run. Even size is necessary for balance.

## Enumerating low families

Order each family by increasing integer value and retain the lexicographically least tuple over coordinate permutations. Every prefix of a least tuple must itself be least. Otherwise the improving permutation extends to the whole tuple, and sorting the result can only reduce it further. This permits extending only accepted prefixes.

The canonical test compares the candidate against all choices of row order. It keeps an ordered partition of the input positions, initially a single cell. The cells record identical columns on the already matched rows, from most to least significant in the output. Within a cell any bijection to its output positions is possible. To minimize the next word, put all its zeros in the more significant places of each cell and all its ones in the less significant places. Split each cell accordingly.

For each remaining row, a smaller next word disproves minimality. A larger one cannot improve the tuple. Every equality recurses on the refined cells, as all assignments matching this prefix are still available inside those cells. The generator also applies the same test to a new word with the preceding rows kept in their current order. Exactly one sorted tuple survives per orbit.

### Independent orbit totals

Burnside's lemma checks the enumeration. For each of the 42 cycle types of permutations of ten positions, take one representative and compute its induced cycles on the 210 weight-four words. An invariant family must be a union of induced cycles. If their lengths are $\ell_i$, the number of invariant families of size $a$ is

$$[z^a]\prod_i(1+z^{\ell_i}).$$

A type with $m_j$ coordinate cycles of length $j$ has $10!/\prod_j(j^{m_j}m_j!)$ permutations. Averaging over these types with those multiplicities gives the orbit count for comparison with the generator. The shorter run checks sizes through seven. The full run also checks size eight.

## Choosing high words by narrowing sets of possibilities

For low family $A$ and observed positions $P$, form

$$C_P=\{h\mid |h|=6,\ h|_P=x|_P\text{ for some }x\in A\}.$$

This uses direct comparisons of projected bits. We need a set of at most $b$ high words meeting every $C_P$.

The search maintains pairwise disjoint nonempty sets called domains. Each domain requires one selected high word from that set. Additional words may be selected within budget. Initially, in increasing order of cardinality, each $C_P$ disjoint from all existing domains becomes a new domain. The rest remain pending. An empty $C_P$ or more than $b$ domains proves failure.

For the next pending set $C$, the search uses three cases.

1. If any domain is contained in $C$, its eventual choice already satisfies $C$.
2. If a domain $D$ meets $C$ partially, branch by narrowing $D$ to $D\cap C$ and dropping $C$, or narrowing it to $D\setminus C$ and keeping $C$ pending. Any feasible family either meets the intersection or must meet the difference. Both branches retain every earlier requirement.
3. If every domain is disjoint from $C$, a further domain is necessary. Add $C$ if budget permits.

Each split strictly narrows a finite domain. When no obligations remain pending, an arbitrary word from each domain gives a solution. Disjointness guarantees distinct words.

## Classifying whole tests

[classify.py](classify.py) starts from the positive low families of the full run. It recomputes all possible high completions by a separate search. To resolve the first missed projection, try its allowed matching high words in increasing order. Each branch chooses one word and forbids earlier choices for that projection. Every solution has a first such word, so the branches exhaust the possibilities. Each example from the C verifier must occur among these completions.

| Reads | Low + high | Tests with positions labeled | Position orbits | Fixed by complement | Orbits allowing both symmetries |
|---:|---|---:|---:|---:|---:|
| 5 | 3 + 6 | 8,505,000 | 30 | 0 | 30 |
| 5 | 5 + 5 | 6,277,143,600 | 4,812 | 96 | 2,454 |
| 6 | 5 + 7 | 3,024,000 | 7 | 0 | 7 |
| 6 | 6 + 6 | 1,818,936,000 | 858 | 34 | 446 |
| 7 | 8 + 8 | 7,257,600 | 4 | 0 | 2 |

The labeled and position-orbit counts use the displayed orientation of each split. For unequal sizes the complementary orientation gives as many again and adds no classes in the final column. At six reads the two optimal splits give $7+446=453$ classes together.

For each low family $A$, all row orders are tried and the columns sorted. The least such list identifies the low orbit. The script checks that no two input families in the same split share this key. To find all position permutations mapping one family to another, fix the source row order, try each target row order, and match identical columns by every possible bijection. In particular this gives the stabilizer $G_A$ of $A$.

There are $10!/|G_A|$ labeled placements of $A$, each with the same number of high completions. For fixed $A$, two completions represent the same whole test up to position permutations exactly when they are in the same $G_A$-orbit. For balanced splits, complementing a representative exchanges the two families and induces an involution on these whole-test orbits. The script constructs this map and checks that applying it twice returns each orbit. If $r$ of $m$ orbits are fixed, there are $(m+r)/2$ classes after identifying complements.

### The two seven-read classes

Each of the four canonical low families uses only positions 0 through 7. Each has exactly two high completions, exchanged by swapping positions 8 and 9. The resulting four position orbits pair up under complementation.

Here is one representative of each class. The entries list positions of low ones and high zeros, numbered from 0. The first class has a position appearing just once among the low ones or just once among the high zeros. The second class has no such position. This distinction survives both symmetries.

| Low ones | High zeros |
|---|---|
| `0123 0124 0125 0345 1345 2345 0136 0347` | `6789 1789 4689 2589 5679 1269 2678 4578` |
| `0123 0124 0125 0345 0136 0347 1347 3467` | `6789 4689 2589 1589 5679 1269 4578 2568` |

In **every** shortest seven-read test the two-position differences between opposite labels form two disjoint complete graphs of order five. Each of the twenty edges occurs exactly once. The script builds the first group from position 0 and all its neighbors, then checks the full list of differences against the pairs inside that group and its complement. This structure alone explains the collisions, since any three omitted positions contain one of those pairs.

Both classes also have the same error distribution. Of the 120 projections, 102 force exactly one mistake, 14 force two and 4 force three under optimal prediction. The script computes this by summing the smaller label count at each distinct observed bit pattern.
