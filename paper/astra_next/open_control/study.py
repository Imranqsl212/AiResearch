"""Offline delivery with a whole open file, or after a saved path decision."""
import argparse
from collections import Counter
import gzip
import json

from ..module_scope.context import ELIGIBLE
from ..transfer.checks import corpus, excerpt, source_index
from ..record import ROOT, check, create, digest, dump
from .probes import HERE, orders, verify
from .public import changes, decide, offer

REPORT = HERE / "results.json"
METHODS = ("recorded", "unique", "first", "last", "named", "perfect")
ROUTES = ("open", "asc", "desc")


def assessment(uid, s, task, controls):
    """Bind every candidate for the correct entry to the earlier evaluated bytes."""
    known = corpus()[uid][0]["entry"]
    row = controls[uid, s]
    result = {}
    for e in changes(task):
        if e.original.name != known:
            continue
        grade = row["alternatives"][e.parameter]
        fragment = excerpt(uid, s, e.replacement)
        check(fragment is not None and digest(fragment) == grade["sha256"] and
              digest(e.proposed.body) == grade["tree"]["module"] and not grade["pinned"],
              "different change on the recorded tests")
        result[e.parameter] = grade["joint"]
    check(set(result) == set(row["alternatives"]), "wrong literal inventory for entry")
    return result


def delivery(order, routed, method, result, correct, grades):
    """Return validity, delivered behavior before fallback, and reason."""
    s = order["start"]
    if not routed:
        return False, None, "miss"
    if method == "recorded":
        return result["valid"], result["joint"], result["kind"]
    if method == "perfect":
        return True, order["confirmation"], "perfect"
    if order["confirmation"] == s:
        check(result is None, "replacement on preservation order")
        return True, s, "ordered_keep"
    if result is None:
        return True, s, "abstain"
    if result.original.name != correct:
        return False, None, "wrong_entry"
    return True, grades[result.parameter], "changed"


def count(records):
    d = Counter(dict(n=0, valid=0, strict_keep=0, guarded_keep=0, repair=0, invalid=0))
    for r in records:
        change = r["change"]
        strict = r["valid"] and r["achieved"]
        keep = not change
        d.update(dict(n=1, valid=int(r["valid"]), invalid=int(not r["valid"]),
                      strict_keep=int(keep and strict), guarded_keep=int(keep and (strict or not r["valid"])),
                      repair=int(change and strict)))
        d[r["reason"] + ("_fault" if change else "_preserve")] += 1
    check(d["n"] in (8, 24) and d["valid"] + d["invalid"] == d["n"] and
          sum(r["change"] for r in records) * 2 == d["n"], "wrong class count")
    return dict(d)


def simulate(ask, extra=None):
    known = json.loads((ROOT / "mechanical/controls.json").read_bytes())["rows"]
    controls = {(x["uid"], x["start"]):x for x in known}
    scope = ROOT / "module_scope"
    grades = json.loads(gzip.decompress((scope / "grades.json.gz").read_bytes()))
    reports = json.loads((scope / "summary.json").read_bytes())["profiles"]
    table = {}
    links = {}
    approaches = METHODS if extra is None else ("filtered",)
    for k in ("t", "g"):
        group = {x["trial_id"]:x for x in grades[k] if x["view"] == "confirmed"}
        location = reports[k]["location"]["units"]
        for tid, (m, task) in orders(k).items():
            submitted = group.pop(tid)
            uid, s = m["uid"], m["start"]
            entry = corpus()[uid][0]["entry"]
            picks = offer(task, ask)
            audit = assessment(uid, s, task, controls)
            revision = f"{uid}-{source_index(uid,s)}"
            links[tid] = dict(profile=k, uid=uid, start=s, producer=m["producer"],
                              change=task.change, eligible=[c.name for c in picks], decisions={})
            for method in approaches:
                if method == "recorded":
                    answer = submitted
                elif method == "perfect":
                    answer = None
                elif method == "filtered":
                    answer = extra(task, picks)
                else:
                    answer = decide(picks, method, entry if method == "named" else None)
                for path in ROUTES:
                    reached = path == "open" or location[revision][path]["correct"]
                    valid, out, reason = delivery(m, reached, method, answer, entry, audit)
                    if method != "recorded":
                        links[tid]["decisions"].setdefault(path, {})[method] = reason
                    record = dict(uid=uid, change=task.change, reason=reason, valid=valid,
                                  achieved=out == m["confirmation"])
                    table.setdefault((k, path, method), []).append(record)
        check(not group, "unpaired instructions")
    out = {}
    for (k, path, method), data in table.items():
        cell = dict(all=count(data), projects={u:count([r for r in data if r["uid"] == u])
                                               for u in ELIGIBLE})
        if method == "recorded":
            a = reports[k]["results"][path]["confirmed"]
            c = cell["all"]
            check(c["repair"]*10 == a["guarded"]["repaired_mass"] == a["strict"]["repaired_mass"]
                  and c["guarded_keep"]*10 == a["guarded"]["kept_mass"]
                  and c["strict_keep"]*10 == a["strict"]["kept_mass"]
                  and c["valid"] == a["guarded"]["valid"], "recorded editor disagreement")
        out.setdefault(k, {}).setdefault(path, {})[method] = cell
    for method in approaches:
        if method != "recorded":
            check(out["g"]["open"][method] == out["t"]["open"][method], "repeated open service")
    return dict(totals=out, links=links)


def run():
    entries = verify()
    used = set()
    def ask(file, args):
        key = file.key(args)
        used.add(key)
        return entries[key]["result"]
    data = simulate(ask)
    check(used == set(entries), "unused public result")
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    report = run()
    payload = json.dumps(report, sort_keys=True, indent=2) + "\n"
    if args.write:
        create(REPORT, payload)
    check(payload == REPORT.read_text(), "changed module comparison")
    for profile, routes in report["totals"].items():
        for path, methods in routes.items():
            print(profile, path, "fixes", [r["all"]["repair"] for r in methods.values()],
                  "valid", [r["all"]["valid"] for r in methods.values()])
