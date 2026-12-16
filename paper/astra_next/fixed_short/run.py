"""Check the witnesses by projection and reproduce the lower bounds."""

import argparse
from collections import Counter
from itertools import combinations
from math import comb
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile


# Entries give the budget, one-positions of low rows, zero-positions of high rows,
# and a partition into cliques of two-position differences.
WITNESSES = (
    (5, "0123 0145 2345", "0678 1678 0169 0179 0189 6789", "019 23 45 678"),
    (5, "0123 0124 0125 0345 2345", "1678 0169 0179 0189 6789", "09 12 345 678"),
    (6, "0123 0145 2345 0246 1357", "0246 1789 3789 5789 0689 2689 4689", "0246 1357 89"),
    (6, "0123 0124 0125 0345 1345 2345", "0678 1678 0169 0179 0189 6789", "0129 345 678"),
    (7, "0123 0124 0125 0345 1345 2345 0136 0347",
     "4578 2678 1269 5679 4689 2589 1789 6789", "01269 34578"),
)
MINIMA = {5: (9, 10), 6: (12, 12), 7: (16, 16)}
SPLITS = {5: {(3, 6)}, 6: {(5, 7), (6, 6)}, 7: {(8, 8)}}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def bits(digits):
    return sum(1 << int(x) for x in digits)


def check_witnesses():
    controls = []
    print("reads low high  error counts by projection")
    for d, ones, zeros, groups in WITNESSES:
        for block in ones.split() + zeros.split():
            require(len(block) == len(set(block)) == 4 and set(block) <= set("0123456789"),
                    f"Invalid block {block}")
        lo = [bits(s) for s in ones.split()]
        hi = [1023 ^ bits(s) for s in zeros.split()]
        require(len(set(lo + hi)) == len(lo + hi), "Duplicate history")
        require(all(x.bit_count() == 4 for x in lo), "Invalid low weight")
        require(all(x.bit_count() == 6 for x in hi), "Invalid high weight")
        require(len(groups.split()) == 9 - d, "Wrong number of groups")
        require(sorted(groups.replace(" ", "")) == list("0123456789"), "Bad partition")
        differences = {x ^ y for x in lo for y in hi}
        for group in groups.split():
            for pair in combinations(group, 2):
                require(bits(pair) in differences, f"Missing difference {pair}")

        # Work on the observed positions directly, including larger differences.
        hist = Counter()
        for observed in combinations(range(10), d):
            mask = bits(observed)
            lows = Counter(row & mask for row in lo)
            highs = Counter(row & mask for row in hi)
            hist[sum((lows & highs).values())] += 1
        require(sum(hist.values()) == comb(10, d) and min(hist) == 1,
                f"Wrong minimum error for {d} reads")
        counts = "  ".join(f"{e} error{'s' if e > 1 else ''} on {hist[e]}" for e in sorted(hist))
        print(f"{d:5} {len(lo):3} {len(hi):4}  {counts}")
        controls.append((d, len(lo), len(hi), *lo))
    return controls


def verify_exclusions(text, controls):
    lines = text.splitlines()
    require(lines[0] == "reads low high families search_calls", "No exclusion table")
    excluded = set()
    for line in lines[1:]:
        d, a, b, families, calls = map(int, line.split())
        require(calls >= families > 0, f"Missing search for {d}, {a}, {b}")
        excluded.add((d, a, b))
    for d, (minimum, balanced) in MINIMA.items():
        positive = {(a, b) for k, a, b, *_ in controls if k == d}
        require(min(map(sum, positive)) == minimum, "Wrong witness size")
        require((balanced // 2, balanced // 2) in positive, "No balanced witness")
        require({p for p in positive if sum(p) == minimum} == SPLITS[d], "Wrong splits")
        for n in range(2, minimum + 1):
            for a in range(1, n // 2 + 1):
                b = n - a
                if (a, b) in positive:
                    continue
                # Add fresh rows of each class up to any excluded pair of sizes.
                require(any(k == d and a <= x and b <= y for k, x, y in excluded),
                        f"Unresolved sizes for {d} reads and {a} + {b} rows")
        require(balanced == minimum + minimum % 2, "Check the balanced lower bound")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--witness-only", action="store_true", help="skip compilation")
    mode.add_argument("--plain", action="store_true", help="disable duplicate-family cache")
    args = parser.parse_args()
    controls = check_witnesses()
    if args.witness_only:
        return
    source = Path(__file__).resolve().with_name("bound.cc")
    compiler = shlex.split(os.environ.get("CXX", "c++"))
    if sys.platform == "darwin":
        sdk = subprocess.check_output(["xcrun", "--show-sdk-path"], text=True).strip()
        headers = Path(sdk) / "usr/include/c++/v1"
        if headers.is_dir():
            compiler += ["-isystem", str(headers)]
    with tempfile.TemporaryDirectory() as folder:
        binary = str(Path(folder) / "bound")
        subprocess.run([*compiler, "-std=c++17", "-O3", str(source), "-o", binary],
                       check=True)
        payload = "".join(" ".join(map(str, row)) + "\n" for row in controls)
        accepted = subprocess.check_output([binary, "--controls"], input=payload, text=True)
        require([tuple(map(int, s.split())) for s in accepted.splitlines()]
                == [c[:3] for c in controls], "Positive controls failed")
        print("Cover search accepted all five witness families.", flush=True)
        result = subprocess.check_output([binary] + (["--plain"] if args.plain else []),
                                         text=True)
    verify_exclusions(result, controls)
    print(result, end="")
    print("Labeled family totals match the binomial counts through size seven.")
    print("Verified minima of 9, 12 and 16 rows, with 10, 12 and 16 under balance.")


if __name__ == "__main__":
    main()
