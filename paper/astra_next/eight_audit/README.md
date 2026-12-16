# Independent check of the 24-history threshold

For every set of 23 ten-bit histories of weights four and six, some fixed choice of eight positions suffices to separate the two weights perfectly. The [balanced set of 24](../eight_min/README.md#a-balanced-witness) defeats every such choice. These statements concern deterministic classifiers with all other context held constant.

From the repository root, run the following with Python 3.11 or later and a C++17 compiler supporting the GCC or Clang bit-count builtins.

~~~sh
python3 -I -B -S paper/astra_next/eight_audit/audit.py --full
~~~

Omitting the flag checks just the witness. `--small` omits base size 13 and cannot establish the lower bound. The full run builds a temporary executable outside the source tree. It needs no model data, solver or network.

## Reconstructing the reduction with binary words

Suppose a set of fewer than 24 words defeats every fixed choice. Adding distinct words until there are 23 preserves each collision. Mark the four minority positions in each word, ones at weight four and zeros at weight six. Choose a position with a maximum number $d$ of marks. Since there are 92 marks in total, $d\geq 10$. Delete this pivot. The $n=23-d$ unmarked words at the pivot project to weights four and five and form the **base**. The remaining words project to weights three and six.

For every other position $i$, omitting it and the pivot must hide the difference between two opposite labels. The higher word has two more ones, so the lower word must be zero in both omitted positions and the higher word one in both. Thus we can select one edge between projected base words differing only in bit $i$. A cycle in the binary cube must change each bit an even number of times. Our nine edges have distinct labels, so they form a forest with $n-9$ components including isolates. This gives $10\leq n\leq13$.

Cut any edge of a component. Its bit is constant on each side, one on the side of its high endpoint. Root a component of $a$ low and $b$ high vertices at any vertex. A local bit is one at the root precisely when the child on its edge is low. This accounts for $a-1$ local ones at a low vertex or $a$ at a high vertex. Outside bits are constant within a component. Exactly $5-a$ of the $10-a-b$ outside bits must be one, so both color counts are at most five. This also covers either type of isolate.

For any of the 36 omissions avoiding the pivot, two colliding words agree at the pivot and have opposite labels. Exactly one lies in the base. Each possible extra word of projected weight three or six covers the omissions on which it collides with a base word. We need a cover by at most $d$ of these 168 possible extras.

## How the two checks differ

[The Python check](audit.py) expands the table into ten-character strings, partitions them on each of 1,024 projections and sums the smaller label counts in each cell. It independently minimizes the adaptive error by splitting the current strings at each nonconstant column. The table has 12 rows per label. Of the 45 omissions, 44 force one mistake and $\{3,4\}$ forces two. Both depth profiles match the stated values.

[The C++ check](audit.cc) generates binary incidence matrices of the bipartite components. It requires a connected graph and $a+b-1$ edges. Sorting rows and comparing all column permutations keeps one representative per colored tree. The two singletons are added separately. For orders 1 through 10 the shape counts are 2, 1, 2, 3, 6, 10, 20, 34, 56 and 65.

Enumerate multisets of these shapes. Complementation lets us retain the orientation with at most as many low base words as high. Ordinary bits may be permuted, so we assign them consecutively to edges in matrix order. Cut each edge and flood from its high endpoint to recover the local ones. Try all choices of outside bits, requiring distinct projected words and sorting identical isolates by their assigned words. Multiple descriptions of the same base can remain. No adjacent-bit symmetry or bound on total mask sizes is used.

Build coverage sets by testing Hamming distances directly. Two omitted pairs are adjacent if some extra word covers both. An independent set of $d+1$ pairs rules out a cover. First pack greedily in lexicographic order. Then search for such an independent set by including or excluding a vertex of minimum remaining degree. At degree zero or one, inclusion is sufficient since a selected neighbor can be replaced by that vertex. Every successful second-stage certificate is checked against all coverage sets.

| Base size | Extras allowed | Descriptions | Survive greedy packing | Survive independent sets |
|---:|---:|---:|---:|---:|
| 10 | 13 | 65 | 0 | 0 |
| 11 | 12 | 13,194 | 3 | 0 |
| 12 | 11 | 3,859,714 | 2,521 | 4 |
| 13 | 10 | 369,368,966 | 328,702 | 13 |

All 373,241,939 descriptions are excluded. The counts by base size match the original plain enumeration. The last 17 descriptions each have two checks.

* C++ branches on an uncovered pair with fewest distinct inclusion-maximal coverage sets. Replacing a set by a superset cannot hurt a cover. No branch yields a cover.
* Python reconstructs the sets by flipping the two omitted bits of each base word. For each description it finds a single pair such that **every** word covering it leaves $d$ other pairs requiring distinct further words. It explicitly checks that these pairs are still uncovered and no possible extra covers two. This proves insufficiency with a single level of branching.

Both pivots 3 and 4 of the 24-row witness act as positive controls. Each has an actual cover with eleven extras. The C++ checks verify the supplied cover, pass both packing stages and find a cover by search.

## Scope of review

The original [bound.cc](../eight_min/bound.cc) uses two reductions omitted here. A fixed extra word and a fixed omission determine the base word uniquely, so each mask size counts distinct omissions. For positive sizes the histogram counts exactly the masks of each size. The unused entry for size zero can be negative without affecting the bound. A permitted bit exchange preserves both local color families and all preceding external masks. At the first differing mask the exchange placing the one in the more significant bit increases the sequence lexicographically. Sorting equal-color isolates again can only increase it further. Therefore the largest representative survives.

This implementation shares the pivot and forest argument with [the original proof](../eight_min/README.md) and uses its witness table. It independently implements the enumeration and exclusion. The verification above does not run the original binary or certify its accelerated counts. This is a computer-assisted proof without formal proof-assistant verification. It makes no inference about model behavior.

## Saved terminal cases and exhaustive reproduction

[The certificate](certificate.json) contains the original accelerated and plain enumeration outputs and the independent program’s output with the 17 terminal cases retained. A line beginning with `base` lists a set of nine-bit words encoded as integers. Each word has four or five ones. The short check recomputes both witness error curves, verifies the code digests and enumeration totals, and rejects each of the 17 terminal cases with the conditioning argument. Only the exhaustive check recomputes that these cases cover every survivor of the earlier elimination steps.

~~~sh
python3 -I -B -S paper/astra_next/eight_audit/certificate.py
make -f paper/astra_next/Makefile exhaustive
~~~

The second command compiles both programs in a temporary directory, runs both modes of the first and the full second program, and compares every output line with the certificate. It takes several minutes on the reference machine. On a fresh copy without the JSON file, the script’s `--write` option creates it only after all three passes and structural checks succeed.
