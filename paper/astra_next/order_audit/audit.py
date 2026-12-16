"""Exact Raw minus Masked bounds from the frozen Edit assignment schedules."""

from hashlib import sha256
from itertools import combinations, permutations, product
from pathlib import Path
import gzip
import json


PLANS = Path(__file__).resolve().parents[1] / "runs"
HASHES = {
    "t": "a09e30863ae3c6fa7e32cb805a58d2b8f3b7810a691782d5a284c74db30346bb",
    "g": "e8af46694fb9ae736b26567712b68261750a0e5c0dae06cc3d28ef44726ae50f",
}
VIEWS = {
    (view, n, None)
    for view in ("raw", "count", "posterior")
    for n in (1, 4, 5, 6, 9)
} | {("masked", None, None), ("confirmed", 5, 0), ("confirmed", 5, 1)}


def load_plan(name):
    data = (PLANS / f"transfer_{name}" / "plan.jsonl.gz").read_bytes()
    if sha256(data).hexdigest() != HASHES[name]:
        raise ValueError(f"Changed plan {name}")
    rows = []
    for position, line in enumerate(gzip.decompress(data).splitlines(), 1):
        record = json.loads(line)
        if record["position"] != position:
            raise ValueError("Nonconsecutive plan positions")
        rows.append(record["meta"])
    return tally(rows)


def tally(rows):
    """Accumulate (Raw S mass, Raw D mass, Masked mass) in thousandths."""
    projects = {r["uid"] for r in rows}
    remaining = set(product(projects, ("edit", "pair", "one"), (0, 1), (0, 1)))
    if len(projects) != 10 or len(rows) != 18 * len(remaining):
        raise ValueError("Unexpected schedule size")
    cells = [[0, 0, 0] for _ in range(36)]
    for base in range(0, len(rows), 18):
        block = rows[base:base + 18]
        keys = {(r["uid"], r["mode"], r["start"], r["producer"]) for r in block}
        views = {(r["view"], r["n"], r["confirmation"]) for r in block}
        if len(keys) != 1 or not keys <= remaining or views != VIEWS:
            raise ValueError("Incomplete, mixed or repeated block")
        remaining -= keys
        _, mode, start, producer = keys.pop()
        if mode != "edit":
            continue
        same = start == producer
        for slot, row in enumerate(block):
            cell = cells[slot if same else 18 + slot]
            if row["view"] == "raw":
                w = row["n"] if same else 10 - row["n"]
                cell[0] += w
                cell[1] += 10 - w
            elif row["view"] == "masked":
                cell[2] += 25
    return cells


def pooled(cells):
    return [tuple(map(sum, zip(a, b))) for a, b in zip(cells[:18], cells[18:])]


def evaluate(cells, rule):
    """Return both contrasts followed by absolute Raw and Masked endpoints."""
    p = r = mp = mr = 0
    for (s, d, m), action in zip(cells, rule, strict=True):
        if action == "S":
            p += s
            mp += m
        elif action == "D":
            r += d
            mr += m
        elif action != "N":
            raise ValueError("Unknown behavior")
    return p - mp, r - mr, p, r, mp, mr


def frontier(cells, alphabet):
    """Keep greatest repair contrast and a witness at every preservation value."""
    best = {0: (0, "")}
    for s, d, m in cells:
        gains = {"S": (s - m, 0), "D": (0, d - m), "N": (0, 0)}
        updated = {}
        for p, (r, prefix) in best.items():
            for action in alphabet:
                dp, dr = gains[action]
                candidate = (r + dr, prefix + action)
                if p + dp not in updated or candidate > updated[p + dp]:
                    updated[p + dp] = candidate
        best = updated
    return [(p, r, rule) for p, (r, rule) in best.items()]


def one_cut(groups, alphabet):
    for cut in range(1, 18):
        for left, right in permutations(product(alphabet, repeat=groups), 2):
            yield "".join(a * cut + b * (18 - cut) for a, b in zip(left, right))


def binary_switches(count):
    for cuts in combinations(range(1, 18), count):
        for first in (0, 1):
            yield "".join("SD"[(first + sum(k < j for k in cuts)) % 2]
                          for j in range(1, 19))


def passes(values):
    return values[0] >= 50 and values[1] > -50


def optima(points):
    for margin in (50, 25):
        yield f"maxP_R>-{margin}", max(x for x in points if x[1] > -margin)
    yield "maxR_P>=50", max((x for x in points if x[0] >= 50),
                            key=lambda x: (x[1], x[0], x[2]))


def record(name, inputs, actions, switches, target, rule, values):
    pattern = "/".join(rule[i:i + 18] for i in range(0, len(rule), 18))
    return "\t".join(map(str, (name, inputs, actions, switches, target, pattern, *values)))


def certificate():
    plans = {name: load_plan(name) for name in HASHES}
    lines = ["plan\tinputs\tactions\tswitches\ttarget\trule\tdP\tdR\tRawP\tRawR\tMaskedP\tMaskedR"]
    for groups, inputs in ((1, "slot"), (2, "slot+equality")):
        cells = {k: pooled(v) if groups == 1 else v for k, v in plans.items()}
        for actions in ("SD", "SDN"):
            rules = list(one_cut(groups, actions))
            for name, masses in cells.items():
                cuts = [(*evaluate(masses, rule)[:2], rule) for rule in rules]
                for switches, points in (("any", frontier(masses, actions)), (1, cuts)):
                    for target, (p, r, rule) in optima(points):
                        values = evaluate(masses, rule)
                        if values[:2] != (p, r):
                            raise ArithmeticError("Witness disagrees with optimum")
                        lines.append(record(name, inputs, actions, switches, target, rule, values))
        for switches in ((1, 2, 3) if groups == 1 else (1,)):
            options = one_cut(groups, "SDN") if switches == 1 else binary_switches(switches)
            for rule in options:
                if groups == 2 and rule[:18] == rule[18:]:
                    continue
                if all(passes(evaluate(m, rule)) for m in cells.values()):
                    actions = "SDN" if "N" in rule else "SD"
                    for name, masses in cells.items():
                        lines.append(record(name, inputs, actions, switches, "both",
                                            rule, evaluate(masses, rule)))
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    print(certificate(), end="")
