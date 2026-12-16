"""Post hoc deployment simulation. Only reads completed JavaScript receipts."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path

from ..deploy import rules
from ..js_compat import score as ninth
from ..js_grading.libraries import BY_CASE, PACKAGES
from ..js_handoff import dispatch
from ..js_import import study as imports
from ..js_transfer import grade, plan, score
from ..record import ROOT, check, create, obj_hash
from .policy import GATES, Public, route, same

REPORT = Path(__file__).with_name("results.json")
EDITS = ("as_is", "restore")


def read(path):
    return grade.unseal(gzip.decompress((ROOT / path).read_bytes()))


def observe(request, current, trial):
    """The router gets the prompt and two results for the one input it names."""
    change = request.seek_change(current)
    choices = route(change, current, request.display, trial)
    witness = rules.Evidence([request.x], request.display, current, request.matches)
    if trial is not None:
        check(choices["contrast"] == (change and rules.screen(witness, trial) == "pass"),
              "different from the original visible-example rule")
    check(not choices["exact"] or choices["contrast"], "lost positive witness")
    check(not choices["contrast"] or choices["blind"], "candidate required")
    return change, choices


def records(probes=None):
    # Recompute both sets of linked file evaluations against the primary receipts.
    profiles, offers = ninth.primary(ROOT)
    ext = read("js_compat/secondary.json.gz")
    binding = dict(design_sha256=ninth.check_design(), profiles=profiles)
    extra = ninth.reference.verified()
    check(grade.encode(ext) == grade.encode(ninth.reconstruct(binding, offers, extra, ext["entries"])),
          "ninth receipt")
    fixed = read("js_import/receipt.json.gz")
    binary = profiles["t"]["binary"]
    report, links = imports.summarize(list(imports.offers(offers)), extra,
                                      grade.Bank(binary, entries=fixed["entries"]))
    check(same(fixed, dict(binding=profiles, entries=fixed["entries"], report=report, trials=links)),
          "restoration receipt")
    repaired = grade.Bank(binary, entries=fixed["entries"])
    installed = dispatch.execution(None, dispatch.run())
    original, prompts = {}, {}
    for k in plan.PROFILES_USED:
        data = read(f"js_transfer/grades_{k}.json.gz")
        check(data["binary"] == binary, "different runtime")
        original[k] = grade.Bank(binary, entries=data["entries"])
        for row, _ in grade.records(k, ROOT)[1]:
            if row["meta"]["mode"] == "edit":
                prompts[row["trial_id"]] = row["prompt"]
    check(len(prompts) == len(offers) == 560, "assignment loss")
    used = set()
    for g, source in offers:
        tid = g["trial_id"]
        uid = g["uid"]
        request = Public.read(prompts.pop(tid))
        key = obj_hash([uid, request.source, request.x])
        used.add(key)
        current = installed[key]
        # Retain the key order seen in the prompt even if JSON value equality ignores it.
        example = plan.corpus()[uid]["examples"][0]
        check(json.dumps(request.x) == json.dumps(example["input"]), "input order")
        check(request.source == plan.corpus()[uid]["files"][g["start"]] and
              same(current, example["outputs"][g["start"]]) and
              same(request.display, example["outputs"][g["producer"]]), "wrong public input")
        restoration = imports.prefix(request.source, source)
        check((restoration is not None) == (tid in links), "restoration coverage")
        for edit in EDITS:
            fix = edit == "restore" and restoration is not None
            file = restoration if fix else source
            receipts = repaired if fix else original[g["profile"]]
            trial = None if file is None else receipts(uid, file, request.x)
            seek, choices = observe(request, current, trial)
            # Assessment starts here. None of these fields enter observe().
            a, b = score.weights(g)
            check(seek == (b > a), "decision differs from public policy")
            if fix:
                eight, nine = links[tid]["mode"], links[tid]["extended"]
            elif file is None:
                eight = nine = g["start"]
            else:
                eight, nine = g["joint"], ext["trials"][tid]["extended"]
            check(nine is None or eight == nine, "a ninth test cannot add a pass")
            if seek and eight == 1 - g["start"]:
                check(choices["contrast"], "failed to send a correct change")
            if probes is not None:
                category = ("absent" if trial is None else "error" if trial["status"] != "ok"
                            else "same" if same(trial["output"], current) else
                            "third" if not same(current, request.display) and
                            not same(trial["output"], request.display) else "plausible")
                probes.append(dict(profile=g["profile"], uid=uid, view=g["view"], edit=edit,
                                   tid=tid, category=category, seek=seek, offered=eight, extended=nine,
                                   current=g["start"], p=a, r=b, displayed=same(current, request.display)))
            for gate in GATES:
                ship = choices[gate]
                delivery = eight if ship else g["start"]
                extended = nine if ship else g["start"]
                check(gate == "blind" or not ship or delivery != g["start"], "unchanged witness")
                yield dict(profile=g["profile"], view=g["view"], uid=uid, tid=tid,
                           edit=edit, gate=gate, package=BY_CASE[uid], source=bool(file),
                           seek=seek, ship=ship, touch=fix, p=a, r=b, current=g["start"],
                           primary=delivery, extended=extended, displayed=same(current, request.display))
    check(not prompts and set(installed) == used, "unmatched public calls")


def cell(rows):
    c = dict(n=len(rows), seek=sum(r["seek"] for r in rows), ship=sum(r["ship"] for r in rows))
    for suite, suffix in (("primary", ""), ("extended", "9")):
        other = sum(r[suite] is None for r in rows)
        fix = sum(r[suite] == 1 - r["current"] for r in rows)
        keep = sum(r[suite] == r["current"] for r in rows)
        p = sum(r["p"] for r in rows if r[suite] == r["current"])
        q = sum(r["r"] for r in rows if r[suite] == 1 - r["current"])
        check(keep + fix + other == len(rows), "lost delivery")
        c.update({k + suffix: v for k, v in dict(other=other, fix=fix, keep=keep, p=p, r=q).items()})
    return c


def boundary(rows):
    """Partition shipped changes by whether the desired output itself was visible."""
    parts = {}
    for flag, key in ((False, "known"), (True, "different")):
        group = [r for r in rows if r["gate"] == "contrast" and r["seek"] and r["displayed"] == flag]
        check(len(group) == len(rows) // 12, "unbalanced witness")
        c = cell(group)
        check(c["ship"] == c["fix"] + c["other"], "witness did not distinguish")
        parts[key] = dict(orders=c["n"], accepted=c["ship"], passed=c["fix"], passed9=c["fix9"],
                          failed_by_task=dict(Counter(r["uid"] for r in group if r["primary"] is None)),
                          failed9_by_task=dict(Counter(r["uid"] for r in group if r["extended"] is None)))
    return parts


def summarize(group):
    data = {}
    for method in EDITS:
        subset = score.select(group, edit=method)
        result = {k: cell(score.select(subset, gate=k)) for k in GATES}
        for c in result.values():
            check(c["seek"] * 2 == c["n"] and c["ship"] <= c["seek"], "decision margin")
        for suffix in ("", "9"):
            a, b, c = (result[k] for k in GATES)
            check(a["r"+suffix] == c["r"+suffix] >= b["r"+suffix] and
                  a["p"+suffix] <= c["p"+suffix] <= b["p"+suffix], "gate dominance")
        data[method] = result
    return data


def run():
    rows = list(records())
    check(len(rows) == 560 * len(GATES) * len(EDITS), "simulation count")
    totals, split, packages = {}, {}, {}
    for k in plan.PROFILES_USED:
        totals[k], split[k], packages[k] = {}, {}, {}
        for view in score.CONDITIONS:
            group = score.select(rows, profile=k, view=view)
            totals[k][view] = summarize(group)
            split[k][view] = {e: boundary(score.select(group, edit=e)) for e in EDITS}
            parts = {p: summarize(score.select(group, package=p)) for p in PACKAGES}
            for e in EDITS:
                for gate in GATES:
                    total = totals[k][view][e][gate]
                    check({f: sum(d[e][gate][f] for d in parts.values()) for f in total} == total,
                          "package split")
            packages[k][view] = parts
    return dict(totals=totals, witnesses=split, packages=packages,
                ledger=obj_hash(sorted(rows, key=lambda r: (r["tid"], r["edit"], r["gate"]))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--write", action="store_true")
    result = run()
    data = json.dumps(result, sort_keys=True, indent=2) + "\n"
    if parser.parse_args().write:
        create(REPORT, data)
    check(REPORT.read_text() == data, "visible delivery table changed")
    for k, views in result["totals"].items():
        for v, edits in views.items():
            print(k, v, [(m, j, d["ship"], d["other"], d["p"], d["r"]) for m, gates in edits.items()
                         for j, d in gates.items()])
