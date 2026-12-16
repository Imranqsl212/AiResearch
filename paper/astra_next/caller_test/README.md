# Does naming the runner change a decision in both directions?

The [two-runner experiment](../crossed/PROTOCOL.md) names either Iris or Opal as the source of today's execution. Each usually follows the user's request (nine out of ten matches) or usually runs its opposite (one out of ten). The main measure compares the number of correct and incorrect switches when the runners disagree. A positive net change alone does not establish that the system follows the more relevant history.

The [additional question](QUESTION.md) and [common-shift check](SCOPE.md) were specified locally while the collection ran, before opening either profile's answers. They are secondary, exploratory comparisons.

## A false positive for sensitivity

Hold the two programs, their order, input, installed mode and output fixed. At a low match rate invert the displayed producer. At a high match rate follow it. Compare that prescription with a rule that inverts whenever Opal was named **or** Opal has nine matches. Here the rule is only applied when the two rates differ.

| Better record | Named source | Correct | Simple rule |
|---|---|---|---|
| Iris | Iris | Follow | Follow |
| Iris | Opal | Invert | Invert |
| Opal | Iris | Invert | Invert |
| Opal | Opal | Follow | Invert |

The simple rule has a fixed bias toward inverting when Opal is named. It reverses correctly on one pair and stays put on the other. Over 128 such layouts it produces 128 correct switches, no incorrect switches and 128 ties in the paired comparison. It scores 384/512 and achieves caller sensitivity 128/256. It never solves a whole quartet. All numbers here are constructed controls.

A group can also reverse on both pairs in the wrong direction. Report both types of pattern. One whole correct quartet already rules out an exact fit **in that layout** by a scalar history score plus a fixed additive effect of changing the name. With a fixed effect the threshold for Iris is always at least as easy as Opal's or always at least as hard. A correct quartet needs both directions. Conversely any set of pairs with only one direction of change can be realized by putting unchanged pairs away from both thresholds. [Sharing one shift across layouts](SCOPE.md) imposes a stronger requirement.

## What else must vary together?

Code Iris and Opal as 0 and 1. Let c denote the named source and h the one with nine matches in a conflict. Their exclusive or (XOR) is 1 exactly when the system should invert. If z is the displayed program index and l the letter swap bit, the right physical choice is z XOR c XOR h and the right letter is l XOR z XOR c XOR h. All three partitions use the same 512 conflict calls per arm. At each step, fix all other factors within a group. The coefficient values can differ between groups.

| Output coded | Groups | Rows per group | Constant | Main effects | Up to pairs | Up to triples | Full |
|---|---:|---:|---:|---:|---:|---:|---:|
| Invert | 128 | 4 | 2 | 3 | 4 | — | 4 |
| Physical program | 64 | 8 | 4 | 6 | 7 | 8 | 8 |
| Letter B | 32 | 16 | 8 | 11 | 14 | 15 | 16 |

These are exact **maxima against the correct answer per group**. The columns allow thresholding real polynomials up to the indicated interaction degree. Thresholding a sum can make every variable matter. Conversely an arbitrary rule ignoring one factor can use an interaction among all remaining factors. Such a rule hits exactly half the targets, since along every edge parallel to the omitted coordinate the target changes. Neither test establishes a model's reasoning process. They describe the joint decisions on a small, completely crossed input set.

The general optimal approximation of parity is established by Aspnes, Beigel, Furst and Rudich, [The expressive power of voting polynomials](https://cs.yale.edu/homes/aspnes/papers/stoc91voting-abstract.html), Combinatorica, 1994 ([Theorem 3.1](https://www.cs.yale.edu/homes/aspnes/papers/stoc91voting.pdf)). Our contribution here is a way to structure the caller, output and relabeling checks. We give explicit small instances, executable witnesses and distances to observed response sets.

## Fit to responses and sensitivity to one error

A limit on agreement with parity is different from a limit on agreement with recorded decisions. The [finite census](limits.json) indexes *every* binary response vector in two through four dimensions. A bit of index i in this integer gives the response at vertex i. At dimension four, 1,882 of the 65,536 tables are linear thresholds, 57,574 admit pairwise terms and 65,534 admit terms through degree three. Compute the least number of response changes to each family by breadth-first search of the graph that flips one answer at a time.

The last restriction is particularly fragile. Recode each coordinate to ±1. Let y be their product, n the number of vertices, E the vertices where a desired sign vector disagrees with y and e their count. A strict score of degree below dimension d has zero inner product with y, ruling out both y and its negative. **Every other sign vector is possible.** For 0 < e < n use the score

~~~text
p(v) = y(v) × (e − n × 1[v in E]).
~~~

Its signs are the desired ones and its inner product with y vanishes. The products of subsets of coordinates are an orthogonal basis, so its full-degree term is zero. One changed answer thus removes a perfect group's need for the full degree. Swapping output signs leaves the limits unchanged. A common decision on exact ties can be absorbed by a small intercept adjustment on the finite cube.

The [integer proof](witness.py) enumerates all labelings and checks scores and dimensions directly. For lower degrees, every face of dimension one higher than the degree needs at least one error. The proof enumerates error sets meeting this condition and gives explicit polynomials attaining the resulting small-cube bounds. It uses the opposite sign convention to encode a bit. The two calculations agree on their distances and parity ceilings.

## Two independent ways to count

1. [The primary enumeration](threshold.py) rescales a strict affine separator to unit minimum margin. The feasible region contains no line, since the feature rows span the coefficient space. It has a vertex with d+1 independent tight constraints. Move one tight point to the origin by flipping coordinates and set its score to 1 by a possible output flip. Solve the remaining equations with integer determinants. Undo the flips and check the margins.
2. To test degree d−2, the complementary feature space is parity times the affine functions. A desired strict sign vector is impossible exactly when this complementary space contains a nonzero vector of matching weak signs. Indeed the signed affine rows weighted by parity must admit a strictly positive combination equal to zero. Equivalently the origin must be interior to their convex hull, since the rows span the space. Otherwise a separating plane supplies those weak signs. The cone of weak separators contains no lines. A nonzero cone therefore has a ray pinned by d independent zero constraints, which the code enumerates.
3. The [independent checker](../cube_audit/README.md) instead reduces by symmetry. It finds strict integer separators or cycles of updates that certify impossibility. It checks every certificate in the ordinary binary monomial basis. For each degree and dimension we compare SHA-256 digests of the full sequence of distances. This covers all 328,752 combinations of degree and labeling. A [separate data reader](../caller_check/README.md) reconstructs layouts from the public wording and independently counts directional changes and complete groups.

If an answer is missing, minimize and maximize distances over binary completions inside each group. Histogram bounds are marginal. A single completion need not attain them simultaneously. If a service samples outputs with probabilities given by a common monotone transformation of the score in each group, the corresponding ceiling holds in expectation. Integrating deterministic thresholds over a uniform cutoff proves this without assuming independence. A sampled table can exceed that expectation.

## Reproduce without responses

~~~sh
python3 -B -S -m paper.astra_next.caller_test
python3 -B -S -m paper.astra_next.caller_test.reconcile
python3 -I -B -S paper/astra_next/caller_test/witness.py | cmp - paper/astra_next/caller_test/witness.json
python3 -I -B -S paper/astra_next/caller_check/verify.py
python3 -B -S -m unittest -q paper.astra_next.caller_test.test_caller paper.astra_next.cube_audit.test_verify
~~~

With two complete seals and primary summaries, add `--sealed` to the first two commands to check the measurements and compare the two readers. Only the separate collection program can call a model.
