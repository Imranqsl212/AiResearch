"""Independent rank certificates and exact error checks for the depth schedules."""
import json
import subprocess
import sys
from functools import cache
from itertools import combinations
from pathlib import Path

POINTS = range(10)
BLOCKS = tuple(map(frozenset, combinations(POINTS, 4)))
EXPORTER = Path(__file__).resolve().parents[1] / "depth" / "design.py"


def certify(rows, target):
    """Stop when a minor of the requested size is nonsingular modulo 13."""
    pivots = {}
    for row in rows:
        for i, value in enumerate(row):
            factor = value % 13
            if not factor:
                continue
            if i in pivots:
                for j, entry in pivots[i]:
                    row[j] -= factor * entry
                continue
            inverse = pow(factor, -1, 13)
            pivots[i] = [(j, x * inverse % 13) for j, x in enumerate(row) if x % 13]
            if len(pivots) == target:
                return
            break
    raise ValueError(f"only {len(pivots)} independent rows, expected {target}")


def swaps():
    for prefix in BLOCKS:
        y, *others = sorted(set(POINTS) - prefix)
        for pair in combinations(prefix, 2):
            if min(prefix) in pair:  # Swapping ones and zeros negates the row.
                continue
            ones = frozenset(pair)
            zeros = prefix - ones
            signs = [(cell == ones) - (cell == zeros) for cell in (b & prefix for b in BLOCKS)]
            for x in others:
                yield [s * ((x in b) - (y in b)) for b, s in zip(BLOCKS, signs)]


def check_leaves():
    """Both sides are affine. Use the origin and ten independent directions."""
    basis = [(0, [0] * 10), (1, [0] * 10)]
    basis.extend((0, [int(i == j) for j in range(9)] + [-1]) for i in range(9))
    observed = frozenset(range(5))
    g = (0, 1, 4, 1, 0)
    for a, w in basis:
        p = {b: a + sum(w[i] for i in b) for b in BLOCKS}
        for r in range(6):
            for ones in map(frozenset, combinations(observed, r)):
                zeros = observed - ones
                low = sum(v for b, v in p.items() if b & observed == ones)
                high = sum(1 - v for b, v in p.items() if b & observed == zeros)
                if r == 1:
                    i, = ones
                    margin = sum(3*a - 1 + w[i] + w[j] for j in range(5, 10)) + 4*(1 - p[zeros])
                    if low - high != margin:
                        raise ValueError("singleton margin")
                if r == 2 and low - high != 5*(3*a - 1 + sum(w[i] for i in ones)):
                    raise ValueError("pair margin")
                base = (0, 1-a, 5*(1-a), 5*a, a, 0)[r]
                adjustment = sum(w[i] * g[r - 1] for i in ones) - sum(w[i] * g[r] for i in zeros)
                if (low if r >= 3 else high) != base + adjustment:
                    raise ValueError("node cancellation")


def losses(rows):
    if len({row["bits"] for row in rows}) != len(rows):
        raise ValueError("repeated export row")
    words = []
    for row in rows:
        bits, weight = row["bits"], row["weight"]
        if len(bits) != 10 or set(bits) != {"0", "1"} or bits.count("1") not in (4, 6) or weight <= 0:
            raise ValueError(row)
        words.extend([bits] * weight)
    low = sum(1 << i for i, word in enumerate(words) if word.count("1") == 4)
    cuts = [sum(1 << i for i, word in enumerate(words) if word[j] == "1") for j in POINTS]
    all_rows = (1 << len(words)) - 1

    def error(survivors):
        n = (survivors & low).bit_count()
        return min(n, survivors.bit_count() - n)

    def fixed(survivors, queries):
        if not queries:
            return error(survivors)
        yes = survivors & queries[0]
        return fixed(yes, queries[1:]) + fixed(survivors ^ yes, queries[1:])

    @cache
    def best(survivors, remaining):
        loss = error(survivors)
        if remaining and loss:
            for cut in cuts:
                yes = survivors & cut
                if yes and yes != survivors:
                    loss = min(loss, best(yes, remaining - 1) + best(survivors ^ yes, remaining - 1))
                    if not loss:
                        break
        return loss

    five = {fixed(all_rows, c) for c in combinations(cuts, 5)}
    six = min(fixed(all_rows, c) for c in combinations(cuts, 6))
    adaptive = best(all_rows, 5), best(all_rows, 6)
    best.cache_clear()
    return len(rows), len(words), low.bit_count(), five, six, *adaptive


def main():
    certify(([int(len(a & b) >= 3) for b in BLOCKS] for a in map(set, combinations(POINTS, 5))), 210)
    certify(([int(len(a & b) == 3) for b in BLOCKS] for a in map(set, combinations(POINTS, 6))), 210)
    certify(swaps(), 200)
    print("Independent rows mod 13: fixed five 210, six ties 210, last-read swaps 200")
    check_leaves()
    print("Leaf identities verified on 32 words and 11 basis points")
    # Support, mass, low mass, all fixed-five losses, best fixed six, adaptive five and six.
    expected = {
        "fixed210": (210, 210, 105, {55}, 42, 41, 22),
        "bit210": (210, 210, 84, {55}, 35, 55, 35),
        "mix308": (308, 420, 210, {110}, 90, 110, 70),
        "full420": (420, 420, 210, {110}, 110, 110, 110),
    }
    for name, values in expected.items():
        rows = json.loads(subprocess.check_output([sys.executable, "-B", "-S", EXPORTER, "--export", name]))
        actual = losses(rows)
        if actual != values:
            raise ValueError((name, actual, values))
        print(name, *actual)


if __name__ == "__main__":
    main()
