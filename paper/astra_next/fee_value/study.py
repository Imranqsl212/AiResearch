"""Post-collection accounting on frozen selectors and reused implementation files."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
import json
from pathlib import Path

from .gate import Menu, STAGES, POLICIES, FACTORS, SCALE, mass
from ..interfaces import parse
from ..record import RUNS, ROOT, check, create, finished, digest
from ..transfer.plan import corpus


HERE = Path(__file__).resolve().parent
OFFERS = ("open", "cheap", "standard", "expensive", "unavailable")
ACTIONS = ("A", "B", "ASK", "LOG")


def choices(p, tickets):
    _, pairs = finished(RUNS / ("clarify_" + p))
    switches = {(t["uid"], t["start"]): t for t in tickets if t["start"] != t["goal"]}
    check(len(switches) == 20, "switch tickets")
    verified = set()
    for row, end in pairs:
        m = row["meta"]
        start = m["start"]
        t = switches[m["uid"], start]
        if m["stage"] != "decision":
            if m["confirmation"] != start:
                check(t["trial_id"] == row["trial_id"], "wrong ticket")
                verified.add(t["trial_id"])
            continue
        act = parse(end, labels=ACTIONS)
        action = {"ASK": "A", "LOG": "L", None: "?",
                  m["labels"][start]: "K", m["labels"][1-start]: "S"}[act]
        n = m["n"] if m["producer"] != start else 10 - m["n"]
        menu = Menu(action, F(n, 10), F(m["availability"], 10), F(m["price"], 100))
        target = t["guarded"]
        effects = (int(target == 1-start), int(target != start))
        yield m["uid"], start, m["arm"], menu, effects
    check(len(verified) == 20, "unmatched tickets")


def consistency(total, panel, stage):
    observed = total["results"]["observed"]
    given = panel[stage]["observed"]
    check(observed["changed"] == observed["saved"] == 0, "observed data")
    for key in FACTORS:
        source = "price" if key == "fee" else key
        check(observed[key] == given[source] * (SCALE // 100), "original total " + key)
    check(observed["orders"] == total["results"]["matched"]["orders"], "match")
    check(observed["orders"] == total["results"]["selective"]["orders"], "selective match")


def merge(rows):
    check(len(rows) > 0, "empty group")
    out = {tag: Counter() for tag in POLICIES}
    for _, _, values in rows:
        for tag, metrics in values.items():
            out[tag].update({k: mass(v) if k != "changed" else int(v) for k, v in metrics.items()})
    return dict(n=len(rows), actions=dict(Counter(r[1] for r in rows)),
                results={k: dict(v) for k, v in out.items()})


def score(rows, official, owners, stage):
    total = merge(rows)
    check(total["n"] == 200 and len({r[0] for r in rows}) == 10, "offer coverage")
    consistency(total, official, stage)
    by_project = {u: merge([r for r in rows if r[0] == u]) for u in owners}
    check({x["n"] for x in by_project.values()} == {20}, "project size")
    savings = {}
    for tag in POLICIES[1:]:
        # Aggregate changes in points per decision. Leave out one owner at a time.
        def mean(items):
            return F(100 * sum(g["results"][tag]["saved"] for g in items),
                     SCALE * sum(g["n"] for g in items))
        all_owners = sorted(set(owners.values()))
        equal = sum(mean([g for u, g in by_project.items() if owners[u] == o])
                    for o in all_owners) / len(all_owners)
        delete = {o: mean([g for u, g in by_project.items() if owners[u] != o]) for o in all_owners}
        savings[tag] = dict(all=str(mean([total])), equal_owner=str(equal),
                            omit_owner={k: str(v) for k, v in delete.items()})
    return dict(**total, by_project=by_project, points_saved=savings)


def profile(p, audit, owners):
    groups = defaultdict(list)
    for u, _, arm, menu, effects in choices(p, audit["tickets"]):
        for stage in STAGES:
            rates = (1, 1) if stage == "selection" else effects
            groups[arm, stage].append((u, menu.choice, menu.compare(*rates)))
    return {arm: {stage: score(groups[arm, stage], audit["arms"][arm], owners, stage)
                  for stage in STAGES} for arm in OFFERS}


def run(write=False):
    raw = (ROOT / "ticket_audit" / "results.json").read_bytes()
    audit = json.loads(raw)
    owners = {u: info["repository"].split("/")[0].lower() for u, (_, info) in corpus().items()}
    check(len(set(owners.values())) == 9 and audit["discrepancies"] == 0, "inputs")
    results = dict(scale=SCALE, owners=owners, ticket_audit_sha256=digest(raw),
                   profiles={p: profile(p, audit["profiles"][p], owners) for p in "tg"})
    text = json.dumps(results, indent=2, sort_keys=True) + "\n"
    target = HERE / "results.json"
    if write:
        create(target, text)
    check(target.read_text() == text, "fee report drift")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    report = run(**vars(parser.parse_args()))
    for name, data in report["profiles"].items():
        for arm, pair in data.items():
            print(name, arm, {k: [pair[stage]["points_saved"][k]["all"] for stage in STAGES]
                              for k in POLICIES[1:]})
