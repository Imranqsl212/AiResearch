# Independent check of the seven fixed reads

**Verdict.** The [180-history exclusion](../fixed_180/README.md) holds. Among uniform distributions on distinct histories of weights four and six, **210** is the minimum support forcing error 1/6 against all seven fixed reads. This calculation permits unequal class sizes and unpaired words. It does not establish the exact minimum for unequal probabilities.

I reviewed the original arguments and code before writing [a second implementation](proof.py). It imports none of that code and uses no experimental data. From the repository root run

~~~sh
python3.11 -I -B -S paper/astra_next/fixed_verify/proof.py
~~~

## Where the exclusion could fail

* **Equality versus average.** For each word, exactly 20 of 120 omissions fool majority. A fixed predictor may pick whichever mask and cell decisions it likes. Maintaining the 1/6 floor against the best predictor therefore forces equal losses on all masks and forbids an improvement on even one observation. The verifier groups raw projected words directly. Each majority error has three possible opposite-class rivals. At least one must survive. The fixed-bit 210-word example has exactly 35 minimum errors for every mask.
* **Multiplicity.** Count a block twice if both orientations occur. For 180 words there must be 30 blocks disjoint from each triple. Counting omissions through one point gives 36 × 30 / 10 = 108 blocks disjoint from that point. Through two it gives 8 × 30 / 4 = 60. Inclusion and exclusion yields 72, 24, 6 blocks containing one, two, three specified points. The last number scales as support size divided by 30. The count disjoint from a four-set is 12 plus its multiplicity. The alternating sum up to triples for a five-set vanishes, equating its internal block count with that of its complement.
* **Symmetry.** Without doubles, every triple is missing precisely one extension. I fixed only the matching through a pair, completed the cover in reverse triple order and built constraints from the projected rivals. A stack search rejects all 24 completions using 1,440 three-block constraints apiece. With a double, I enumerated all 24,225 ordered graph pairs including both orders of unequal sizes. Orbit closure under adjacent transpositions and sign reversal leaves 41 representatives. Permutations within the four-set remain free. Row choices therefore use multisets, allowing repetitions.
* **Row completeness.** I rederived the four marginal equations in the [original proof](../fixed_180/README.md#four-rows). In particular the six incidence sums total 72 + 4 − 28 = 48, giving exactly 16 occurrences of Z per row. For a given sign of Z and a point carrying the opposite P sign, its incident triples induce a graph hitting every triple on the other five points. All 388 such graphs are tried, requiring edges between nonneighbors of the point in the six-point graph. Graphs are joined on common triples. Any unused triple lacks an opposite P witness. A nonempty sign needs at least four occurrences to cover ten triples with at most three per edge. If only one sign occurs, choose the four missing triples directly. Join signs by the six incidence counts. The complementary-triple bound follows because different colors in one row require distinct opposite colors outside it.
* **Matching and rejection.** I chose the first three P multiplicity vectors with repetition and solved for the fourth. Separate byte coordinates compare the Z counts with no carry. Omitting the other three points of the double block requires a Z witness in a different row, even when two rows are identical. For each candidate I allowed both colors on all 90 unspecified blocks. In each case a specified word had a projection where every possible rival was absent or itself lacked a rival on another projection. Removing options cannot repair that contradiction.

| Graph sizes | Orbits | Rows | Row multisets | Survive |
|---|---:|---:|---:|---:|
| 6, 8 | 19 | 9,471 | 52 | 0 |
| 7, 7 | 22 | 11,021 | 191 | 0 |

The original Boolean search and this graph join agree on all four columns of counts. The [smaller-size argument](../seven/uniform.md) was reviewed and its checker rerun, including the positive control. Its separate local searches for sizes below 180 were not reimplemented here.
