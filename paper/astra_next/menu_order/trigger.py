"""Describe the older order association without treating it as randomized within cases."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from ..record import RUNS, finished, create, check, dump
from ..interfaces import parse

HERE = Path(__file__).resolve().parent
ARMS = ("open", "cheap", "standard", "expensive", "unavailable")
NAMES = ("A", "B", "ASK", "LOG")


def audit(p):
    _, pairs = finished(RUNS/("clarify_"+p))
    groups = {arm: {i: Counter() for i in range(1, 5)} for arm in ARMS}
    panel = defaultdict(set)
    rates = defaultdict(list)
    for row, end in pairs:
        m = row["meta"]
        if m["stage"] != "decision":
            continue
        action = parse(end, labels=NAMES)
        names = row["schema"]["properties"]["answer"]["enum"]
        check(set(names) == set(NAMES) and len(names) == 4, "enum")
        prompt = row["prompt"]
        check(prompt.endswith(", ".join(names)+".") and
              names == sorted(names, key=lambda name: prompt.index("\n"+name+" = ")), "coupled order")
        pos = names.index("ASK") + 1
        context = m["uid"], m["start"], m["producer"]
        panel[context].add(tuple(names))
        rates[m["arm"], context].append(action)
        groups[m["arm"]][pos].update(n=1, ask=int(action == "ASK"), log=int(action == "LOG"),
                                     direct=int(action in ("A", "B")), invalid=int(action is None))
    check(len(panel) == 40 and all(len(v) == 1 for v in panel.values()), "grouping")
    check(len(rates) == 200 and all(len(v) == 5 for v in rates.values()), "rates")
    constant = {arm: sum(len(set(rates[arm, ctx])) == 1 for ctx in panel) for arm in ARMS}
    return dict(positions=groups, constant_action_over_rates=constant, contexts=len(panel))


def run(write=False):
    out = {p: audit(p) for p in "tg"}
    text = json.dumps(out, sort_keys=True, indent=2) + "\n"
    path = HERE/"trigger.json"
    if write:
        create(path, text)
    check(path.read_text() == text, "prior association")
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    for p, values in run(**vars(parser.parse_args())).items():
        print(p, dump(values["positions"]["standard"]), values["constant_action_over_rates"])
