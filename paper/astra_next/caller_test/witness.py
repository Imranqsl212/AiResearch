"""Exact finite parity certificates. Run with python3 -I -S -B witness.py.

No data inputs. JSON is emitted on stdout. The checks use only integer arithmetic.

A vertex v is a bit mask. Coordinate j has sign X_j = (-1)**v_j. Output bit
zero means positive. A monomial with mask S has value chi(S,v). Reduction by
X_j**2 = 1 and the affine recoding of each input bit preserve the degree bound.
A deterministic threshold can absorb its cutoff into the intercept. On a finite
cube, a uniform tie decision can be made strict by an arbitrarily small constant
shift toward that decision. A decreasing rule can negate the score.

For n = 2**d let y = chi(n-1, .) and E be the set where a labeling differs
from y. Every polynomial of degree < d has sum(y*p) = 0 by cancellation.
For E empty or full this is impossible with strict signs. For every other E,
p(v) = y(v) * (len(E) - n * 1[v in E]) has the desired signs and sum(y*p) = 0.
The characters form a basis since sum_v chi(S,v)*chi(T,v) = n * 1[S == T].
Thus p has degree at most d-1. Its coefficient for each proper S is exactly
-sum_{v in E} y(v)*chi(S,v), an integer. This is a complete test at d-1.

For degree k < d the same cancellation applies on every (k+1)-dimensional
face. In particular the errors must hit each such face. We enumerate these
necessary conditions for a lower bound on errors and exhibit matching scores.
For d = 4, k = 2 at least two errors are needed on two opposite 3-faces.
For d = 4, k = 1 any four errors hitting every square would have to project
onto all four bit pairs in every two columns. Thus each column is balanced.
For a fixed error row, each of the four columns has just one other row with
the same bit. The four partners must be distinct or a bit pair would repeat.
There are only three other rows. This proves the lower bound of five errors.
"""
import json


def require(ok):
    if not ok:
        raise AssertionError("parity certificate failed")


def chi(mask, vertex):
    return 1 - 2 * ((mask & vertex).bit_count() % 2)


def walsh(values):
    """Unnormalized character transform. Its square is n times the identity."""
    result = list(values)
    n = len(result)
    step = 1
    while step < n:
        for base in range(0, n, 2 * step):
            for i in range(base, base + step):
                a, b = result[i], result[i + step]
                result[i], result[i + step] = a + b, a - b
        step *= 2
    return result


def coefficients(d, labeling):
    """Bit v of labeling specifies the output bit at vertex v. None iff impossible at d-1."""
    n = 1 << d
    require(0 <= labeling < (1 << n))
    y = [chi(n - 1, v) for v in range(n)]
    errors = [sign != 1 - 2 * ((labeling >> v) & 1) for v, sign in enumerate(y)]
    e = sum(errors)
    if e in (0, n):
        return None
    z = walsh([sign * (e - n * bad) for sign, bad in zip(y, errors)])
    require(z[-1] == 0 and all(a % n == 0 for a in z))
    return [a // n for a in z]


def face_masks(d, size):
    """Masks of the vertices on all faces with 'size' free coordinates."""
    n = 1 << d
    for free in range(n):
        if free.bit_count() == size:
            fixed = (n - 1) ^ free
            for anchor in range(n):
                if not (anchor & free):
                    yield sum(1 << v for v in range(n) if v & fixed == anchor)


def witness(d, k, target):
    """An explicit integer polynomial attaining the upper bound."""
    n = 1 << d
    if k == d - 1:
        return coefficients(d, target ^ 1)  # sole error at v = 0
    if k == 0:
        return [1] + [0] * (n - 1)
    if k == 1 and d in (3, 4):
        return [d - 3] + [-int(mask.bit_count() == 1) for mask in range(1, n)]
    if k == 2 and d == 4:
        return [-1] + [-int(mask.bit_count() == 2) for mask in range(1, n)]
    raise ValueError((d, k))


def dimension(d):
    n = 1 << d
    total = 1 << n
    target = sum((v.bit_count() % 2) << v for v in range(n))
    # Check all basis identities directly, independently of walsh().
    basis = [[chi(mask, v) for v in range(n)] for mask in range(n)]
    for i, row in enumerate(basis):
        for j, column in enumerate(basis):
            require(sum(a*b for a, b in zip(row, column)) == n * (i == j))
        require(walsh(row) == [n * (i == j) for j in range(n)])
    histogram = [0] * (n + 1)
    impossible = []
    for labeling in range(total):
        coeff = coefficients(d, labeling)
        if coeff is None:
            impossible.append(labeling)
            continue
        # Evaluate from coefficients, never relying on a floating-point solver.
        vals = walsh(coeff)
        require(0 not in vals and coeff[-1] == 0)
        require(sum((value < 0) << v for v, value in enumerate(vals)) == labeling)
        histogram[n - (labeling ^ target).bit_count()] += 1
    require(sorted(impossible) == sorted([target, target ^ (total - 1)]))
    require(sum(histogram) == total - 2)

    results = []
    for k in range(d):
        faces = list(face_masks(d, k + 1))
        require(all(face.bit_count() == 1 << (k + 1) for face in faces))
        # Even on an arbitrary fixed face the target is parity up to a sign.
        for face in faces:
            for mask in range(n):
                if mask.bit_count() <= k:
                    require(sum(basis[-1][v] * basis[mask][v] for v in range(n)
                                if (face >> v) & 1) == 0)
        # A mask passing this test need not be realizable when k < d-1.
        minimum = min(e.bit_count() for e in range(total)
                      if all(e & face for face in faces))
        coeff = witness(d, k, target)
        require(all(c == 0 or mask.bit_count() <= k for mask, c in enumerate(coeff)))
        scores = [sum(c * basis[mask][v] for mask, c in enumerate(coeff)) for v in range(n)]
        require(0 not in scores)
        errors = [v for v, score in enumerate(scores) if score * basis[-1][v] < 0]
        require(len(errors) == minimum)
        results.append(dict(degree=k, faces=len(faces), minimum_errors=minimum,
                            maximum_correct=n - minimum, coefficients=coeff,
                            scores=scores, error_vertices=errors))
    require(results[-1]["maximum_correct"] == max(i for i, c in enumerate(histogram) if c))
    return dict(dimension=d, vertices=n, labelings_checked=total, target_mask=target,
                degree_d_minus_one=dict(impossible_masks=impossible, feasible=sum(histogram),
                                        feasible_by_number_correct=histogram),
                sharp_bounds=results)


def main():
    report = {
        "scope": "Synthetic complete, uniformly weighted conflict cubes. No observed responses.",
        "bits": "z = producer index, c = 0 for Iris, h = 0 for Iris good and Opal bad, l = label swap. Physical target z XOR c XOR h. Letter target z XOR c XOR h XOR l.",
        "cube_order_low_bit_first": [["c", "h"], ["z", "c", "h"], ["z", "c", "h", "l"]],
        "conventions": "Each omitted factor is fixed within a cube. A fixed target flip negates the witness. Output bit 0 means positive. Bit v of a labeling mask is the output at vertex v. Coefficient index S denotes the product over bits j of S of (-1)^v_j. Index 0 is the intercept.",
        "deterministic": "Each fixed layout may use its own degree-bounded polynomial and threshold, with a common tie decision across its vertices. The degree restriction is on the specified bits.",
        "stochastic": "If the probability of output 0 is a common monotone function of that score on a cube, its expected accuracy obeys the same bound. Integrate the deterministic upper level sets over a uniform cutoff. No independence is needed. Strictly interior probabilities give a strict inequality since some cutoffs yield constant decisions. Independent draws may exceed the bound in a realized table.",
        "dimensions": [dimension(d) for d in (2, 3, 4)],
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
