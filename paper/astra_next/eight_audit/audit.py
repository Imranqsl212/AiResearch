"""Check the 24 words in the adjacent proof. Add --full for the 23-word exclusion."""

from argparse import ArgumentParser
from collections import Counter
from functools import cache
from itertools import combinations
from pathlib import Path
import os
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent


def parse():
    lines = (ROOT.parent / "eight_min" / "README.md").read_text().splitlines()
    words = []
    for label in ("Low", "High"):
        line, = (x for x in lines if x.startswith("| " + label + " |"))
        for digits in line.split("|")[2].split():
            assert len(digits) == len(set(digits)) == 4
            word = "".join("1" if (str(i) in digits) == (label == "Low") else "0" for i in range(10))
            assert word.count("1") == (4 if label == "Low" else 6)
            words.append(word)
    assert len(set(words)) == len(words) == 24
    assert sum(w.count("1") == 4 for w in words) == 12
    return tuple(words)


def base_loss(words):
    a = sum(x.count("1") == 4 for x in words)
    return min(a, len(words) - a)


def projections(words):
    for k in range(11):
        for positions in combinations(range(10), k):
            cells = {}
            for w in words:
                cells.setdefault("".join(w[i] for i in positions), []).append(w)
            yield positions, sum(map(base_loss, cells.values()))


@cache
def tree(words, depth):
    if depth == 0 or not base_loss(words):
        return base_loss(words)
    values = []
    for j in range(10):
        groups = [tuple(w for w in words if w[j] == v) for v in "01"]
        if all(groups):
            values.append(sum(tree(g, depth - 1) for g in groups))
    return min(values)


def upper():
    words = parse()
    losses = dict(projections(words))
    assert len(losses) == 1024
    omissions = {tuple(sorted(set(range(10)) - set(k))): v for k, v in losses.items() if len(k) == 8}
    assert Counter(omissions.values()) == {1: 44, 2: 1} and omissions[3, 4] == 2
    fixed = [min(v for k, v in losses.items() if len(k) == i) for i in range(11)]
    adaptive = [tree(words, i) for i in range(11)]
    assert fixed == [12, 8, 7, 6, 4, 3, 2, 1, 1, 0, 0]
    assert adaptive == [12, 8, 6, 4, 1, 0, 0, 0, 0, 0, 0]
    print("All 1,024 projections and both depth profiles agree.", flush=True)
    return " ".join(str(int(w[::-1], 2)) for w in words) + "\n"


def residual(base):
    """Independently exclude a surviving base by conditioning on just one pair."""
    assert len(set(base)) == len(base)
    assert all(0 <= w < 512 and w.bit_count() in (4, 5) for w in base)
    budget = 23 - len(base)
    pairs = set(combinations(range(9), 2))
    covers = {}
    for x, y in pairs:
        for u in base:
            w = u ^ (1 << x) ^ (1 << y)
            if (u.bit_count(), w.bit_count()) in ((4, 6), (5, 3)):
                covers.setdefault(w, set()).add((x, y))
    options = {p: [s for s in covers.values() if p in s] for p in pairs}
    neighbors = {p: set().union(*v) for p, v in options.items()}
    assert all(options.values())

    def excluded(first):
        # Look for 'budget' still-uncovered pairs requiring distinct further words.
        left = pairs - first
        chosen = set()
        while left and len(chosen) < budget:
            p = min(left, key=lambda e: (len(neighbors[e] & left), e))
            chosen.add(p)
            left -= neighbors[p]
        if len(chosen) != budget:
            return False
        assert not chosen & first
        assert all(len(chosen & s) <= 1 for s in covers.values())
        return True

    assert any(all(excluded(s) for s in options[p]) for p in sorted(pairs))


def lower(data, last):
    flags = ["-std=c++17", "-O3", "-Wall", "-Wextra", "-pedantic"]
    if sys.platform == "darwin":
        prefix = subprocess.check_output(["xcrun", "--show-sdk-path"], text=True).strip()
        flags.extend(["-isystem", Path(prefix) / "usr/include/c++/v1"])
    with tempfile.TemporaryDirectory() as d:
        binary = Path(d) / "audit"
        subprocess.run([os.environ.get("CXX", "c++"), *flags, ROOT / "audit.cc", "-o", binary], check=True)
        result = subprocess.run([binary, str(last)], input=data, stdout=subprocess.PIPE, text=True, check=True)
    found = Counter()
    for line in result.stdout.splitlines():
        if line.startswith("base "):
            words = tuple(map(int, line.split()[1:]))
            residual(words)
            found[len(words)] += 1
        else:
            print(line)
    assert found == ({12: 4, 13: 13} if last == 13 else {12: 4})
    print(f"Confirmed all {sum(found.values())} residual descriptions by conditioning on one pair.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable Python assertions")
    args = ArgumentParser(description=__doc__)
    mode = args.add_mutually_exclusive_group()
    mode.add_argument("--full", action="store_true", help="Compile and exhaust bases through size 13")
    mode.add_argument("--small", action="store_true", help="Compile and check bases through size 12 only")
    opts = args.parse_args()
    data = upper()
    if opts.full or opts.small:
        lower(data, 13 if opts.full else 12)
