"""Reconcile two independently written readers against the stored release tables."""
from argparse import ArgumentParser
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

from . import crosstab, headline, recount
from ..analysis import archive


ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "review" / "recount.json"
SIDES = {0: "old", 1: "new", -1: "X"}
TASKS = {"direct": "direct", "evidence": "hidden"}
COLUMNS = {"pairs": "complete", "first": "first_correct", "second": "second_correct",
           "both": "both_correct", "opposite": "both_wrong_valid", "same": "repeated_valid",
           "exact": "identical_text", "invalid": "unusable_pairs", "invalid_answers": "unusable_replies"}


def equal(left, right, reason):
    if left != right:
        raise ValueError(f"{reason} disagrees ({left!s:.126} vs {right!s:.126})")


def stable_hash(data):
    binary = json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return sha256(binary).hexdigest()


def trial_records(blocks, literals):
    rows = {}
    for uid, b in blocks.items():
        for (f, arm), a in b.answers.items():
            target = SIDES[b.target(arm)] if arm != "mask" else None
            cells = [uid, SIDES[b.start], SIDES[f], SIDES[b.shown], arm, target, SIDES[a.value]]
            if literals:
                cells.append(SIDES[a.recovered])
            equal(a.trial in rows, False, "duplicate key")
            rows[a.trial] = cells
    return rows


def unpack(rows):
    report = {}
    for pair in rows:
        for part in ("left", "right", "masked"):
            trial = pair[part+"_id"]
            if trial == "":
                equal((part, pair["task"]), ("masked", "direct"), "mask omission")
                continue
            row = [pair["case"], pair["installed"], pair["mode_A"], pair["shown"], pair[part+"_arm"]]
            target = pair[part+"_target"]
            value = pair[part+"_binding"]
            row.extend([None if target == "tie" else target, "X" if value == "invalid" else value])
            equal(trial in report, False, "duplicated stored answer")
            report[trial] = row
    return report


def check_panels(wave, run, method, summary):
    series = wave+("_read" if method == "recovery" else "")
    read = run[method]
    if series in summary["profiles"]:
        own = summary["profiles"][series]["all"]
    elif wave == "release_c" and method == "recovery":
        own = summary["coder_secondary"]
    else:
        equal(wave, "release_g", "unknown roster")
        equal(run["received"], 0, "Granite record count")
        own = None
    for key, other in TASKS.items():
        data = read[other]
        if own is not None:
            for a, b in COLUMNS.items():
                equal(own[key][a], data[b], (series, key, a))
            equal(own[key]["passed"], data["all_four_bounds"][0], (series, key, "passed"))
        if method == "strict" and wave in summary["partial"]:
            limits = summary["partial"][wave]
            equal(limits[key], data["all_four_bounds"], (wave, key, "limits"))
            if key == "direct":
                for arm, position in (("keep", "first"), ("change", "second")):
                    equal(limits[arm], [data[position+"_correct"], data[position+"_possible"]],
                          (wave, arm, "limits"))
    if own is not None:
        for x, y in (("visible", "raw"), ("masked", "mask")):
            keep = read[x]["keep_tenths"]
            switch = read[x]["change_tenths"]
            equal(own["evidence"][y+"_mass"], keep + switch, (series, x, "agreement"))
            if series in summary["diagnostics"]:
                weights = summary["diagnostics"][series]["weighted"]
                prefix = "raw" if x == "visible" else "masked"
                equal([weights[prefix+"_"+k] for k in ("preserve", "repair")],
                      [keep, switch], (series, x, "class weights"))
    return {task: read[key]["all_four_bounds"] for task, key in TASKS.items()}


def check_letters(wave, blocks, summary, matched, screens):
    report = headline.reconstruct(wave[-1])
    joint = json.loads((ROOT/"results/combined.json").read_bytes())[wave]
    for name, sub in report["projects"].items():
        by_case = blocks[name]
        for task, stats in sub.items():
            main = by_case[task]
            for key in ("hits", "opposite", "both", "same"):
                equal(stats.get(key, 0), int(main[key]), (wave, task, name, key))
            equal(stats["pass"], int(main["passed"]), (wave, task, name, "pass"))
            equal(stats["can_pass"], int(main["no_collision"]), (wave, task, name, "lookup"))
    for task in TASKS:
        oracle = summary["decoder"][wave][task]["maps"]
        stats = report[task]
        by_label = screens[wave][task]['labels']
        recomputed = report["together"][task]
        together = joint[task]
        for quantity in ("complete","hits","mass"):
            equal(recomputed["site"][quantity],together["fitted"]["text"][quantity],
                  (wave,task,"two replies",quantity))
            original = {key:value[quantity] for key,value in together["shared"]["rules"].items()}
            observed = {key:value[quantity] for key,value in recomputed["policies"].items()}
            equal(original,observed,(wave,task,"common rules",quantity))
            equal(max(original.values()),recomputed["common"][quantity],
                  (wave,task,"shared maximum",quantity))
        equal([stats.get('kept', 0), stats.get('correct', 0)],
              [by_label['covered'], by_label['right']], (wave, task, 'relabeling'))
        for name, details in by_label['components'].items():
            arm = 'retain' if name == 'keep' else name
            equal([stats.get(arm+'_kept', 0), stats.get(arm+'_correct', 0)],
                  [details['covered'], details['right']], (wave, arm, 'relabeling'))
        equal([oracle["label"][k] for k in ("hits", "mass", "projects")],
              [stats["oracle_hits"], stats["oracle_mass"], stats["can_pass"]],
              (wave, task, "exhaustive lookup"))
        equal(oracle["tokens"]["projects"], stats["can_pass_with_input_count"],
              (wave, task, "input count"))
    for code, counts in report["matched"].items():
        stored = matched[wave]["all"]["cells"][code]
        for key in ("explicit", "inferred", "both", "explicit_only", "inferred_only", "neither",
                    "replies"):
            equal(counts[key], stored[key], (wave, "match", code, key))
        for task, key in (("direct", "explicit"), ("evidence", "inferred")):
            passed = summary["profiles"][wave]["all"][task]["passed"]
            equal(counts[task+"_equivalent"], counts[key] == passed, (wave, code, task, "sets"))
    return {key: report[key] for key in ("direct", "evidence", "passing_direct", "matched")}


def verify():
    # Reconstruct all grades independently before loading the authors' data products.
    independent = recount.collect()
    _, available, blocks = archive.load()
    output = {"reader_digest": stable_hash(independent), "rosters": {}, "contrasts": {}}
    folder = ROOT/"results"
    summary = json.loads((folder/"summary.json").read_bytes())
    matched = json.loads((folder/"matched.json").read_bytes())
    screens = json.loads((folder/"agreement.json").read_bytes())
    with (folder/"pairs.csv").open(encoding="utf-8", newline="") as f:
        pairs = list(csv.DictReader(f))
    with (folder/"projects.csv").open(encoding="utf-8", newline="") as f:
        projects = list(csv.DictReader(f))
    totals = Counter()
    for wave, run in independent["waves"].items():
        inv = available[wave]
        equal(summary["inventory"][wave], inv, "saved inventory "+wave)
        equal([inv["planned"], inv["unresolved"], inv["responses"], inv["unstarted"]],
              [run["planned"], run["started"]-run["received"], run["received"],
               run["planned"]-run["started"]], "missingness "+wave)
        labels = wave.startswith("pick")
        recorded = {k: v for k, v in run["grades"].items() if v[6] is not None}
        primary = trial_records(blocks.get(wave, {}), not labels)
        equal(primary.keys(), recorded.keys(), "observed ids "+wave)
        for k, value in recorded.items():
            equal(primary[k], value, (wave, k))
        stored = unpack(r for r in pairs if r["series"] == wave)
        equal(stored, {k: v[:7] for k, v in recorded.items()}, "pairs.csv "+wave)
        result = dict(planned=inv["planned"], observed=len(recorded), unresolved=inv["unresolved"],
                      unstarted=inv["unstarted"], differences=0, observed_digest=stable_hash(recorded))
        for method in (("letter",) if labels else ("strict", "recovery")):
            result[method] = check_panels(wave, run, method, summary)
        if labels:
            lookup = {}
            for row in (r for r in projects if r["series"] == wave):
                lookup.setdefault(row["project"], {})[row["task"]] = row
            result["short_reader"] = check_letters(wave, lookup, summary, matched, screens)
        output["rosters"][wave] = result
        totals.update({k: result[k] for k in ("planned", "observed", "unresolved", "unstarted")})
        totals["literal_decisions_rescored"] += 0 if labels else len(recorded)
    equal(len(pairs), sum(len(b) for b in blocks.values())*4, "pair table cardinality")
    equal(totals["planned"], sum(totals[k] for k in ("observed", "unresolved", "unstarted")),
          "roster coverage")
    for name, analyses in independent["to_letter"].items():
        for method, report in analyses.items():
            var = "pick"+name+"_vs_"+name+("_read" if method == "recovery" else "")
            output["contrasts"][var] = {}
            for task, other in TASKS.items():
                cell = report[other]
                values = {"gain": len(cell["gained"]), "loss": len(cell["lost"]),
                          "both": cell["passed_both"], "neither": cell["failed_both"]}
                equal(values, summary["interfaces"][var][task]["all"], (var, task, "transition"))
                output["contrasts"][var][task] = values
    output["matches"] = crosstab.run(independent)
    output["counts"] = dict(totals)
    return output


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    flags = parser.parse_args()
    report = verify()
    if flags.write:
        REPORT.parent.mkdir(exist_ok=True)
        REPORT.write_text(json.dumps(report, sort_keys=True, indent=2)+"\n", encoding="utf-8")
    equal(report, json.loads(REPORT.read_bytes()), "discrepancy report")
    print("No differences in observed choices, transitions or bounds.", report["counts"])


if __name__ == "__main__":
    main()
