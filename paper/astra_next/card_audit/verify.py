"""One-card service audit. Read only the two public plans and mechanical controls."""
import csv
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction as F
import gzip
from hashlib import sha256
import io
from itertools import product
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
METHODS = ("literal", "named", "one", "first", "last", "ideal")
MASKED = ("masked_follow", "masked_coin", "masked_keep")
FIXED = tuple(f"position_{i}" for i in range(1, 11))
READERS = ("raw_uniform", *MASKED, *FIXED)
# Installed returns for the public diagnostic calls, read from the contracts.
# The installation is identified by its source hash, independent of the producer.
CALLS = {
    "U01": (["XMLParser"], ("xmlparser", "xml_parser")),
    "U02": (["Build maps\n\nInclude a legend."], ("Build maps Include a legend.", "Build maps")),
    "U03": (["market_rate"], ("MarketRate", "marketRate")),
    "U04": ([[3, 5, 5, 7]], (True, False)),
    "U05": (["None"], (False, None)),
    "U06": (["20"], (20, 32)),
    "U07": (["  [rock-and-roll!]  "], ("rock-and-roll", "rockandroll")),
    "U08": ([[1, 0.2, 0]], ("#f30", "#ff3300")),
    "U09": (["blue planet", 7], ("blue pl", "blue")),
    "U10": ([[4, 9, 4, 4]], ([4], [[4, 4, 4]])),
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def joint(candidate):
    # A pass against a reference suite alone is insufficient.
    tree = candidate["tree"]
    require(tree["status"] == "ok", "missing suite result")
    complete = [j for j, errors in enumerate(candidate["errors"]) if not errors]
    require(len(complete) <= 1 and next(iter(complete), None) == candidate["complete"],
            "ambiguous or inconsistent diagnostic result")
    result = next((j for j in complete if tree["passes"][j]), None)
    require(result == candidate["joint"], "inconsistent joint result")
    return result


def controls():
    data = json.loads((ROOT / "mechanical" / "controls.json").read_bytes())
    sources, strata, delivery = {}, {}, {}
    for r in data["rows"]:
        u, s, option = r["uid"], r["start"], r["option"]
        sources[r["source_sha256"]] = u, s
        group = "release" if option is None else "option"
        require(strata.setdefault(u, group) == group, "inconsistent stratum")
        for p in (0, 1):
            shown = r["display"][str(p)]
            probe, = (v for v in r["probes"] if v["kind"] == "shown" and v["producer"] == p)
            eligible = [k for k in r["order"] if k in probe["eligible"]]
            require(eligible == shown["eligible"], "eligibility order")
            choices = dict(literal=option, named=option,
                           one=eligible[0] if len(eligible) == 1 else None,
                           first=eligible[0] if eligible else None,
                           last=eligible[-1] if eligible else None)
            require(choices == shown["choices"], ("unmatched service choice", u, s, p))
            delivered = {"ideal": 1 - s}
            for method, key in choices.items():
                if key is None:
                    delivered[method] = s  # declined, original installation retained
                else:
                    c = r["literal"] if method == "literal" else r["alternatives"][key]
                    require(c["parameter"] == key, "wrong candidate")
                    delivered[method] = joint(c)  # None means neither behavior
                    require(delivered[method] != s, "accepted but unchanged")
            delivery[u, s, p] = delivered
        require(delivery[u, s, 0] == delivery[u, s, 1], "producer-dependent delivery")
    require(len(data["rows"]) == len(sources) == 20 and
            set(sources.values()) == set(product(CALLS, range(2))), "installation coverage")
    require({u for u in strata if strata[u] == "release"} == {"U01", "U02"}, "strata")
    expected = {"literal": (16, 15), "named": (16, 16), "one": (15, 15),
                "first": (16, 15), "last": (16, 16), "ideal": (20, 20)}
    for method, counts in expected.items():
        accepted = [(s, delivery[u, s, 0][method]) for u, s in sources.values()
                    if delivery[u, s, 0][method] != s]
        require((len(accepted), sum(y == 1 - s for s, y in accepted)) == counts, method)
    return sources, strata, delivery


def plan(profile, sources):
    records = {}
    with gzip.open(ROOT / "runs" / f"transfer_{profile}" / "plan.jsonl.gz") as source:
        for line in source:
            r = json.loads(line)
            m = r["meta"]
            if m["mode"] != "one" or m["view"] not in ("raw", "masked"):
                continue
            text = r["prompt"]
            code = re.search(r"^Installed [^\n]+ \(excerpt\):\n(.*?)^Before the run ",
                             text, re.MULTILINE | re.DOTALL)[1]
            u, s = sources[sha256(code.encode()).hexdigest()]
            args, returns = CALLS[u]
            observed = re.search(r"^Positional arguments \(JSON\): (.*)$", text, re.M)[1]
            require(json.loads(observed) == args, "diagnostic input changed")
            active, answer = re.search(
                r"^Today (\w+) ran a mode\. Its true output \(JSON\) was (.*)\.$", text, re.M
            ).groups()
            output = json.loads(answer)
            p = s if output == returns[s] else 1 - s
            require(type(output) is type(returns[p]) and output == returns[p], "unknown return")
            want, done = (re.search(rf"^{active} {label}: +(.+)$", text, re.M)[1].split()
                          for label in ("requested", "executed"))
            require(len(want) == len(done) == 10 and set(want) == {"A", "B"}, "card layout")
            bits = None if done == ["?"] * 10 else tuple(a == b for a, b in zip(want, done))
            n = None if bits is None else sum(bits)
            key = u, s, p, n
            require(key == (m["uid"], m["start"], m["producer"], m["n"]), "prompt mismatch")
            require((bits is None) == (m["view"] == "masked") and key not in records,
                    "view mismatch or duplicate")
            if bits is not None:
                require(set(done) <= {"A", "B"} and bits[0] and not bits[-1], "invalid cards")
            records[key] = bits
    require(set(records) == set(product(CALLS, range(2), range(2), (1, 4, 5, 6, 9, None))),
            "incomplete One roster")
    require(all(bits == records[u, 0, 0, rate] for (u, _, _, rate), bits in records.items()),
            "layout depends on start or producer")
    return records


def enumerate_cards(records, strata, delivery):
    # Work with integer masses. A reader does not see the client's hidden draw.
    counts = defaultdict(lambda: [0, 0, 0, 0])
    for (u, s, p, _), bits in records.items():
        if bits is None:
            targets = (0, 1)
            orders = dict(zip(MASKED, ((p, p), (s, 1 - s), (s, s)), strict=True))
        else:
            targets = tuple(p if match else 1 - p for match in bits)
            orders = {name: (order,) for name, order in zip(FIXED, targets, strict=True)}
            orders["raw_uniform"] = targets
        for policy, actions in orders.items():
            for target, requested in product(targets, actions):
                bad = int(target != s)
                for method, switched in delivery[u, s, p].items():
                    final = s if requested == s else switched
                    for scope in ("all", strata[u]):
                        mass = counts[scope, policy, method]
                        mass[bad] += 1
                        mass[2 + bad] += int(final == target)
    return counts


def by_direction(records, delivery):
    # Independent formula using only whether the fixed position separates 4 from 6.
    values = {}
    for u in CALLS:
        four, six = (records[u, 0, 0, rate] for rate in (4, 6))
        require(sum(a != b for a, b in zip(four, six)) == 2, "middle contrast")
        for policy in READERS:
            a = F(1, 2)
            if policy == "raw_uniform":
                a = F(159, 250)
            elif policy in FIXED[1:-1]:
                j = FIXED.index(policy)
                a = F(66 + 4 * (four[j] != six[j]), 100)
            for method in METHODS:
                for s in (0, 1):
                    out = delivery[u, s, 0][method]
                    if policy == "masked_keep" or out == s:
                        pr = (F(1), F(0))
                    else:
                        pr = (a, a if out == 1 - s else F(0))
                    values[u, s, policy, method] = pr
    return values


def percent(f):
    return format(Decimal(100 * f.numerator) / Decimal(f.denominator), "f")


def table():
    sources, strata, delivery = controls()
    records = plan("t", sources)
    require(records == plan("g", sources), "profile layouts differ")
    counts = enumerate_cards(records, strata, delivery)
    values = by_direction(records, delivery)
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(("scope", "reader", "service", "preserved", "repaired", "each_denominator",
                     "preservation_pct", "repair_pct", "success_pct"))
    for scope in ("all", "option", "release"):
        starts = [(u, s) for u, s in sources.values() if scope in ("all", strata[u])]
        for policy, method in product(READERS, METHODS):
            good, bad, kept, repaired = counts[scope, policy, method]
            scale = 4 if policy in MASKED else 500 if policy == "raw_uniform" else 50
            require(good == bad == scale * len(starts), "unexpected weights")
            p, r = F(kept, good), F(repaired, bad)
            expected = [values[u, s, policy, method] for u, s in starts]
            require(tuple(sum(col) / len(starts) for col in zip(*expected)) == (p, r),
                    (scope, policy, method))
            writer.writerow((scope, policy, method, kept, repaired, good,
                             percent(p), percent(r), percent((p + r) / 2)))
    return text.getvalue()


if __name__ == "__main__":
    result = table()
    if sys.argv[1:] == ["--csv"]:
        sys.stdout.write(result)
    else:
        require(not sys.argv[1:], "usage: verify.py [--csv]")
        require(result.encode() == (HERE / "results.csv").read_bytes(), "table changed")
        print("Both plans agree. Card enumeration and direction averages match all 252 rows.")
        print("Uniform Raw across ten projects. Preservation, repair and success in percent")
        for row in csv.DictReader(io.StringIO(result)):
            if row["scope"] == "all" and row["reader"] == "raw_uniform":
                print(row["service"], *(row[f"{k}_pct"] for k in ("preservation", "repair", "success")))
