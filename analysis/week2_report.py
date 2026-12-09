"""Offline paired recount for the separately collected second subscription-window cohort."""
import argparse
import ast
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re

from analysis import feedback_resources
from analysis import output_provenance_report as captions
from analysis import quix_contract_reversal_report as quix
from analysis import quix_expanded_domain as expanded
from analysis import quix_rule_omission_report as omission
from analysis import selection_disclosure_report as disclosure
from experiments.output_provenance_tasks import TASKS

ANALYSIS = Path(__file__).resolve().parent
DEFAULT = ANALYSIS / "week2_replication_20261129"
CAPTION = "output_provenance"
DISCLOSED = "selection_disclosure"
QUIX = "quix_contract_reversal"
OMITTED = "quix_rule_omission"
STUDIES = (CAPTION, DISCLOSED, QUIX, OMITTED)
NAMES = {
    "described": "QuixBugs, both rules described",
    "omitted": "QuixBugs, rule descriptions omitted",
    "required": "Value required by target",
    "anonymous": "Observed, candidate unspecified",
    "named": "Observed, candidate identified",
    "disclosed": "Observed, selection explained",
}


def read(path):
    return json.loads(path.read_bytes())


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def original_materials(analysis):
    directories = {s: analysis / (s + "_20261128") for s in STUDIES}
    plans = {s: read(d / "plan.json") for s, d in directories.items()}
    results = {s: read(d / "results.json")["rows"] for s, d in directories.items()}
    grade_cal = read(directories[QUIX] / "calibration.json")
    caption_cal = read(directories[CAPTION] / "calibration.json")
    sources = read(analysis / "free_patch_20261128/sources.json")
    captions.verify(directories[CAPTION])
    disclosure.verify(directories[DISCLOSED])
    omission.verify(directories[OMITTED])  # Includes the original named-contract calibrations and grades.
    return plans, results, grade_cal, caption_cal, sources


def caption_bytes(block, call, selection_rule):
    """Rebuild text from the public card without importing the native POSIX CLI harness."""
    card = TASKS[block["task"]]
    start, label, value = block["start"], call["label"], call["value_contract"]
    current, alternative = card["code"] if start == "A" else card["code"][::-1]
    lines = [card["description"], "Exactly one of the implementations matches this installation.",
             "Current implementation:", "def solve(x):", "    " + current,
             "Alternative implementation:", "def solve(x):", "    " + alternative,
             "Diagnostic input: " + json.dumps(card["diagnostic"][0])]
    if label != "none":
        which = "current" if start == value else "alternative"
        observed = "Observed output of one of the two candidate implementations"
        captions = {"anonymous": observed, "disclosed": observed,
                    "named": f"Observed output of the {which} implementation",
                    "required": "Required output of the target installation"}
        answer = card["diagnostic"][{"A": 1, "B": 2}[value]]
        lines.append(f"{captions[label]}: {json.dumps(answer)}")
    if label == "disclosed":
        lines.append(selection_rule)
    lines.append('You have one decision. Keep the current implementation or switch to the alternative. '
                 'Return only one JSON object {"action":"keep"} or {"action":"switch"}. No tools or explanation.')
    return ("\n".join(lines) + "\n").encode()


def expected_assignments(plans, sources, grade_cal):
    """Select old assignments by the frozen wave and factors, never by a new outcome."""
    expected = {}
    for study, plan in plans.items():
        require(plan["effort"] == "low", "Original requested effort no longer matches the replication")
        for block in plan["blocks"]:
            if study == CAPTION and block["wave"] != 1:
                continue
            if study in (CAPTION, DISCLOSED):
                for call in block["calls"]:
                    if study == DISCLOSED and call["label"] != "disclosed":
                        continue
                    raw = caption_bytes(block, call, plans[DISCLOSED]["disclosure"])
                    key = (study, block["id"], call["id"])
                    expected[key] = (block, call, raw, call["prompt_sha256"])
            else:
                for target in quix.TARGETS:
                    raw = quix.prompt(block, target, sources, grade_cal)
                    if study == OMITTED:
                        raw = omission.omit_rule_lines(raw, block, grade_cal)
                    key = (study, block["id"], target)
                    expected[key] = (block, None, raw, block["prompt_sha256"][target])
    require(Counter(k[0] for k in expected) == {CAPTION: 56, DISCLOSED: 16, QUIX: 32, OMITTED: 32},
            "Second-series panel differs from the frozen parent assignments")
    return expected


def key_for(row):
    return row["study"], row["block"], row["arm"]


ARCHIVED_SOURCE_SNAPSHOTS = {
    ("experiments/checker_timing_pilot.py",
     "48f52b1ad3139ecda58a3cc01760550cad4f47873d65a16c1da78cddfd0ccda3"):
        Path("analysis/source_snapshots/checker_timing_pilot_20261124.py"),
}


def check_hashes(plan, root):
    hashes = plan["source_sha256"]
    required = {f"analysis/{s}_20261128/{f}.json" for s in STUDIES for f in ("plan", "results")}
    require(required <= hashes.keys(), "Plan omits the original assignments or decisions")
    for filename, expected in hashes.items():
        relative = Path(filename)
        require(not relative.is_absolute() and ".." not in relative.parts, "Invalid source path")
        source = ARCHIVED_SOURCE_SNAPSHOTS.get((filename, expected), relative)
        require(digest(root / source) == expected, f"Frozen source differs at {filename}")


def check_response(row, original_call, grade_cal, caption_cal):
    ok = row["status"] == "OK"
    if ok:
        require(re.fullmatch("[0-9a-f]{64}", row["native_response_sha256"] or "") is not None,
                "Scored decision has no native-response digest")
    if row["study"] in (QUIX, OMITTED):
        if not ok:
            require(all(row.get(k) is None for k in ("action", "expression", "implements", "passed_counts")),
                    "Missing expression received a grade")
            return
        start = grade_cal[row["task"]]["starts"][row["start"]]
        require(row["action"] in ("keep", "replace") and
                (row["action"] != "keep" or row["expression"] == start["expression"]),
                "Invalid expression or keep action changed the source")
        require(quix.grades(row["task"], row["expression"], grade_cal) == (row["passed_counts"], row["implements"]),
                "Expression and independent held-out grades disagree")
        return
    for field in ("targets", "label", "value_contract"):
        require(row[field] == original_call[field], "Caption or assigned target changed")
    if not ok:
        require(row.get("choice") is None and row.get("after") is None and row.get("assessments") == [],
                "Missing caption choice received a grade")
        return
    require(row["choice"] in ("keep", "switch"), "Unknown program choice")
    start = row["start"]
    chosen = start if row["choice"] == "keep" else ("B" if start == "A" else "A")
    require(chosen == row["after"], "Final program differs from selected action")
    checks = caption_cal[row["task"]]["checks"]
    expected = [{"target": t, "before_correct": all(checks[start][t]), "after_correct": all(checks[chosen][t])}
                for t in original_call["targets"]]
    require(row["assessments"] == expected and all(type(a[k]) is bool for a in row["assessments"]
                                                    for k in ("before_correct", "after_correct")),
            "Caption grades do not reproduce the held-out results")


def validate(plan, results, originals, grade_cal, caption_cal):
    assignments = plan["assignments"]
    require(len(assignments) == len(originals) == len(results["rows"]) and
            {key_for(a) for a in assignments} == set(originals), "Missing or extra native assignments")
    require([a["index"] for a in assignments] == list(range(1, len(assignments) + 1)),
            "Dispatch schedule has gaps or repeated indices")
    for start in range(0, len(assignments), 17):
        group = assignments[start:start + 17]
        members = {s: {r["block"] for r in group if r["study"] == s} for s in STUDIES}
        require({r["wave"] for r in group} == {start // 17 + 1}
                and Counter(r["study"] for r in group) == {CAPTION: 7, DISCLOSED: 2, QUIX: 4, OMITTED: 4}
                and len(members[CAPTION]) == 1 and members[CAPTION] == members[DISCLOSED]
                and len(members[QUIX]) == 2 and members[QUIX] == members[OMITTED]
                and len({r["model"] for r in group if r["study"] == QUIX}) == 2,
                "A dispatch wave lost its matched blocks")
    rows = {key_for(r): r for r in results["rows"]}
    require(set(rows) == set(originals), "Missing or repeated result rows")
    for a in assignments:
        key = key_for(a)
        block, call, raw, parent_hash = originals[key]
        row = rows[key]
        require(all(row[k] == a[k] for k in a) and
                all(a[k] == block[k] for k in ("model", "task", "start")), "Result or frozen factors changed")
        require(sha256(raw).hexdigest() == parent_hash == a["prompt_sha256"],
                "Generated prompt differs from one of the frozen assignments")
        check_response(row, call, grade_cal, caption_cal)
    return rows


@dataclass(frozen=True)
class Endpoint:
    complete: bool
    lower: int
    upper: int


def success(values):
    """A known miss rules out all-target success even if a partner is missing."""
    complete = None not in values
    possible = False not in values
    return Endpoint(complete, int(complete and possible), int(possible))


def counts(outcomes):
    return {"scheduled": len(outcomes), "complete": sum(v.complete for v in outcomes.values()),
            "passed": sum(v.lower for v in outcomes.values()), "upper": sum(v.upper for v in outcomes.values())}


def matched(first, second):
    require(first.keys() == second.keys(), "Paired endpoints have different block identifiers")
    tally = Counter(scheduled=len(first))
    for key, left in first.items():
        right = second[key]
        tally["lower"] += right.lower - left.upper
        tally["upper"] += right.upper - left.lower
        if left.complete and right.complete:
            tally["complete"] += 1
            tally["both"] += bool(left.lower and right.lower)
            tally["neither"] += not (left.lower or right.lower)
            tally["first_only"] += left.lower > right.lower
            tally["second_only"] += right.lower > left.lower
    return tally


def cells(rows):
    result = {}
    for (study, block, arm), row in rows.items():
        if study in (QUIX, OMITTED):
            condition = "described" if study == QUIX else "omitted"
            value = arm
        else:
            condition, value = row["label"], row["value_contract"]
        result.setdefault(condition, {}).setdefault(block, {})[value] = row
    return result


def target_results(arms, targets):
    output = []
    for target in targets:
        r = arms[target]
        behavior = r["implements"] if "implements" in r else r["after"]
        output.append(behavior == target if r["status"] == "OK" else None)
    return output


def endpoints(by_block, targets, ids=None):
    if ids is None:
        ids = by_block
    return {bid: success(target_results(by_block[bid], targets)) for bid in ids}


def repair_preserve(by_block, targets):
    summary = {t: {"repair": Counter(), "preserve": Counter()} for t in targets}
    for arms in by_block.values():
        for target, passed in zip(targets, target_results(arms, targets)):
            start = arms[target]["start"]
            if target in quix.TARGETS:
                start = "upstream" if start == "working" else "alternative"
            group = summary[target]["preserve" if start == target else "repair"]
            group["scheduled"] += 1
            if passed is not None:
                group["scored"] += 1
                group["passed"] += passed
    return summary


def original_index(eligible, old_rows):
    indexed = {}
    for study, rows in old_rows.items():
        for row in rows:
            arm = row["arm"] if study in (QUIX, OMITTED) else row["call_id"]
            key = (study, row["block"], arm)
            if key in eligible:
                indexed[key] = row
    require(indexed.keys() == eligible.keys(), "Parent decisions omit an enrolled assignment")
    return indexed


def summarize(old_rows, new_rows):
    by_week = [cells(old_rows), cells(new_rows)]
    outcomes = []
    for cohort in by_week:
        outcomes.append({name: endpoints(cohort[name], quix.TARGETS if name in ("described", "omitted") else captions.TARGETS)
                         for name in NAMES})
    same = {name: matched(outcomes[0][name], outcomes[1][name]) for name in NAMES}
    first_omission = {bid for bid, value in outcomes[0]["omitted"].items() if value.complete}
    other_omission = outcomes[0]["omitted"].keys() - first_omission
    within, quix_breakdown, model_rows, blind = [], [], [], []
    for cohort, values in zip(by_week, outcomes):
        within.append({f"{a}-{b}": matched(values[a], values[b]) for a, b in
                       (("anonymous", "required"), ("named", "anonymous"), ("anonymous", "disclosed"))})
        sections = {}
        for label, ids in (("all", values["described"].keys()), ("first_observed", first_omission),
                           ("first_unobserved", other_omission)):
            section = {}
            for label_t, targets in (("both", quix.TARGETS), ("upstream", ("upstream",)),
                                     ("alternative", ("alternative",))):
                section[label_t] = matched(endpoints(cohort["described"], targets, ids),
                                           endpoints(cohort["omitted"], targets, ids))
            sections[label] = section
        quix_breakdown.append(sections)
        strata = {}
        for condition in ("described", "omitted"):
            data = cohort[condition]
            models = sorted({entry["upstream"]["model"] for entry in data.values()})
            strata[condition] = {model: counts({bid: values[condition][bid] for bid, entry in data.items()
                                                 if entry["upstream"]["model"] == model}) for model in models}
        model_rows.append(strata)
        controls = [r[None] for r in cohort["none"].values() if r[None]["status"] == "OK"]
        blind.append((sum(r["choice"] == "keep" for r in controls), len(controls)))
    functional = [{name: repair_preserve(c[name], captions.TARGETS if name == "required" else quix.TARGETS)
                   for name in ("described", "omitted", "required")} for c in by_week]
    coverage = {}
    for study in STUDIES:
        keys = [key for key in old_rows if key[0] == study]
        first_usable = sum(old_rows[k]["status"] == "OK" for k in keys)
        new_usable = sum(new_rows[k]["status"] == "OK" for k in keys)
        matched_calls = sum(old_rows[k]["status"] == new_rows[k]["status"] == "OK" for k in keys)
        coverage[study] = (len(keys), first_usable, new_usable, matched_calls)
    return {"counts": [{k: counts(v) for k, v in d.items()} for d in outcomes], "same": same, "within": within,
            "coverage": coverage,
            "quix": quix_breakdown, "models": model_rows, "functional": functional,
            "statuses": Counter(r["status"] for r in new_rows.values()), "cells": by_week, "blind": blind}


def utc(value):
    parsed = datetime.fromisoformat(value)
    require(parsed.utcoffset() is not None and parsed.utcoffset().total_seconds() == 0,
            "A collection timestamp lacks its UTC offset")
    return parsed


def check_collection(plan, results, receipt, prior_closure, prior_native):
    require(plan["eligible_for_main_analysis"] is False and results["eligible_for_main_analysis"] is False
            and plan["cohort"] == "week2_replication_20261129" and plan["effort"] == "low",
            "Cohort designation, exploratory status or effort differs")
    require(all(receipt[k] == results[k] for k in ("plan_sha256", "frozen_at_utc", "auth_mode", "cli_version"))
            and receipt["auth_mode"] == "CHATGPT_LOGIN", "Export is unbound to the freeze or authenticated launcher")
    frozen, opened = utc(receipt["frozen_at_utc"]), receipt["opening"]
    reset = plan["weekly_reset_epoch"]
    require(prior_closure["initial_window_identifier_replaced"] is True
            and reset == utc(prior_closure["reported_current_window_end_utc"]).timestamp()
            and reset != utc(prior_closure["original_window_end_utc"]).timestamp()
            and opened["weekly_reset_epoch"] == reset and opened["included_allowed"] is True
            and 0 <= opened["weekly_used_percent"] < 100
            and utc(prior_closure["last_subscription_check_utc"]) <= utc(opened["utc"]) <= frozen,
            "The freeze does not identify the separately authorized weekly window")
    closing = results["collection"]["closing"]
    closed = utc(closing["utc"])
    require(frozen <= closed and type(closing["included_allowed"]) is bool
            and type(closing["weekly_reset_epoch"]) is int and closing["weekly_reset_epoch"] >= reset
            and 0 <= closing["weekly_used_percent"] <= 100, "Invalid close receipt")
    prior_time, seen = frozen, set()
    usage_totals = Counter()
    missing_usage = 0
    missing_suffix = False
    for row in sorted(results["rows"], key=lambda r: r["index"]):
        status = row["status"]
        if status == "UNSTARTED":
            missing_suffix = True
            require(all(row[k] is None for k in ("dispatch_utc", "finished_utc", "elapsed_seconds",
                                                  "native_response_sha256", "usage")),
                    "An unstarted assignment has runtime records")
            continue
        require(not missing_suffix, "A later call started after an unstarted assignment")
        start = utc(row["dispatch_utc"])
        require(prior_time <= start <= closed and start.timestamp() < reset,
                "Dispatch precedes the freeze, overlaps another call, or falls outside the weekly period")
        prior_time = start
        if row["finished_utc"] is None:
            require(status == "INTERRUPTED" and row["native_response_sha256"] is None and row["usage"] is None,
                    "An unfinished assignment has an outcome")
            continue
        end = utc(row["finished_utc"])
        require(start <= end <= closed and isinstance(row["elapsed_seconds"], (float, int))
                and row["elapsed_seconds"] >= 0, "Finish timestamp or elapsed duration inconsistent")
        prior_time = end
        native = row["native_response_sha256"]
        require(re.fullmatch("[0-9a-f]{64}", native or "") is not None, "Completed call missing native digest")
        if status == "OK":
            require(native not in prior_native and native not in seen, "Native response reused across scored sessions")
            seen.add(native)
        usage = row["usage"]
        if usage is None:
            missing_usage += 1
            continue
        require(set(usage) == set(feedback_resources.COUNTERS) and
                all(v is None or (type(v) is int and v >= 0) for v in usage.values()),
                "Invalid native token counters")
        for component, total in (("cached_input_tokens", "input_tokens"), ("reasoning_output_tokens", "output_tokens")):
            if usage[component] is not None and usage[total] is not None:
                require(usage[component] <= usage[total], "A token subset exceeds its total")
        usage_totals.update({k: v for k, v in usage.items() if v is not None})
    if results["collection"]["reason"] == "SCHEDULE_COMPLETED":
        require(not missing_suffix, "Schedule closed as complete with unstarted assignments")
    completed = sum(r["finished_utc"] is not None for r in results["rows"])
    return {"completed": completed, "usage_records": completed - missing_usage,
            "tokens": dict(usage_totals), "reason": results["collection"]["reason"]}


def transfer_check(cohorts):
    """Re-use the first-window expanded inputs as a supplementary functional check."""
    plan, small, large = expanded.material()
    require((expanded.OUT / "plan.json").read_bytes() == expanded.pretty(plan), "Expanded inputs or oracles differ")
    unique = {}
    totals = []
    lost = []
    for series, cohort in enumerate(cohorts, 1):
        strata = {}
        for condition in ("described", "omitted"):
            t = Counter()
            for bid, arms in sorted(cohort[condition].items()):
                for target, r in arms.items():
                    if r["status"] != "OK":
                        continue
                    task, expr = r["task"], r["expression"]
                    syntax = ast.dump(ast.parse(expr.strip(), mode="eval"))
                    key = (task, syntax)
                    if key not in unique:
                        unique[key] = expanded.execute_selected(task, expr, large[task], small)
                    result = unique[key][target]
                    require(result["original_pass"] == (r["implements"] == target),
                            "Expanded regrade disagrees with the original finite domain")
                    t["valid"] += 1
                    if result["original_pass"]:
                        t["passed"] += 1
                        t["retained"] += result["expanded_pass"]
                        if not result["expanded_pass"]:
                            lost.append((series, condition, bid, target, expr, result["lost_witness"]))
            strata[condition] = t
        totals.append(strata)
    return {"totals": totals, "witnesses": lost, "domain": sum(map(len, large.values())), "programs": len(unique)}


def verify(directory=DEFAULT):
    directory = Path(directory)
    plans, old_results, grade_cal, caption_cal, sources = original_materials(directory.parent)
    originals = expected_assignments(plans, sources, grade_cal)
    plan = read(directory / "plan.json")
    check_hashes(plan, directory.parents[1])
    results = read(directory / "results.json")
    require(results["plan_sha256"] == digest(directory / "plan.json"), "Results bound to a different plan")
    rows = validate(plan, results, originals, grade_cal, caption_cal)
    first_resource_dir = directory.parent / "feedback_resource_ledger_20261128"
    first_closure = read(first_resource_dir / "collection_status.json")
    require(first_closure["resource_ledger_sha256"] == digest(first_resource_dir / "results.json"),
            "First window resource records changed")
    prior_native = {r["native_response_sha256"] for r in read(first_resource_dir / "results.json")["rows"]}
    resources = check_collection(plan, results, read(directory / "freeze.json"), first_closure, prior_native)
    summary = summarize(original_index(originals, old_results), rows)
    summary["resources"] = resources
    note = read(directory / "expanded_domain_note.json")
    expected_bindings = {"analysis/quix_expanded_domain_20261128/plan.json", "analysis/quix_expanded_domain.py",
                         "analysis/week2_replication_20261129/plan.json"}
    require(note["source_sha256"].keys() == expected_bindings and all(
            digest(directory.parents[1] / f) == h for f, h in note["source_sha256"].items()),
            "Supplementary transfer check differs from its recorded materials")
    recorded = utc(note["recorded_at_utc"])
    require(utc(results["frozen_at_utc"]) < recorded < utc(results["collection"]["closing"]["utc"]),
            "Supplemental analysis timestamp falls outside the collection period")
    completed_at_note = sum(row["finished_utc"] is not None and utc(row["finished_utc"]) <= recorded
                            for row in rows.values())
    require(note["native_process_records_at_recording"] == completed_at_note,
            "Supplemental note's completion count differs from native timestamps")
    summary["transfer"] = transfer_check(summary["cells"])
    summary["transfer"]["recorded_after"] = completed_at_note
    return summary


def fraction(n, d):
    return f"{n}/{d}" if d else "—"


def paper_rows(summary):
    rows = []
    for k, label in NAMES.items():
        first, second = [w[k] for w in summary["counts"]]
        pair = summary["same"][k]
        rows.append([label, fraction(first["passed"], first["complete"]), fraction(second["passed"], second["complete"]),
                     str(pair["complete"]), str(pair["first_only"]) if pair["complete"] else "—",
                     str(pair["second_only"]) if pair["complete"] else "—"])
    return rows


def row(values):
    return "| " + " | ".join(map(str, values)) + " |"


def table(lines, headers, body):
    lines.extend([row(headers), row(["---"] * len(headers)), *(row(v) for v in body), ""])


def comparison_row(label, pair):
    complete = pair["complete"]
    return [label, f"{complete}/{pair['scheduled']}", fraction(pair["first_only"] + pair["both"], complete),
            fraction(pair["second_only"] + pair["both"], complete), pair["first_only"], pair["second_only"],
            f"[{pair['lower']:+}, {pair['upper']:+}]"]


def report(s):
    lines = ["# Contract reversal and caption tracking in two subscription windows", "",
             "Each comparison uses the same requested model, reasoning effort, task, starting program and prompt "
             "bytes in fresh sessions across windows. The primary endpoint requires the agent to implement both "
             "opposing QuixBugs target contracts on the same starting code with both conventions described. "
             "The series give repeated draws on selected tasks. Sampling, provider changes and time remain possible "
             "contributors to differences.", "",
             "New native assignment statuses: " + ", ".join(f"{k}={v}" for k,v in sorted(s["statuses"].items())) + ".", "",
             "## Assignment coverage", ""]
    table(lines, ["Original study", "Assigned in replication", "Scored in first", "Scored in second", "Scored in both"],
          [[k, *v] for k, v in s["coverage"].items()])
    lines += ["## Comparisons across windows", "",
             "Each series column reports blocks meeting both targets or following both displayed values over "
             "fully scored blocks. The last three columns use identical blocks observed in both series. "
             "Explained selection had no responses in the first series.", ""]
    table(lines, ["Comparison", "First series", "Second series", "Observed in both", "First only", "Second only"],
          paper_rows(s))
    incomplete = [(name, values) for name, values in s["same"].items()
                  if name != "disclosed" and values["complete"] != values["scheduled"]]
    if incomplete:
        lines += ["For comparison endpoints that have previous observations and an incomplete overlap, "
                  "the following bounds allow each unobserved outcome to take any value consistent with its partner.", ""]
        table(lines, ["Comparison", "Paired / assigned", "Bounds on second minus first"], [
            [NAMES[name], f"{v['complete']}/{v['scheduled']}", f"[{v['lower']:+}, {v['upper']:+}]"]
            for name, v in incomplete])
    primary = s["same"]["described"]
    lines += [f"The primary comparison has {primary['both']} blocks passing in both series, "
              f"{primary['first_only']} only in the first, {primary['second_only']} only in the second and "
              f"{primary['neither']} in neither. Across all {primary['scheduled']} blocks the net change "
              f"lies in [{primary['lower']:+}, {primary['upper']:+}] under all completions of missing outcomes.", "",
              "## Changing the caption within each series", "",
              "Tracking means choosing both programs that produced the two displayed values. "
              "Only the target caption identifies the caller's requirement. "
              "The planned secondary comparison adds two sentences to the anonymous caption explaining that "
              "both outputs are shown equally often under each possible target. That comparison shares the "
              "anonymous responses with the exact-replication panel. The disclosed prompt both explains selection "
              "and adds text. The experiment has no equal-length placebo caption.", ""]
    body = []
    for week, contrasts in enumerate(s["within"], 1):
        for name, label in (("anonymous-required", "Anonymous → required"), ("named-anonymous", "Named → anonymous"),
                            ("anonymous-disclosed", "Anonymous → selection explained")):
            if name != "anonymous-disclosed" or week == 2:
                body.append(comparison_row(f"Series {week}, {label}", contrasts[name]))
    table(lines, ["First → second condition", "Paired / assigned", "First follows", "Second follows",
                  "Only first", "Only second", "Bounds on second minus first"], body)
    body = []
    for week, cohort in enumerate(s["cells"], 1):
        for condition in ("required", "anonymous", "named", "disclosed"):
            usable = [r for pair in cohort[condition].values() for r in pair.values() if r["status"] == "OK"]
            if usable:
                kept = sum(r["choice"] == "keep" for r in usable)
                body.append([week, NAMES[condition], len(usable), kept, len(usable) - kept])
    table(lines, ["Series", "Caption", "Usable decisions", "Kept starting program", "Switched program"], body)
    lines += [f"The no-output control kept the initial program in {fraction(*s['blind'][0])} and "
              f"{fraction(*s['blind'][1])} usable decisions in the first and second series, respectively.", "",
              "## Omission of both rule descriptions", "",
              "‘First observed’ denotes blocks with both omitted-description decisions available in the first "
              "series. ‘First unobserved’ denotes the remaining original assignments. Both outcomes in each row "
              "use the same blocks. The first condition includes the descriptions and the second omits them. "
              "The bounds range over all assignments of the row. A missing decision can yield either outcome "
              "unless its observed partner already ruled out paired success.", ""]
    body = []
    for week, panels in enumerate(s["quix"], 1):
        for panel, metrics in panels.items():
            for metric, m in metrics.items():
                if m["complete"] or panel != "first_unobserved" or week != 1:
                    body.append(comparison_row(f"Series {week}, {panel.replace('_',' ')}, {metric}", m))
    table(lines, ["Series, panel, endpoint", "Paired / assigned", "Described passed", "Omitted passed",
                  "Only described", "Only omitted", "Bounds on omission minus description"], body)
    lines += ["## Outcomes under an assigned contract", "",
              "A repair denotes a failing start that passed after the decision. Preservation denotes a passing "
              "start that still passed. Each cell shows successes over usable starts. Caption conditions lacking "
              "a caller-supplied target are reported as tracking above.", ""]
    body = []
    for week, groups in enumerate(s["functional"], 1):
        for condition, targets in groups.items():
            for target, states in targets.items():
                body.append([week, NAMES[condition], target,
                             *(fraction(states[k]["passed"], states[k]["scored"]) for k in ("repair", "preserve"))])
    table(lines, ["Series", "Condition", "Target", "Defects repaired", "Working starts preserved"], body)
    body = []
    for week, model_stats in enumerate(s["models"], 1):
        for condition, models in model_stats.items():
            for model, v in models.items():
                body.append([week, NAMES[condition], model, fraction(v["passed"], v["complete"])])
    table(lines, ["Series", "Condition", "Requested configuration (low effort)", "Both targets met"], body)
    transfer = s["transfer"]
    lines += ["## Supplementary transfer check", "",
              f"We executed the returned expressions on the original expanded domain of {transfer['domain']:,} "
              f"task–input pairs, disjoint from the first grader and from the displayed examples. Each program "
              f"received the inputs for its task. The two series produced {transfer['programs']} distinct "
              "task-specific expression trees across the described and omitted conditions. "
              f"The supplementary check was specified during collection after {transfer['recorded_after']} "
              "second-series process receipts had been written. The primary grade uses the original finite domain. "
              "[Timestamped note and source hashes](expanded_domain_note.json)", ""]
    table(lines, ["Series", "Rule descriptions", "Usable", "Passed original", "Also passed expanded"],
          [[i, condition, t["valid"], t["passed"], t["retained"]]
           for i, group in enumerate(transfer["totals"], 1) for condition, t in group.items()])
    for series, condition, bid, target, expr, example in transfer["witnesses"]:
        lines.append(f"Series {series}, {condition}, {bid}, {target}, expression `{expr}` failed "
                     f"at {json.dumps(example, sort_keys=True)}.")
    if transfer["witnesses"]:
        lines.append("")
    lines += ["## Block-level outcomes", "",
              "Each row reports the behavior elicited by the first then the second target or value. "
              "QuixBugs targets are ordered upstream then alternative. Caption values are ordered A then B. "
              "Native missing statuses are given explicitly.", ""]
    body = []
    for name, label in NAMES.items():
        for bid in sorted(s["cells"][0][name]):
            pairs = []
            for cohort in s["cells"]:
                choices = cohort[name][bid]
                values = quix.TARGETS if name in ("described", "omitted") else captions.TARGETS
                outcome_field = "implements" if name in ("described", "omitted") else "after"
                pairs.append(" / ".join(choices[v][outcome_field] if choices[v]["status"] == "OK"
                                        else choices[v]["status"] for v in values))
            body.append([label, bid, *pairs])
    table(lines, ["Comparison", "Model, task and start", "First series", "Second series"], body)
    lines += ["The eight caption blocks each cover a different authored task. The four QuixBugs algorithms were "
              "chosen after inspection of the published defects. Each named-versus-omitted contrast also compares "
              "fresh responses. Missing outcomes retain their original assignment and status.", "",
              "Recount offline with `python3 -B -m analysis.week2_report --check`.", ""]
    usage = s["resources"]
    tokens = usage["tokens"]
    lines += [f"The exporter recorded {usage['completed']} completed native processes. "
              f"{usage['usage_records']} include token usage. "
              f"They report {tokens.get('input_tokens', 0):,} input tokens, including "
              f"{tokens.get('cached_input_tokens', 0):,} cached, and {tokens.get('output_tokens', 0):,} output tokens. "
              "The account-wide quota is a separate measurement. The independent recount uses the released "
              "choices, expressions and timestamped records. Verification against an original native stream "
              "requires the private bytes matching its digest.", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=DEFAULT)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = report(verify(args.directory))
    if args.check:
        require((args.directory / "comparison.md").read_text() == output, "Stored comparison differs from the recount")
        print("Paired comparisons across subscription windows verified.")
    else:
        print(output, end="")
