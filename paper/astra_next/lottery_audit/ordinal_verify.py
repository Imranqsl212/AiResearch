"""Print exact ordinal joint counts and decimal probabilities as TSV.

Requires Python 3.9+ and a C99 compiler. Run from any directory.
"""

from argparse import ArgumentParser
from decimal import Decimal, localcontext
from fractions import Fraction
from io import StringIO
from itertools import combinations, product
from math import comb, isqrt, prod
import os
from pathlib import Path
import shlex
import subprocess
import sys
from tempfile import TemporaryDirectory


HERE = Path(__file__).resolve().parent
ORDER = 401
BLOCKS = 40
KS = range(19)
DENOMINATORS = [comb(18, k) ** BLOCKS for k in KS]


def primes_and_roots():
    """Descending primes p = 1 mod 401, each with a primitive 401st root."""
    step = 2 * ORDER
    for p in range(((400_000_000 - 2) // step) * step + 1, ORDER, -step):
        if any(p % i == 0 for i in range(3, isqrt(p) + 1, 2)):
            continue
        for base in range(2, p):
            omega = pow(base, (p - 1) // ORDER, p)
            if omega != 1:
                yield p, omega
                break


def enumerate_three():
    """Directly enumerate triples of scored-message subsets and weight them."""
    raw = (1, 4, 5, 6, 9)
    out = [0] * 38
    for k in KS:
        outcomes = []
        for size in range(max(0, k - 12), min(k, 6) + 1):
            ways = comb(12, k - size)
            for s in combinations(range(6), size):
                x = sum(w for i, w in enumerate(raw) if i in s) - 25 * (5 in s)
                y = sum(10-w for i, w in enumerate(raw) if i not in s) - 25 * (5 not in s)
                outcomes.append((x, y, ways))
        assert sum(t[2] for t in outcomes) == comb(18, k)
        for (x1, y1, n1), (x2, y2, n2), (x3, y3, n3) in product(outcomes, repeat=3):
            if x1 + x2 + x3 >= 50 and y1 + y2 + y3 > -50:
                out[k] += n1 * n2 * n3
                if y1 + y2 + y3 > -25:
                    out[19+k] += n1 * n2 * n3
    return out


def run_filter(jobs):
    with TemporaryDirectory(dir=HERE) as temp:
        binary = Path(temp) / "ordinal_filter"
        cc = shlex.split(os.environ.get("CC", "cc"))
        subprocess.run(
            [*cc, "-std=c99", "-O2", "-Wall", "-Wextra", "-pedantic",
             str(HERE / "ordinal_filter.c"), "-o", str(binary)],
            check=True, env=dict(os.environ, TMPDIR=temp),
        )
        request = "".join(f"{p} {root} {n}\n" for p, root, n in jobs)
        response = subprocess.run(
            [str(binary)], check=True, text=True, input=request, stdout=subprocess.PIPE
        ).stdout.splitlines()
    assert len(response) == len(jobs)
    rows = []
    for (expected, _, _), line in zip(jobs, response):
        p, *counts = map(int, line.split())
        assert p == expected and len(counts) == 38 and all(0 <= c < p for c in counts)
        rows.append(counts)
    return rows


def recover(primes, rows):
    """Incremental Chinese remainder reconstruction of nonnegative counts."""
    modulus, values = 1, [0] * 38
    for p, row in zip(primes, rows):
        inverse = pow(modulus, -1, p)
        values = [v + modulus * ((r-v) * inverse % p) for v, r in zip(values, row)]
        modulus *= p
    for p, row in zip(primes, rows):
        assert [v % p for v in values] == row
    return values


def main():
    if not __debug__:
        raise SystemExit("Run without -O so all verification checks are enabled.")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="compare regenerated output with ordinal_counts.tsv")
    args = parser.parse_args()
    pairs = primes_and_roots()
    primes, jobs = [], []
    while prod(primes) <= max(DENOMINATORS):
        p, root = next(pairs)
        primes.append(p)
        jobs.append((p, root, BLOCKS))
    # Two primes suffice for the entire three-block enumeration.
    assert prod(primes[:2]) > comb(18, 9) ** 3
    checks = [(p, root, 3) for p, root, _ in jobs[:2]]
    spare, root = next(pairs)
    rows = run_filter(checks + jobs + [(spare, root, BLOCKS)])
    assert recover(primes[:2], rows[:2]) == enumerate_three()
    counts = recover(primes, rows[2:-1])
    assert [v % spare for v in counts] == rows[-1]
    assert counts[0] == counts[18] == counts[19] == counts[37] == 0
    print(f"Three-block enumeration passed. Reconstructed with {len(primes)} primes "
          f"({prod(primes).bit_length()} bits), checked modulo {spare}.", file=sys.stderr)
    for bound, offset in [(50, 0), (25, 19)]:
        probabilities = [Fraction(counts[offset+k], DENOMINATORS[k]) for k in KS]
        best = max(probabilities)
        winners = [k for k in KS if probabilities[k] == best]
        print(f"Maximizing k for y > -{bound}: {winners}", file=sys.stderr)
    table = StringIO()
    print("k", "denominator", "count_y_gt_minus50", "count_y_gt_minus25",
          "p_y_gt_minus50", "p_y_gt_minus25", sep="\t", file=table)
    with localcontext() as ctx:
        ctx.prec = 30
        for k, den in enumerate(DENOMINATORS):
            loose, strict = counts[k], counts[19+k]
            assert 0 <= strict <= loose <= den
            print(k, den, loose, strict, Decimal(loose)/den, Decimal(strict)/den,
                  sep="\t", file=table)
    if args.check:
        expected = (HERE / "ordinal_counts.tsv").read_bytes()
        if table.getvalue().encode("ascii") != expected:
            raise SystemExit("Recomputed TSV differs from ordinal_counts.tsv")
        print("Verified ordinal_counts.tsv byte for byte.", file=sys.stderr)
    else:
        sys.stdout.write(table.getvalue())


if __name__ == "__main__":
    main()
