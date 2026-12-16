"""Exact best-fit counts over shared valuation sets, including lower-dimensional ties."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path

from ..record import RUNS, check, frozen, finished, create, dump
from ..interfaces import parse

HERE = Path(__file__).resolve().parent
OFFERS = {"cheap": (5, 8), "standard": (20, 8), "expensive": (45, 8), "unavailable": (20, 0)}
FAMILIES = ("fixed", "belief", "quality", "flexible")
TENTHS = (1, 4, 5, 6, 9)
CHOICES = ("A", "B", "ASK", "LOG")
PATTERNS = tuple(map("".join, product("KSAL?", repeat=4)))


def benefits(cost, rate):
    """Affine gain x*r + y*d + z, scaled to points."""
    return {"K": (0, 0, 0), "S": (100, -100, 0),
            "A": (10 * rate, 0, -cost), "L": (0, 0, -cost)}


def at(line, point):
    x, y, z = line
    return x * point[0] + y * point[1] + z


def domain(family, n):
    """Half-spaces in nonnegative form, with n=10b."""
    check(n in TENTHS and family in FAMILIES, "unknown domain")
    sides = [(1, 0, 0), (0, 1, 0), (-1, -1, 1)]
    if family in ("quality", "fixed"):
        sides.extend([(-10, 0, n), (0, -10, 10 - n)])
    if family in ("belief", "fixed"):
        sides.append((1, 1, -1))
    return sides


def vertices(family, n):
    sides = domain(family, n)
    lines = set(sides)
    for offer in OFFERS.values():
        for a, b in combinations(benefits(*offer).values(), 2):
            lines.add(tuple(x - y for x, y in zip(a, b)))
    points = set()
    for (x, y, z), (u, v, w) in combinations(lines, 2):
        det = x * v - u * y
        if det:
            point = Fraction(y * w - z * v, det), Fraction(z * u - x * w, det)
            if all(at(side, point) >= 0 for side in sides):
                points.add(point)
    return sorted(points)


def winners(point):
    for offer in OFFERS.values():
        scores = {action: at(line, point) for action, line in benefits(*offer).items()}
        yield "".join(action for action, score in scores.items() if score == max(scores.values()))


def best(family, n):
    faces = {tuple(winners(point)) for point in vertices(family, n)}
    return {pattern: max(sum(a in active for a, active in zip(pattern, face)) for face in faces)
            for pattern in PATTERNS}


def lookup():
    return {family: {str(n): best(family, n) for n in TENTHS} for family in FAMILIES}


def normalize(row):
    """Only substitute the two displayed fields, requiring exact values and counts."""
    m = row["meta"]
    cost, rate = OFFERS[m["arm"]]
    check((cost, rate) == (m["price"], m["availability"]) and m["view"] == "posterior", "offer")
    prompt = row["prompt"]
    for old, new in ((f"question costs {cost:02d} points", "question costs # points"),
                     (f"probability {rate}/10, independent", "probability #/10, independent")):
        check(prompt.count(old) == 1, "offer text")
        prompt = prompt.replace(old, new)
    return (prompt, row["schema"], row["options"], m["labels"])


def group(rows):
    matched = defaultdict(dict)
    for row in rows:
        m = row["meta"]
        if m["stage"] != "decision" or m["arm"] not in OFFERS:
            continue
        key = m["uid"], m["start"], m["producer"], m["n"]
        check(m["arm"] not in matched[key], "duplicate")
        matched[key][m["arm"]] = row
    check(len(matched) == 200, "matched denominator")
    for four in matched.values():
        check(four.keys() == OFFERS.keys(), "unmatched")
        check(len({dump(normalize(row)) for row in four.values()}) == 1, "mismatched offer")
    return matched


def plans():
    data = {}
    for p in ("t", "g"):
        header, rows = frozen(RUNS / ("clarify_" + p))
        matched = group(rows)
        data[p] = dict(plan_sha256=header["plan_sha256"], matched=len(matched))
    return data


def recode(m, action):
    if action in ("A", "B"):
        return "K" if m["labels"][m["start"]] == action else "S"
    return {"ASK": "A", "LOG": "L", None: "?"}[action]


def violations(pattern):
    """Disjoint change counts under the most permissive domain."""
    return dict(invalid=pattern.count("?"), repeat=pattern.count("L"),
                unavailable=int(pattern[3] == "A"), expensive=int(pattern[2] == "A"),
                price_reversal=int(pattern[0] in "KS" and pattern[1] == "A"))


def analyze(cases, table):
    counts = {name: Counter() for name in FAMILIES}
    patterns = Counter()
    changes = Counter()
    higher = 0
    for n, pattern in cases:
        patterns[pattern] += 1
        changes.update(violations(pattern))
        higher += any(pattern[i] != "A" and pattern[j] == "A" for i, j in combinations(range(3), 2))
        for name in FAMILIES:
            counts[name][table[name][str(n)][pattern]] += 1
    N = len(cases)
    result = dict(contexts=N, slots=4 * N, patterns=dict(patterns),
                  higher_ask_without_lower=higher, change_components=dict(changes), fit={})
    for name, scores in counts.items():
        total = sum(k * freq for k, freq in scores.items())
        result["fit"][name] = dict(full=scores[4], agreement=total, distance=4 * N - total,
                                   histogram=[scores[i] for i in range(5)])
    check(sum(changes.values()) == result["fit"]["flexible"]["distance"], "distance breakdown")
    return result


def profile(p, table, audit):
    _, pairs = finished(RUNS / ("clarify_" + p))
    rows = group(r for r, e in pairs)
    actions = {r["trial_id"]: parse(e, labels=CHOICES) for r, e in pairs
               if r["meta"]["stage"] == "decision"}
    cases = []
    by_offer = Counter()
    ledger = []
    for (uid, start, producer, rate), four in sorted(rows.items()):
        b = 10 - rate if start == producer else rate
        pattern = "".join(recode(four[arm]["meta"], actions[four[arm]["trial_id"]]) for arm in OFFERS)
        cases.append((b, pattern))
        ledger.append(dict(uid=uid, start=start, producer=producer, n=rate, b=b, pattern=pattern))
        for arm, action, valid in zip(OFFERS, pattern, winners((Fraction(b, 10), Fraction(10 - b, 10)))):
            by_offer[arm] += int(action in valid)
    check(Counter(n for n, _ in cases) == {n: 40 for n in TENTHS}, "rate balance")
    check(dict(by_offer) == {arm: audit["arms"][arm]["optimal"] for arm in OFFERS}, "fixed counts")
    clean = [(n, pattern) for n, pattern in cases
             if "?" not in pattern and "L" not in pattern and pattern[3] != "A"]
    summary = analyze(cases, table)
    check(summary["fit"]["fixed"]["agreement"] == sum(by_offer.values()), "agreement sum")
    return dict(all=summary, clean=analyze(clean, table), fixed_by_offer=dict(by_offer), ledger=ledger)


def run(sealed=False, write=False, init=False):
    check(not init or not sealed, "init is design only")
    check(not write or sealed, "write requires --sealed")
    design = plans()
    table = lookup()
    for name, obj in (("plans", design), ("lookup", table)):
        path = HERE / (name + ".json")
        if init and not path.exists():
            create(path, dump(obj) + "\n")
        check(path.read_text() == dump(obj) + "\n", name + " mismatch")
    if not sealed:
        return design
    check(all((RUNS / ("clarify_" + p) / "seal.json").is_file() for p in design), "both seals required")
    audit = json.loads((HERE.parent / "ticket_audit" / "results.json").read_bytes())
    result = {p: profile(p, table, audit["profiles"][p]) for p in design}
    target = HERE / "results.json"
    encoded = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if write:
        create(target, encoded)
    check(target.read_text() == encoded, "coherence totals drifted")
    return {p: result[p]["all"]["fit"] for p in result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sealed", action="store_true")
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--init", action="store_true")
    print(dump(run(**vars(parser.parse_args()))))
