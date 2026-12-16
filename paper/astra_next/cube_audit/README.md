# Exact Boolean cube audit

From the repository root, run either command with Python 3.10 or newer. Both use only the standard library.

```sh
python3 -IBS paper/astra_next/cube_audit/verify.py
python3 -IBS paper/astra_next/cube_audit/test_verify.py
```

The first command writes JSON keyed by dimension `d` and maximum degree `k`.
Vertex `x` has input bit 0 first. Its label is bit `x` of the table integer `m`,
with 1 positive and 0 negative. `histogram[r]` counts tables at distance `r`.
`sha256` hashes one unsigned distance byte per table in ascending order from
`m = 0`. `best_parity_agreement` is the correct fraction for odd parity.
The fraction is exactly representable because the vertex count is a power of two.

## Why the calculation is exact

1. Coordinate permutations and flips preserve the space of polynomials of degree
   at most `k`. Negating a polynomial flips its output. Enumerating these
   transformations partitions all tables into 4, 14 and 222 classes for dimensions
   2, 3 and 4. The program checks full coverage and disjointness.
2. For each representative, the search uses the Walsh products of `1 - 2*x_j`
   through degree `k`, including the empty product. It adds the label times
   the feature row whenever the signed margin is nonpositive. A pass with no
   updates gives a strict separator. If a weight vector recurs at a pass boundary,
   the intervening updates sum to zero. Their multiplicities are nonnegative
   integers with at least one positive entry. An inconclusive search raises an error.
3. Both kinds of witness are checked with integer arithmetic in ordinary Boolean
   monomials. For a separator, expand the products and check every sign.
   For a dependence, check that the weighted signed sum vanishes for each
   monomial. A real strict separator would then give a weighted sum of margins
   that was both positive and zero, which is impossible.
4. Breadth-first search starts simultaneously from all feasible tables. Each edge
   flips one output, so the shortest path gives minimum Hamming distance. Tests
   check the nearest-neighbor distance equation, symmetry, degree monotonicity
   and endpoint cases, with a regression digest for dimension 4 and degree 2.
