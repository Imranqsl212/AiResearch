"""Audit every fallback result from prompt-derived targets and observed correctness bits."""
from collections import Counter, defaultdict
import csv
from itertools import product
from pathlib import Path
import json

from . import recount

OUT = Path(__file__).resolve().parents[1]/"results"


def recount_site(rows, rule):
    tallies = Counter()
    errors = set()
    wins = set()
    for (_, base, menu, display, arm, target, guess) in rows:
        missing = guess == recount.INVALID
        if arm == "mask":
            tallies["mask_filled"] += missing
            continue
        assert (base == target) == (arm == "keep") or arm in ("high", "low")
        assert (display == target) == (arm == "high") or arm in ("keep", "change")
        favorable = {"keep":base == target, "switch":base != target,
                     "display":display == target}[rule]
        tallies[arm+"_filled"] += missing
        tallies[arm+"_rescued"] += missing and favorable
        if guess == target or (missing and favorable):
            wins.add((menu,arm))
        else:
            errors.add((menu,arm))
    assert not wins & errors and len(wins | errors) == 8
    for task, arms in (("direct",("keep","change")), ("evidence",("high","low"))):
        menus_wrong = {menu for menu,arm in errors if arm in arms}
        for arm in arms:
            tallies[arm] = 2-sum(tag == arm for _,tag in errors)
        tallies[task+"_hits"] = sum(tallies[arm] for arm in arms)
        tallies[task+"_pairs"] = 2-len(menus_wrong)
        tallies[task+"_sites"] = int(not menus_wrong)
    tallies["visible_mass"] = 36-8*sum(arm in ("high","low") for _,arm in errors)
    tallies["masked_mass"] = 20
    return dict(tallies)


def main():
    totals = json.loads((OUT/"fallback.json").read_bytes())
    with (OUT/"fallback.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    key = ("series", "rule", "case")
    expected = {tuple(row[k] for k in key):{k:int(x) for k,x in row.items() if k not in key}
                for row in rows}
    assert len(expected) == len(rows) == 882 and len(totals) == 6
    waves = recount.collect()["waves"]
    for wave in ("pickrelease_t", "pickrelease_m"):
        assert all(row[-1] in ("old", "new") for row in waves[wave]["grades"].values())
    for code, secondary in product(("release_c", "release_t", "release_m"), (False, True)):
        blocks = defaultdict(list)
        series = code+("_read" if secondary else "")
        for row in waves[code]["grades"].values():
            decision = row[6+int(secondary)]
            if decision is not None:
                blocks[row[0]].append((*row[:6],decision))
        assert len(blocks) == (27 if code == "release_c" else 60)
        assert all(len(values) == 10 for values in blocks.values())
        rules = totals[series]
        assert set(rules) == {"keep", "display", "switch"}
        for rule, full in rules.items():
            aggregate = Counter()
            for uid, values in blocks.items():
                t = recount_site(values, rule)
                assert expected.pop((series,rule,uid)) == t, (series,rule,uid)
                aggregate.update(t)
            aggregate["sites"] = len(blocks)
            aggregate["gap"] = aggregate["visible_mass"] - aggregate["masked_mass"]
            assert dict(aggregate) == full
    assert not expected
    print("Matched all", len(rows), "site scores and 18 totals against prompt-derived targets.")


if __name__ == "__main__":
    main()
