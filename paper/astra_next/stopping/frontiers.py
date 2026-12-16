"""Cost of adaptive observations in 4-vs-6 decks. Uses only public test designs."""

from argparse import ArgumentParser
from fractions import Fraction as F
from functools import cache
from itertools import combinations
from math import factorial
import json
from pathlib import Path
from typing import NamedTuple


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DEST = HERE / "frontiers.json"
TABLES = HERE / "tables.md"


def schedules():
    """Ten agreement bits per row. Exhaustive blocks do not require stored enumerations."""
    quad = json.loads((ROOT / "identification/decks.json").read_bytes())
    yield "quad60", [entry["bits"] for entry in quad["decks"]["quad60"]]

    balanced = json.loads((ROOT / "balanced_history/schedules.json").read_bytes())
    request = balanced["requested"]
    cycle = ["".join("1" if a == b else "0" for a, b in zip(w, request, strict=True))
             for w in balanced["blocks"]["cycle40"]]
    yield "cycle40", cycle
    full = ["".join("1" if i in ones else "0" for i in range(10))
            for k in (4, 6) for ones in combinations(range(10), k)]
    yield "full420", full
    yield "balanced200", [w for w in full if sum(2 * (a == "1" and b == "A")
                            for a, b in zip(w, request, strict=True)) == w.count("1")]


class Policy(NamedTuple):
    reads: int       # Total number of coordinates requested over all rows
    hits: int        # Number agreeing with the four/six rule
    depth: int       # Longest path in this particular tree
    tree: str        # Prefix form. Digit j then the zero and one subtrees. - invert, + follow.


def policies(rows, cap=9):
    """Enumerate the non-dominated integral (total reads, hits) pairs with witnesses."""
    if not rows or any(type(w) is not str or len(w) != 10 or set(w) - {"0", "1"}
                       or w.count("1") not in (4, 6) for w in rows):
        raise ValueError("Expected complete 4-vs-6 binary words")
    if type(cap) is not int or not 0 <= cap <= 10:
        raise ValueError("Expected an integer depth cap from zero through ten")
    nrows = len(rows)
    high = sum((w.count("1") == 6) << i for i, w in enumerate(rows))
    columns = [sum((w[j] == "1") << i for i, w in enumerate(rows)) for j in range(10)]

    @cache
    def solve(state, remaining):
        size = state.bit_count()
        yes = (state & high).bit_count()
        most = max(yes, size - yes)
        stop = Policy(0, most, 0, "+" if 2 * yes > size else "-")
        if most == size or remaining == 0:
            return (stop,)
        best = {most: stop}
        for index, mask in enumerate(columns):
            one = state & mask
            zero = state ^ one
            if not zero or not one:
                continue
            low = solve(zero, remaining - 1)
            upper = solve(one, remaining - 1)
            for a in low:
                for b in upper:
                    hits = a.hits + b.hits
                    if hits <= most:
                        continue
                    effort = size + a.reads + b.reads
                    depth = 1 + max(a.depth, b.depth)
                    old = best.get(hits)
                    if old is None or (effort, depth) < (old.reads, old.depth):
                        best[hits] = Policy(effort, hits, depth, str(index) + a.tree + b.tree)
        retained = []
        for hits in sorted(best, reverse=True):
            p = best[hits]
            if not retained or p.reads < retained[-1].reads:
                retained.append(p)
        return tuple(reversed(retained))

    try:
        return solve((1 << nrows) - 1, cap)
    finally:
        solve.cache_clear()


def corners(points):
    """Indices of consecutive vertices of the upper concave envelope."""
    hull = []
    for i, c in enumerate(points):
        while len(hull) > 1:
            a, b = points[hull[-2]], points[hull[-1]]
            if (b.hits - a.hits) * (c.reads - b.reads) > (c.hits - b.hits) * (b.reads - a.reads):
                break
            hull.pop()
        hull.append(i)
    return hull


def price(a, b):
    """Per-read price at a tie, measured in units of one incorrect deployment."""
    return F(b.hits - a.hits, 5 * (b.reads - a.reads))


def mixture(points, budget):
    """Policy lottery for a rational upper bound on total reads in expectation."""
    if type(budget) not in (int, F) or budget < 0:
        raise ValueError("Expected a nonnegative exact budget")
    ids = corners(points)
    for lo, hi in zip(ids, ids[1:]):
        a, b = points[lo], points[hi]
        if budget < b.reads:
            weight = F(budget - a.reads, b.reads - a.reads)
            return [(lo, 1 - weight), (hi, weight)] if weight else [(lo, F(1))]
    return [(ids[-1], F(1))]


def prefixes(rows):
    """Perfect classification with a fixed scan order and early stopping."""
    low = [int(w[::-1], 2) for w in rows if w.count("1") == 4]
    high = [int(w[::-1], 2) for w in rows if w.count("1") == 6]
    sizes = []
    for mask in range(1024):
        ambiguous = {x & mask for x in low} & {x & mask for x in high}
        sizes.append(sum((x & mask) in ambiguous for x in low+high))

    @cache
    def hist(mask):
        if mask == 1023:
            return {0: (1, "")}
        counts = {}
        for i in range(10):
            if not mask & (1 << i):
                for r, (freq, witness) in hist(mask | (1 << i)).items():
                    key = r + sizes[mask]
                    count, order = counts.get(key, (0, "z"))
                    counts[key] = (count+freq, min(order, str(i)+witness))
        return counts

    distribution = hist(0)
    hist.cache_clear()
    mean = F(sum(k*freq for k, (freq, _) in distribution.items()), factorial(10)*len(rows))
    return dict(best=distribution[min(distribution)][1], worst=distribution[max(distribution)][1],
                displayed=sum(sizes[(1 << k)-1] for k in range(10)),
                random_mean=str(mean), totals=[[k, distribution[k][0]] for k in sorted(distribution)])


def report(rows):
    n = len(rows)
    points = policies(rows)
    ids = corners(points)
    hard = policies(rows, 4)[-1]
    avg = max(i for i, p in enumerate(points) if p.reads <= 4 * n)
    lottery = mixture(points, 4 * n)
    rate = sum(points[i].hits * w for i, w in lottery) / n
    return dict(rows=n, deterministic=[p._asdict() for p in points],
                vertices=ids, price_ties=[str(price(points[i], points[j])) for i, j in zip(ids, ids[1:])],
                prefix=prefixes(rows), hard4=hard._asdict(), mean4=avg,
                mean4_lottery=dict(weights=[[i, str(w)] for i, w in lottery],
                                   agreement=str(rate), success=str((2 + rate) / 5)))


def tables(reports):
    out = [
        "# Adaptive stopping by schedule",
        "",
        "Each history receives equal weight. The hard cap applies on every path. The mean cap "
        "permits longer paths. A lottery draws its tree independently of the history.",
        "",
        "## Four reads",
        "",
        "| Schedule | Hard cap, hits/rows | Mean cap, hits/rows | Reads used/allowed at mean cap "
        "| Mean cap lottery, hit rate | Lottery, success |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, d in reports.items():
        n, h = d["rows"], d["hard4"]["hits"]
        p = d["deterministic"][d["mean4"]]
        mix = d["mean4_lottery"]
        out.append(f"| {name} | {h}/{n} | {p['hits']}/{n} | {p['reads']}/{4*n} | "
                   f"{mix['agreement']} | {mix['success']} |")
    out.extend([
        "",
        "## Price of information",
        "",
        "Each line is a vertex of the upper boundary for lotteries. The last column gives the price "
        "per read at which the next vertex ties this one. Below that price the next vertex beats "
        "this one. One incorrect deployment costs one unit. Success integrates over the unobserved "
        "request before deducting read costs.",
        "",
        "| Schedule | Reads/rows | Mean reads | Hits/rows | Success | Price tie |",
        "|---|---:|---:|---:|---:|---:|",
    ])
    for name, d in reports.items():
        n = d["rows"]
        for index, tie in zip(d["vertices"], d["price_ties"] + ["end"], strict=True):
            p = d["deterministic"][index]
            x, y = p["reads"], p["hits"]
            out.append(f"| {name} | {x}/{n} | {F(x,n)} | {y}/{n} | {F(2*n+y,5*n)} | {tie} |")
    out.extend([
        "",
        "## Perfect policy agreement in a fixed order",
        "",
        "An observer can stop after any prefix. Each of the 3,628,800 orders is counted once. "
        "Costs in the four middle columns are total coordinate reads over the block. "
        "Only the last column averages over both rows and orders. Display order follows the "
        "saved design before any common permutation.",
        "",
        "| Schedule | Rows | Adaptive | Best prefix | Display prefix | Worst prefix | Random order mean |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ])
    for name, d in reports.items():
        p = d["prefix"]
        out.append(f"| {name} | {d['rows']} | {d['deterministic'][-1]['reads']} | "
                   f"{p['totals'][0][0]} | {p['displayed']} | {p['totals'][-1][0]} | "
                   f"{p['random_mean']} |")
    out.extend([
        "",
        "## Reading the witnesses",
        "",
        "In [frontiers.json](frontiers.json), deterministic policies are indexed from zero "
        "in order of total reads. The vertices, mean-cap index and lottery weights refer to "
        "this list. The hard-cap witness is given separately. Each tree starts with a zero-based "
        "coordinate followed by its zero and one subtrees, or ends in + for follow and − for invert. "
        "For instance, the three characters 0-+ mean to follow if the first bit equals one.",
        "",
        "See [analysis and assumptions](README.md) for the two benchmarks and verification commands.",
    ])
    return "\n".join(out) + "\n"


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate witnesses and tables")
    opt = parser.parse_args()
    reports = {name: report(rows) for name, rows in schedules()}
    for dest, data in ((DEST, json.dumps(reports, indent=2) + "\n"), (TABLES, tables(reports))):
        if opt.write:
            dest.write_text(data, encoding="utf-8")
        if dest.read_bytes() != data.encode("utf-8"):
            raise ValueError(f"Changed {dest.name}")
    print({k: len(r["deterministic"]) for k, r in reports.items()})


if __name__ == "__main__":
    main()
