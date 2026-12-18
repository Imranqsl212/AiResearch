"""Descriptive diagnostics for the archived opposite-request pairs."""
from collections import Counter
from itertools import combinations, product

from .archive import EMPTY, INVALID, PARTIAL, SIDS, check, plan, read
from .pairs import ARMS, panel, reconcile, summarize, value

LABELS = ("pickrelease_t", "pickrelease_m")
NAMES = {"release_t": "strict_t", "release_m": "strict_m", "pickrelease_t": "structured_t",
         "pickrelease_m": "structured_m", "release_t_read": "recovered_t",
         "release_m_read": "recovered_m"}


def all_reports(waves):
    tables = {key: panel(blocks) for key, blocks in waves.items()}
    for name in ("release_t", "release_m"):
        tables[name + "_read"] = panel(waves[name], secondary=True)
    reconcile(tables)
    return tables


def rejected_as(reply):
    if reply.value != INVALID:
        return "matched"
    if plan.scalar(reply.raw) is not None:
        return "other_scalar"
    if reply.raw.strip() in ("A", "B"):
        return "letter"
    if reply.raw.strip().startswith("```"):
        return "fence_start"
    return "other_form"


def rejections(waves):
    """Count mutually exclusive surface categories before applying the secondary reader."""
    out = {}
    for series, blocks in waves.items():
        if series in LABELS:
            continue
        groups = {}
        for task, arms in {**ARMS, "mask": ("mask",)}.items():
            cells = {}
            replies = [r for b in blocks.values() for (_, arm), r in b.answers.items() if arm in arms]
            for r in replies:
                item = cells.setdefault(rejected_as(r), Counter(n=0, recovered=0, length=0))
                item["n"] += 1
                item["recovered"] += r.value == INVALID and r.recovered != INVALID
                item["length"] += r.end == "length"
            check(sum(c["n"] for c in cells.values()) == len(arms)*2*len(blocks), "reply partition")
            groups[task] = cells
        out[series] = groups
    return out


def check_cards(block):
    c = block.cards
    check(c["keep"] == c["change"] and c["mask"] == "?"*10, "control deck")
    counts = {"low": 1, "keep": 5, "high": 9}
    for key, amount in counts.items():
        check(len(c[key]) == 10 and c[key].count("H") == amount and c[key].count("F") == 10-amount,
              "card composition")
    for low, neutral, high in zip(*(c[a] for a in counts), strict=True):
        check((low == "H") <= (neutral == "H") <= (high == "H"), "non-nested cards")


def majority(decks, positions):
    return {arm: sum(2*sum(b.cards[arm][j] == ("H" if arm == "high" else "F")
                             for j in positions) > len(positions) for b in decks)
            for arm in ("high", "low")}


def shortcuts(blocks):
    decks = list(blocks.values())
    for b in decks:
        check_cards(b)
    out = {}
    for size in (1, 3):
        both = []
        for positions in combinations(range(10), size):
            per_arm = majority(decks, positions)
            two = 0
            for b in decks:
                if (sum(b.cards["high"][j] == "H" for j in positions) > size//2 and
                        sum(b.cards["low"][j] == "F" for j in positions) > size//2):
                    two += 1
            both.append(two)
            if positions == tuple(range(size)):
                initial = dict(per_arm, both=two)
        out[str(size)] = dict(first=initial, subsets=len(both), both_range=[min(both), max(both)])
    check(read("binding/diagnostics.json")["shortcuts"] == out, "shallow rules")
    return out


def endpoints(rows):
    """Show how a noncompensatory endpoint relates to simpler units."""
    d = summarize(rows, "direct")
    n = d["projects"]
    keep, change = d["first"], d["second"]
    lower = max(0, n - (4*n - keep - change))
    upper = min(keep, change) // 2
    check(lower <= d["passed"] <= upper, "marginal bound")
    return [lower, upper]


def blocks_from_totals(info):
    n, both = info["projects"], info["both"]
    minimum, maximum = max(0, both - n), both // 2
    count = info["passed"]
    check(minimum <= count <= maximum and 2*count + info["both_once"] == both,
          "partition into project pairs")
    return dict(complete=count, at_least_one=both-count, from_pairs=[minimum, maximum])


def by_start(blocks, rows):
    out = {}
    for i, label in enumerate(("old_to_new", "new_to_old")):
        subset = [rows[uid]["direct"] for uid, b in blocks.items() if b.start == i]
        out[label] = dict(orders=2*len(subset), keep=sum(r["first"] for r in subset),
                          change=sum(r["second"] for r in subset))
    return out


def weighted(block, secondary=False):
    """Count agreement by ticket type in tenths, including two uses of one mask."""
    mass = Counter()
    for flip, arm in product((0, 1), ARMS["evidence"]):
        target = block.target(arm)
        for view in (arm, "mask"):
            pick = value(block.answers[flip, view], secondary)
            for y in (0, 1):
                label = "preserve" if y == block.start else "repair"
                prefix = "masked" if view == "mask" else "raw"
                mass[prefix + "_" + label] += int(pick == y) * (9 if target == y else 1)
    check(all(0 <= amount <= 20 for amount in mass.values()), "hidden mass")
    return mass


def audit_rows(rows, series, reference):
    for uid, row in rows.items():
        old = reference[uid]
        d, e = row["direct"], row["evidence"]
        check((d["passed"], d["first"], d["second"], d["both"], d["exact"], e["both"], e["passed"]) ==
              tuple(old[key] for key in ("all_four", "keep", "change", "both", "collision",
                                         "optimal", "reversal")), "historical disagreement " + series)
        votes = row["weighted"]
        check(all(votes[key] == old[key] for key in votes), "conditional mass")
        check(4 - d["valid"] == old["direct_invalid"] and
              10 - d["valid"] - e["valid"] - e["mask_valid"] == old["invalid"], "unusable")


def profiles(waves, tables):
    previous = read("binding_sensitivity/results.json")
    out = {}
    for series, name in NAMES.items():
        blocks = waves[series.removesuffix("_read")]
        rows = tables[series]["rows"]
        scaled = Counter()
        detailed = {}
        for uid, block in blocks.items():
            votes = weighted(block, series.endswith("_read"))
            scaled.update(votes)
            detailed[uid] = dict(rows[uid], weighted=votes)
        audit_rows(detailed, series, previous["rows"][name])
        overall = tables[series]["all"]
        sides = by_start(blocks, rows)
        check(sides == previous["subsets"]["all"]["profiles"][name]["directions"], "release directions")
        marginal = endpoints([r["direct"] for r in rows.values()])
        invalid = 10*len(rows) - sum(
            r["direct"]["valid"] + r["evidence"]["valid"] + r["evidence"]["mask_valid"]
            for r in rows.values())
        check(scaled["raw_preserve"] + scaled["raw_repair"] == overall["evidence"]["raw_mass"],
              "score numerator")
        out[series] = dict(weighted=dict(scaled), by_start=sides, invalid=invalid, from_margins=marginal,
                           projects={task: blocks_from_totals(total) for task, total in overall.items()})
    return out

def missingness(tables):
    """Extreme completions. One unfinished start cannot contribute a response."""
    out = {}
    for wave in (PARTIAL, EMPTY):
        ledger = tables.get(wave, {}).get("all", {})
        direct = Counter(ledger.get("direct", {}))
        evidence = Counter(ledger.get("evidence", {}))
        missing = 60 - direct["projects"]
        cap = min(direct["first"], direct["second"]) + 2*missing
        out[wave] = dict(completed=60-missing, missing=missing,
                         keep=[direct["first"], direct["first"]+2*missing],
                         change=[direct["second"], direct["second"]+2*missing],
                         direct=[direct["passed"], direct["passed"]+missing],
                         evidence=[evidence["passed"], evidence["passed"]+missing],
                         gate_possible=cap >= 90)
    return out


def split(frame, blocks):
    """All restrictions apply to the original frame. Selection on success is separate."""
    order = sorted(blocks, key=lambda uid: min(r.position for r in blocks[uid].answers.values()))
    second = set(order[30:])
    filters = {
        "all": lambda c, b: True,
        "no_overlap": lambda c, b: not c["overlap"],
        "same_layout": lambda c, b: c["same_shape"],
        "singletons": lambda c, b: c["unique_owner"],
        "combined": lambda c, b: c["combined"],
        "matched_tree": lambda c, b: c["matched_tree"],
        "reads_both": lambda c, b: c["read_both"],
        "without_none": lambda c, b: all(c[s]["default"] != "None" for s in SIDS),
        "old_base": lambda c, b: b.start == 0,
        "new_base": lambda c, b: b.start == 1,
        "display_base": lambda c, b: b.start == b.shown,
        "display_other": lambda c, b: b.start != b.shown,
        "first_half": lambda c, b: b.case not in second,
        "second_half": lambda c, b: b.case in second,
    }
    return {k: [uid for uid, c in frame.items() if f(c, blocks[uid])] for k, f in filters.items()}


def compact(reports, ids):
    direct, evidence = [summarize([reports["rows"][i][task] for i in ids], task) for task in ARMS]
    return dict(n=len(ids), direct=direct["passed"], keep=direct["first"], change=direct["second"],
                direct_pairs=direct["both"], direct_ceiling=direct["no_collision"],
                evidence=evidence["passed"], correct=evidence["both"], reversed=evidence["opposite"],
                same=evidence["same"], invalid=evidence["invalid"], exact=evidence["exact"],
                hits=evidence["hits"], ceiling=evidence["no_collision"],
                expected=evidence["raw_mass_pp"], delta=evidence["difference_pp"])


def subsets(frame, waves, tables):
    previous = read("binding_sensitivity/results.json")["subsets"]
    out = {}
    for label, ids in split(frame, waves[LABELS[0]]).items():
        views = {}
        for series, name in NAMES.items():
            result = compact(tables[series], ids)
            views[series] = result
            if label in previous:
                known = previous[label]
                ref = known["profiles"][name]
                check(known["projects"] == ids and result["n"] == known["n"], "membership")
                counts = ref["counts"]
                check((result["direct"], result["evidence"], result["keep"], result["change"]) ==
                      (counts["all_four"], counts["reversal"], counts["keep"], counts["change"]),
                      "restriction totals")
                check(round(result["delta"], 4) == ref["gain_pp"], "restriction score")
        out[label] = dict(ids=ids, series=views)
    return out


def status(a, b):
    return {(1, 1): "both", (0, 0): "neither", (1, 0): "gain", (0, 1): "loss"}[a, b]


def transitions(tables):
    references = read("binding_sensitivity/results.json")["subsets"]["all"]["contrasts"]
    rows = {}
    for model in ("t", "m"):
        letter, literal = "pickrelease_" + model, "release_" + model
        for a, b in ((letter, literal), (letter, literal + "_read"), (literal + "_read", literal)):
            outcome = {}
            for task in ARMS:
                parts = {key: Counter(gain=0, loss=0, both=0, neither=0)
                         for key in ("all", "all_usable", "some_unusable")}
                for uid, first in tables[a]["rows"].items():
                    second = tables[b]["rows"][uid]
                    k = status(first[task]["passed"], second[task]["passed"])
                    label = "all_usable" if second[task]["valid"] == 4 else "some_unusable"
                    parts["all"][k] += 1
                    parts[label][k] += 1
                prior = references[NAMES[a] + "-minus-" + NAMES[b]]
                ref = prior["all_four" if task == "direct" else "reversal"]
                check(all(n == ref[k] for k, n in parts["all"].items()), "transition counts")
                outcome[task] = {kind: dict(row) for kind, row in parts.items()}
            rows[a + "_vs_" + b] = outcome
    return rows
