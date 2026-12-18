"""Audit every caller comparison by a separate lookup on file digests.

This check reads the archived observations as data. It never imports, reruns or
edits the programs under test. It uses the prompt-based recount to obtain the
intended and selected values for each direct trial.
"""
import ast
from collections import Counter, defaultdict
import csv
import json
from itertools import product
from pathlib import Path

from . import recount

BASE = recount.BASE
RESULT = Path(__file__).resolve().parents[1]/"results"
VERSIONS = ("old", "new")
TAGS = {(True, False): "keep_only", (False, True): "switch_only",
        (True, True): "both", (False, False): "neither"}


def require(ok, why):
    if not ok:
        raise ValueError("caller audit "+str(why))


def check(row, **expected):
    for k, value in expected.items():
        if isinstance(value, bool):
            value = int(value)
        require(row[k] == str(value), (row["project"], k, row[k], value))


def indexed(table, *cols):
    with (RESULT/(table+".csv")).open(encoding="utf-8", newline="") as f:
        out = {}
        for r in csv.DictReader(f):
            key = tuple(r[k] for k in cols)
            require(key not in out, ("duplicate", table, key))
            out[key] = r
        return out


def typed(text):
    value = ast.literal_eval(text)
    return [type(value).__name__, repr(value)]


def matrix(name, case, receipt, records):
    """Index by the release and *actual* installed binding, then by input."""
    seen, results, paths = {}, {}, {}
    for i, version in enumerate(VERSIONS):
        for j, choice in enumerate(VERSIONS):
            role = "keep" if i == j else "patched"
            address = receipt[version][role+"_sha256"]
            require(address not in paths, "identical file digests in "+name)
            paths[address] = (i, j)
    require({item["target"] for item in records.values()} == paths.keys(), (name, "source coverage"))
    for filename, rec in records.items():
        i, j = paths[rec["target"]]
        require(filename == VERSIONS[i] + ("_patch" if i != j else ""), (name, filename))
        for event in rec["calls"]:
            c = event["choice"]
            p = event["probe"]
            key = (i, j, p, c)
            require(c in (0, 1, None) and p in (0, 1) and key not in seen, (name, key))
            expected = typed(case[VERSIONS[j if c is None else c]]["default"])
            require(event["seen"] == [expected]*len(event["seen"]), (name, key, "value"))
            seen[key] = len(event["seen"])
            results[key] = json.dumps(event["observation"], sort_keys=True, separators=(",", ":"),
                                      allow_nan=False)
    require(len(seen) == 24, "24 cells per distribution")
    return seen, results


def check_lookups(traces, cases, receipts):
    callers = indexed("callers", "project", "probe", "base")
    cells = indexed("local", "project", "probe", "base")
    groups = indexed("package_directions", "project", "base")
    totals, outcome, recorded = Counter(), Counter(), {}
    for name, raw in traces.items():
        seen, result = matrix(name, cases[name], receipts[name], raw)
        totals.update(calls=len(seen), traced=sum(n > 0 for n in seen.values()),
                      events=sum(seen.values()), multiple=sum(n > 1 for n in seen.values()))
        for i, v in enumerate(VERSIONS):
            targets = {}
            for p in (0, 1):
                key = name, str(p), v
                row, local = callers.pop(key), cells.pop(key)
                counts = [n for (_, _, probe, _), n in seen.items() if p == probe]
                one = [n for (base, _, probe, _), n in seen.items() if p == probe and base == i]
                check(row, entries=sum(n > 0 for n in counts))
                check(local, entries=sum(one), traced=sum(n > 0 for n in one), complete=all(one))
                for j, c in product((i, 1-i), (None, 0, 1)):
                    field = ("keep_" if j == i else "switch_")+("omit" if c is None else VERSIONS[c])
                    check(local, **{field: result[i, j, p, c], field+"_entries": seen[i, j, p, c]})
                keep, new, other = (result[a, b, p, None] for a, b in ((i, i), (i, 1-i), (1-i, 1-i)))
                stable = [result[i, i, p, x] == result[i, 1-i, p, x] for x in (0, 1)]
                own = keep == result[i, i, p, i]
                edit = new == result[i, i, p, 1-i]
                distinct = result[i, i, p, i] != result[i, i, p, 1-i]
                if all(one):
                    ok = all(json.loads(s)[0] == "ok" for (a, _, b, _), s in result.items()
                             if a == i and b == p)
                    check(local, stable=sum(stable), default_agrees=own, transferred_agrees=edit,
                          distinct=keep != new, six_returns=ok)
                    totals.update(all_sides=1, all_stable=sum(stable), all_default_agrees=own,
                                  all_transferred_agrees=edit, all_distinct=keep != new, returns=ok,
                                  returns_distinct=ok and keep != new)
                else:
                    check(local, stable="", default_agrees="", transferred_agrees="", distinct="")
                if not all(counts):
                    check(row, status="incomplete", release_test="", original="", reference="")
                    check(local, cross_release="incomplete")
                    recorded[name, v, p] = ("incomplete", None, None)
                    continue
                success = (keep == other, new == other)
                status = "same" if success[0] else "different"
                if any(json.loads(s)[0] == "error" for s in (keep, other)):
                    status = "exception"
                check(local, cross_release=status)
                check(row, status=status, keep_local=own, switch_local=edit, original=keep,
                      edited=new, reference=other, stable=json.dumps(stable), override_distinct=distinct,
                      omissions_distinct=keep != new, keep_matches=success[0], switch_matches=success[1],
                      release_test=TAGS[success], pass_all=all(stable) and success[1])
                valid = {v: keep == other, v+"_patch": all(stable) and new == other, "invalid": False}
                recorded[name, v, p] = status, valid, TAGS[success]
                if status != "exception":
                    targets[p] = (*success, distinct)
                    outcome[TAGS[success]] += 1
            if targets:
                tests = list(targets.values())
                tag = TAGS[all(t[0] for t in tests), all(t[1] for t in tests)]
                check(groups.pop((name, v)), probes=len(tests), release_test=tag,
                      override_distinct=any(t[2] for t in tests))
                outcome["unit_"+tag] += 1
    require(not callers and not cells and not groups, "extra rows")
    return recorded, totals, outcome


def direct_choices(grade):
    """Map both label assignments to the file a consumer would have selected."""
    out = defaultdict(dict)
    for uid, installed, a, _, arm, target, choice, *_ in grade.values():
        if arm in ("keep", "change"):
            item = out[uid, installed]
            key = arm+str(VERSIONS.index(a))
            require(key not in item and choice in ("old", "new", "X"), key)
            require((target == installed) == (arm == "keep"), "order")
            item[key] = ("invalid" if choice == "X" else
                         installed+("_patch" if choice != installed else ""))
    require(len(out) == 60 and all(len(v) == 4 for v in out.values()), "complete roster")
    return out


def check_decisions(independent, traces, cases, recorded, summary):
    decisions = indexed("selected", "series", "project", "base", "probe")
    suites = indexed("suites", "series", "project", "base")
    for series, data in independent["waves"].items():
        if data["received"] != data["planned"]:
            continue
        counts = Counter()
        choices = direct_choices(data["grades"])
        for (uid, v), files in choices.items():
            name = cases[uid]
            keep = files["keep0"] == files["keep1"] == v
            change = files["change0"] == files["change1"] == v+"_patch"
            four = keep and change
            if name not in traces:
                counts.update(outside=1, outside_direct=four)
                continue
            group = suites.pop((series, name, v))
            direct = dict(case=uid, both_change=change, both_keep=keep, all_direct=four)
            check(group, **direct)
            probes = []
            for p in (0, 1):
                row = decisions.pop((series, name, v, str(p)))
                status, valid, tag = recorded[name, v, p]
                check(row, **direct, **files, status=status)
                if status == "incomplete":
                    check(row, release_test="", both_match="", witnessed="")
                    continue
                match = valid[files["change0"]] and valid[files["change1"]]
                witnessed = four and tag == "switch_only"
                check(row, release_test=tag, both_match=match, intended_match=change and match,
                      all_direct_match=four and match, witnessed=witnessed)
                if status != "exception":
                    probes.append((match, valid[v], valid[v+"_patch"]))
                    counts.update(both_change=change, both_keep=keep, all_direct=four,
                                  both_match=match, intended_match=change and match,
                                  all_direct_match=four and match, witnessed=witnessed,
                                  possible=tag == "switch_only", returning_inputs=1)
            check(group, returning=len(probes), omitted=2-len(probes))
            if not probes:
                check(group, release_test="", both_match="", witnessed="")
                counts.update(outside=1, outside_direct=four)
                continue
            passed, kept, edited = map(all, zip(*probes))
            tag = TAGS[kept, edited]
            check(group, release_test=tag, both_match=passed, all_direct_match=four and passed,
                  witnessed=four and tag == "switch_only")
            counts.update(packages=1, packages_both_change=change, packages_both_keep=keep,
                          packages_all_direct=four, packages_both_match=passed,
                          packages_intended_match=change and passed,
                          packages_all_direct_match=four and passed,
                          packages_witnessed=four and tag == "switch_only",
                          packages_possible=tag == "switch_only")
        require(all(summary[series][k] == v for k, v in counts.items()), (series, "joined totals"))
    require(not decisions and not suites, "unexplained joins")


def verify():
    cases = json.loads((BASE/"release_expansion/cases.json").read_bytes())
    receipts = json.loads((BASE/"source_patch/receipts.json").read_bytes())
    traces = json.loads((BASE/"runtime_pairs/calls.json").read_bytes())["records"]
    records, counts, categories = check_lookups(traces, {c["project"]: c for c in cases}, receipts)
    data = json.loads((RESULT/"summary.json").read_bytes())
    for expected, key in ((counts, "local_totals"), (categories, "outcomes")):
        for k, n in expected.items():
            require(data["callers"][key][k] == n, k)
    check_decisions(recount.collect(), traces, {c["id"]: c["project"] for c in cases},
                    records, data["joined"])
    print("Verified", len(traces), "packages,", counts["calls"], "cells,",
          counts["events"], "traced entries and all caller joins.")


if __name__ == "__main__":
    verify()
