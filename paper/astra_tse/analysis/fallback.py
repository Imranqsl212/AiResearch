"""Evaluate fixed handling of recorded rejections without issuing a new request."""
from argparse import ArgumentParser
from collections import Counter
from itertools import product

from .archive import EDITION, INVALID, check, load
from .formatting import LITERAL
from .pairs import ARMS, value
from .produce import csv_bytes, json_bytes

OUT = EDITION / "results"
RULES = ("keep", "display", "switch")


def resolve(rule, choice, installed, shown):
    """No order, deck, target, answers to other prompts or scoring information."""
    check(rule in RULES and installed in (0, 1) and shown in (0, 1) and
          choice in (0, 1, INVALID), "policy inputs")
    if choice != INVALID:
        return choice
    return {"keep":installed, "switch":1-installed, "display":shown}[rule]


def score(block, secondary, rule):
    choices = {}
    for key, answer in block.answers.items():
        x = value(answer, secondary)
        choices[key] = (resolve(rule, x, block.start, block.shown), x == INVALID)
    check(len(choices) == 10, "incomplete block")
    stats = Counter()
    for task, arms in ARMS.items():
        for menu, arm in product((0, 1), arms):
            pick, replaced = choices[menu, arm]
            hit = pick == block.target(arm)
            stats[arm] += hit
            stats[arm+"_filled"] += replaced
            stats[arm+"_rescued"] += replaced and hit
            stats[task+"_hits"] += hit
        for menu in (0, 1):
            stats[task+"_pairs"] += all(choices[menu, a][0] == block.target(a) for a in arms)
        stats[task+"_sites"] = int(stats[task+"_pairs"] == 2)
    for menu in (0, 1):
        pick, rejected = choices[menu, "mask"]
        stats["mask_filled"] += rejected
        for arm in ARMS["evidence"]:
            key = block.target(arm)
            stats["visible_mass"] += 9 if choices[menu, arm][0] == key else 1
            stats["masked_mass"] += 9 if pick == key else 1
    check(stats["masked_mass"] == 20 and stats["visible_mass"] == 4+8*stats["evidence_hits"],
          "expected ticket agreement")
    return dict(stats)


def compute(waves):
    details, report = [], {}
    for code, secondary, rule in product(LITERAL, (False, True), RULES):
        series = code+("_read" if secondary else "")
        by_rule = report.setdefault(series, {})
        totals = Counter()
        for cid, block in sorted(waves[code].items()):
            stats = score(block, secondary, rule)
            totals.update(stats)
            details.append(dict(series=series, rule=rule, case=cid, **stats))
        n = len(waves[code])
        totals["sites"] = n
        totals["gap"] = totals["visible_mass"] - totals["masked_mass"]
        check(totals["change_rescued"] == 0 or rule != "keep", "keep cannot repair")
        check(totals["keep_rescued"] == 0 or rule != "switch", "change cannot preserve")
        check(totals["low_rescued"] == 0 or rule != "display", "display cannot win on low")
        by_rule[rule] = dict(totals)
    return report, details


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    report, rows = compute(load()[2])
    for name, raw in (("fallback.json",json_bytes(report)), ("fallback.csv",csv_bytes(rows))):
        path = OUT/name
        if args.write:
            path.write_bytes(raw)
        check(path.read_bytes() == raw, name)
    print("Checked", len(rows), "policy, installation and reader combinations.")


if __name__ == "__main__":
    main()
