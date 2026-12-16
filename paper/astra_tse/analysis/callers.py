"""Join saved responses to source receipts and input-specific observations.

This module never imports a package under test. It distinguishes a choice of a
literal, a change of behavior on one input and similarity to another release.
"""
import ast
from collections import Counter, defaultdict
from hashlib import sha256
import json
import re

from paper.astra_next.source_patch.replay import validate
from .archive import COMPLETE, INVALID, SIDS, SOURCE, check, read

PANEL = ("attrs", "bottle", "click", "falcon", "marshmallow", "msgpack",
         "peewee", "pymysql", "pyyaml", "simplejson", "tqdm", "werkzeug")
FILES = ("old", "old_patch", "new", "new_patch")
RETURNING = ("same", "different")
CALLS = "ec8af579be6c94e4b1efe363c82402292c4cde58f9a4f55d570a9b941f65bda8"
SOURCES = "ff53859a1706530c4484725edb235907c66441d1e64f7893e95d7ae4ccef01f3"


def digest(rel):
    return sha256((SOURCE / rel).read_bytes()).hexdigest()


def inputs():
    check(digest("runtime_pairs/calls.json") == CALLS, "archived calls")
    check(digest("source_patch/receipts.json") == SOURCES, "archived source destinations")
    files = read("source_patch/receipts.json")
    cases = read("release_expansion/cases.json")[:60]
    control = validate(cases, files)
    data = read("runtime_pairs/calls.json")
    check(data["driver"] == digest("runtime_pairs/child.py") and
          data["policy"] == digest("trees/child.py"), "wrong driver or isolation policy")
    check(sorted(data["records"]) == list(PANEL), "incomplete caller panel")
    return {c["project"]: c for c in cases}, files, control, data["records"]


def encode(value):
    # Preserve the distinction between numbers, truth values and empty results.
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))


def verify_calls(case, receipts, files):
    """Check each trace against the installation, edited file and override."""
    check(set(files) == set(FILES), "file coverage")
    options = [ast.literal_eval(case[s]["default"]) for s in SIDS]
    traces = {}
    for file, data in files.items():
        side = file.removesuffix("_patch")
        switched = side != file
        installed = SIDS.index(side) ^ int(switched)
        name = "patched_sha256" if switched else "keep_sha256"
        check(data["target"] == receipts[side][name], "wrong source hash")
        check(re.fullmatch("[a-f0-9]{64}", data["tree"]), "invalid tree hash")
        for r in data["calls"]:
            p, c = r["probe"], r["choice"]
            check(type(p) is int and p in (0, 1) and
                  (c is None or type(c) is int and c in (0, 1)), "unexpected input")
            key = p, file, c
            check(key not in traces, "duplicate call")
            val = options[installed if c is None else c]
            expected = [type(val).__name__, repr(val)]
            check(all(item == expected for item in r["seen"]), "typed argument")
            obs = r["observation"]
            check(obs[0] in ("ok", "error") and (obs[0] == "error" or r["seen"]), "untraced result")
            traces[key] = encode(obs) if r["seen"] else None
        check(len(data["calls"]) == 6, "require six observations per file")
    return traces


def match_class(keep_matches, switch_matches):
    return { (True, False): "keep_only", (False, True): "switch_only",
             (True, True): "both", (False, False): "neither" }[keep_matches, switch_matches]


def classify(traces, probe, name, sid):
    """A repeated input yields one observation for each file and setting."""
    own, other = SIDS[sid], SIDS[1 - sid]
    edited = own + "_patch"
    def obs(file, choice=None):
        return traces[probe, file, choice]
    seen = sum(t is not None for k, t in traces.items() if k[0] == probe)
    row = dict(project=name, probe=probe, base=own, entries=seen)
    if seen != 12:
        return dict(row, status="incomplete")
    keep, changed, target = obs(own), obs(edited), obs(other)
    status = "same" if keep == target else "different"
    if any(json.loads(x)[0] == "error" for x in (keep, target)):
        status = "exception"
    stable = [obs(own, c) == obs(edited, c) for c in (0, 1)]
    return dict(row, status=status, stable=stable, override_distinct=obs(own, 0) != obs(own, 1),
                keep_local=keep == obs(own, sid), switch_local=changed == obs(own, 1 - sid),
                keep_matches=keep == target, switch_matches=changed == target,
                omissions_distinct=keep != changed,
                pass_all=all(stable) and changed == target,
                release_test=match_class(keep == target, changed == target),
                original=keep, edited=changed, reference=target)


def caller_panel(cases, receipts, files):
    """Recompute all earlier caller labels and directions before the new join."""
    past = read("runtime_pairs/results.json")
    totals = Counter()
    panel = []
    for name in PANEL:
        traces = verify_calls(cases[name], receipts[name], files[name])
        totals.update(calls=len(traces), traced=sum(v is not None for v in traces.values()))
        for probe in (0, 1):
            old = past["outcomes"][name][probe]
            totals[old["status"]] += 1
            for sid, side in enumerate(SIDS):
                row = classify(traces, probe, name, sid)
                check(row["status"] == old["status"], "input class")
                if row["status"] != "incomplete":
                    check(dict(other=row["switch_matches"], stable=row["stable"],
                               pass_all=row["pass_all"]) == old[side], "direction")
                    totals[old["status"] + "_matches"] += row["pass_all"]
                    totals.update(tested_overrides=2, stable_overrides=sum(row["stable"]))
                panel.append(row)
    check(dict(totals) == past["counts"], "aggregate call coverage")
    return panel, dict(totals)

def classify_rows(panel):
    totals = Counter()
    units = defaultdict(list)
    for row in panel:
        status = row["status"]
        if status not in RETURNING:
            continue
        totals[status] += 1
        totals["n"] += 1
        totals[row["release_test"]] += 1
        for k in ("override_distinct", "omissions_distinct", "keep_local", "switch_local", "pass_all"):
            totals[k] += row[k]
        units[row["project"], row["base"]].append(row)
    totals["package_directions"] = len(units)
    summaries = []
    for (project, base), group in sorted(units.items()):
        keep = all(r["keep_matches"] for r in group)
        change = all(r["switch_matches"] for r in group)
        index = match_class(keep, change)
        distinguishable = any(r["override_distinct"] for r in group)
        totals["unit_" + index] += 1
        totals["unit_distinct"] += distinguishable
        summaries.append(dict(project=project, base=base, probes=len(group),
                              release_test=index, override_distinct=distinguishable))
    return dict(totals), summaries


def join(row, block, case, files, receipts):
    """Associate the selected file with a recorded input, without replaying it."""
    base = row["base"]
    start = SIDS.index(base)
    check(block.start == start and block.case == case["id"] and
          row["project"] == case["project"], "assigned installation")
    result = dict(series=block.code, case=block.case, project=row["project"], base=base,
                  probe=row["probe"], status=row["status"])
    correct = {"change": True, "keep": True}
    all_match = True
    for arm in correct:
        for f in (0, 1):
            answer = block.answers[f, arm]
            switched = answer.value == 1 - start
            correct[arm] &= answer.value == block.target(arm)
            file = base + ("_patch" if switched else "")
            if answer.value == INVALID:
                result[arm + str(f)] = "invalid"
                if arm == "change":
                    all_match = False
                continue
            field = "patched_sha256" if switched else "keep_sha256"
            check(files[file]["target"] == receipts[base][field], "unlinked selected file")
            result[arm + str(f)] = file
            if arm == "change" and row["status"] != "incomplete":
                all_match &= row["switch_matches"] if switched else row["keep_matches"]
                all_match &= all(row["stable"]) if switched else True
    result["both_change"] = correct["change"]
    result["both_keep"] = correct["keep"]
    result["all_direct"] = all(correct.values())
    if row["status"] != "incomplete":
        result["both_match"] = all_match
        result["intended_match"] = all_match and correct["change"]
        result["release_test"] = row["release_test"]
        result["all_direct_match"] = result["all_direct"] and all_match
        check(not correct["change"] or all_match == row["pass_all"], "outcome linkage")
    return result


def linked_summary(rows):
    complete = [r for r in rows if r["status"] in RETURNING]
    keys = ("both_change", "both_keep", "all_direct", "both_match", "intended_match", "all_direct_match")
    totals = {k: sum(row[k] for row in complete) for k in keys}
    totals["returning_inputs"] = len(complete)
    totals["attempted_inputs"] = len(rows)
    totals["exception"] = sum(row["status"] == "exception" for row in rows)
    totals["incomplete"] = sum(row["status"] == "incomplete" for row in rows)
    groups = defaultdict(list)
    for row in complete:
        groups[row["project"]].append(row)
    totals["packages"] = len(groups)
    for k in keys:
        totals["packages_" + k] = sum(all(r[k] for r in items) for items in groups.values())
    return totals


def analyze(waves):
    cases, receipts, control, files = inputs()
    panel, calls = caller_panel(cases, receipts, files)
    outcomes, units = classify_rows(panel)
    joins = {}
    choices = {}
    for series in COMPLETE:
        named = []
        selected = []
        for row in panel:
            package = row["project"]
            case = cases[package]
            block = waves[series][case["id"]]
            if SIDS[block.start] != row["base"]:
                continue
            selected.append(row)
            named.append(join(row, block, case, files[package], receipts[package]))
        check(len(named) == 24 and len({(r["project"],r["probe"]) for r in named}) == 24,
              "assigned caller inputs")
        joins[series] = dict(totals=linked_summary(named), rows=named)
        counts, _ = classify_rows(selected)
        if choices:
            check(choices == counts, "assignment changed across series")
        choices = counts
    return dict(controls=control, coverage=calls, directions=panel, outcomes=outcomes,
                package_directions=units, assigned=choices, selected=joins)
