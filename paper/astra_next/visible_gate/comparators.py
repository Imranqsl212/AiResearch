"""Use the same replies and change either the decision or the probe requirement."""
import argparse
from collections import Counter
import json

from ..record import create, check
from .study import records, REPORT, cell, score, plan, EDITS

SAVE = REPORT.with_name("comparators.json")
PROBES = {
    "parsed": {"error", "same", "third", "plausible"},
    "returned": {"same", "third", "plausible"},
    "different": {"third", "plausible"},
    "contrast": {"plausible"},
}


def decide(seek, displayed, category, strategy, test):
    """Use the single public probe category and direction only."""
    action = dict(keep=False, follow=not displayed, oppose=displayed,
                  always=True, informed=seek)[strategy]
    return action, action and category in PROBES[test]


def outcomes(rows, strategy, test):
    delivered = []
    for r in rows:
        seek, send = decide(r["seek"], r["displayed"], r["category"], strategy, test)
        delivered.append(dict(r, seek=seek, ship=send,
                              primary=r["offered"] if send else r["current"],
                              extended=r["extended"] if send else r["current"]))
    return cell(delivered)


def compare(group):
    probes = {k: outcomes(group, "informed", k) for k in PROBES}
    strategies = {k: outcomes(group, k, "contrast")
                  for k in ("keep", "follow", "oppose", "always", "informed")}
    check(probes["contrast"] == strategies["informed"], "router disagreement")
    for method in (probes, strategies):
        for c in method.values():
            check(c["p"] == c["p9"] and c["r"] == c["r9"] and c["other"] == c["other9"],
                  "ninth changed a decision outcome")
    for k in ("p", "r", "other", "ship"):
        # Follow and oppose partition the assignments. Their sum must equal
        # accepting every proposal plus always retaining the current file.
        check(strategies["follow"][k] + strategies["oppose"][k] ==
              strategies["always"][k] + strategies["keep"][k], "complement")
    return dict(probes=probes, strategies=strategies,
                sought=dict(Counter(r["category"] for r in group if r["seek"])))


def calculate():
    probes = []
    base = list(records(probes))
    totals = json.loads(REPORT.read_bytes())["totals"]
    check(len(base) == 3360 and len(probes) == 1120, "probe assignments")
    table = {}
    for k in plan.PROFILES_USED:
        table[k] = {}
        for e in EDITS:
            group = score.select(probes, profile=k, edit=e)
            table[k][e] = {}
            for v in score.CONDITIONS:
                d = compare(score.select(group, view=v))
                for test, gate in (("parsed", "blind"), ("contrast", "contrast")):
                    check(d["probes"][test] == totals[k][v][e][gate], "different delivery")
                table[k][e][v] = d
    return table


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    table = calculate()
    data = json.dumps(table, indent=2, sort_keys=True) + "\n"
    if args.write:
        create(SAVE, data)
    check(SAVE.read_text() == data, "changed comparison")
    for profile, methods in table.items():
        for method, views in methods.items():
            for v, d in views.items():
                print(profile, method, v, d["sought"],
                      [c["p"] + c["r"] for c in d["strategies"].values()],
                      [c["p"] + c["r"] for c in d["probes"].values()])
