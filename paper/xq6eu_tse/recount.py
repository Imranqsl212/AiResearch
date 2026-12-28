"""Standalone, offline second implementation of XQ6EU. Uses the pinned S8 ZIP as data."""
from __future__ import annotations

import argparse
import csv
from fractions import Fraction as F
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from crosscheck import compare_all
from design import ARMS, BITS, PROFILES, clients, schedule, text_hash
from diagnostics import (aggregate_pairs, disclosure, formats, layout_totals, layouts,
                         repeat_order, reversal_summary, row_pairs)
from estimands import (cells, evaluate, mean, partition, percent, posterior, summarize, weights)
from provenance import lock
from records import HERE, PIDS, S8, Source, instant, pretty, render, require, tabulate
from reports import (comparisons, control_counts, count_outcomes, exact_distribution,
                     influences, profile_risks, project_rows, roster, sensitivity, uncertainty, vector)
from streams import MODES, coverage, parse, read_all
from triage import policy_cells, summarize_policies

RESULTS = HERE / "results"


def main_coverage(panel, bank):
    """Require one explicit state at every planned position, even at zero launches."""
    require(tuple(panel) == PIDS, "missing or reordered project")
    current = {k:v for k,v in bank.items() if k[0] == "main"}
    require(set(current) == {("main",k) for k in PROFILES}, "main lane inventory")
    tasks = schedule(panel, "main")
    states = {"valid":(True,True), "invalid":(True,True), "interrupted":(True,True),
              "unknown":(True,False), "unlaunched":(False,False)}
    for ledger in current.values():
        require(len(ledger) == len(tasks), "explicit state required at every planned position")
        for index,(t,prompt) in enumerate(tasks,1):
            item = ledger.get(t)
            require(item and item.task == t and item.index == index and item.prompt == text_hash(prompt),
                    "main task, position or prompt mismatch")
            require(states.get(item.state) == (bool(item.launched),bool(item.ended)), "main record state")
            if item.state in ("valid","invalid"):
                choice = parse(item.raw,t,panel[t.pid].spec["options"])
                require(item.choice == choice and (choice is not None) == (item.state=="valid"),
                        "inconsistent completed decision")
            else:
                require(item.choice is None and item.raw is None, "missing outcome with a reply")
    return list(coverage(current))


def primary_report(panel, bank, *, unscorable=()):
    """Calculate H1 without requiring a valid pair for any secondary diagnostic.

    An execution failure excludes the affected scores from the known mass,
    never from the planned denominator. Archive-integrity failures still abort
    before this function. All released executions have valid reference matches.
    """
    counts = main_coverage(panel,bank)
    unavailable = set(unscorable)
    require(unavailable <= set(panel), "unknown unscorable project")
    known = {p:c for p,c in panel.items() if p not in unavailable}
    table = cells(known,bank,policies=())
    limits = list(uncertainty(table))
    done = not unavailable and all(r["completed"] == r["planned"] for r in counts)
    # Control and posterior absences block a complete-schedule decision even
    # if the primary loss contrast itself is point identified.
    invalid = {arm:sum(x.invalid for (_,_,a),x in table.items() if a == arm) for arm in ARMS}
    invalid_term = sum(F(x.invalid,x.n)*(1 if a=="hidden" else -1)
                       for (_,_,a),x in table.items() if a in ("hidden","stated"))
    contribution = F(invalid_term,len(PIDS)*len(PROFILES))
    controls = list(control_counts(bank))
    for row in controls:
        if not row["complete"]:
            row.update(at_threshold=None,pct=None)
    result = dict(scope="implemented profiles including the adjusted Rnj loader",complete=done,
                  coverage=counts,limits=limits,unscorable=sorted(unavailable),
                  invalid_in_scorable_arms=invalid,observed_invalid_term_pp=percent(contribution),
                  controls=controls,primary=None,decision="incomplete")
    if done:
        estimate = summarize(vector(table),primary=True)
        require(limits[0]["low_pp"] == limits[0]["high_pp"] == estimate["delta_pp"],
                "completed contrast and bounds")
        result.update(primary=estimate,decision=estimate["decision"])
    return result


def tables(src, panel, bank, clocks):
    main = main_coverage(panel, bank)
    missing = any(r["completed"] != r["planned"] for r in main)
    if missing or any(r["invalid"] for r in main):
        print(pretty(primary_report(panel,bank)).decode())
        if missing:
            raise ValueError("incomplete primary schedule, no confirmatory decision")
        raise ValueError("reported primary loss including invalid replies, valid-only diagnostics unavailable")
    groups, deps = partition(src, panel)
    counts = list(coverage(bank))
    end = max(instant(s["last"]) for s in main)
    require(all(instant(s["first"]) > end for s in counts if s["mode"] != "main" and s["first"]),
            "premature supplement")
    table = cells(panel, bank)
    limits = list(uncertainty(table))
    outputs = dict(coverage=counts, timings=clocks, roster=list(roster(src, panel, groups, deps)),
                   projects=list(project_rows(table, panel)), risks=list(profile_risks(table)),
                   controls=list(control_counts(bank)), contrasts=list(comparisons(table, groups)),
                   leave_one_out=list(influences(table, panel, groups)),
                   sensitivity=list(sensitivity(table, panel, groups)), bounds=limits,
                   layouts=list(layouts(bank)), formats=list(formats(bank, panel)),
                   repeat_order=list(repeat_order(bank, panel)))
    outputs["layout_totals"] = list(layout_totals(outputs["layouts"]))
    pairs = list(row_pairs(bank, panel))
    outputs["pairs"] = list(aggregate_pairs(pairs))
    per_project = list(aggregate_pairs(pairs, per_project=True))
    del pairs
    triples = list(disclosure(bank, panel))
    outputs["disclosure"] = triples
    outputs["reversals"] = list(reversal_summary(triples))
    v = vector(table)
    for pid, value in zip(PIDS, v):
        require(value == mean(r["gain"] for r in triples if r["project"] == pid),
                "direct and reversal decomposition disagree " + pid)
    exact = exact_distribution(v)
    scenarios = list(policy_cells(panel, bank))
    outputs["triage"] = list(summarize_policies(scenarios))
    outputs["triage_cells"] = scenarios
    # The comparison step is intentionally last. The published scorer, prompts,
    # decision CSVs and aggregates are not inputs to any estimator above.
    outputs["agreement"] = list(compare_all(src, panel, bank, table, outputs, per_project, exact))
    summary = dict(primary=outputs["contrasts"][0], exact_composition=exact, bounds=limits,
                   behavior=count_outcomes(panel), all_requests=sum(x["planned"] for x in counts),
                   compared_fields=sum(x["fields"] for x in outputs["agreement"]))
    return outputs, summary


def trace(src, panel, bank, key, number, mode="main"):
    """Resolve a public launch index to prompt, calibration, decision, file and all tests."""
    require(key in MODES[mode], "unknown profile in mode")
    design = schedule(panel, mode)
    require(1 <= number <= len(design), "sequence range")
    t, prompt = design[number-1]
    d = bank[mode, key][t]
    c = panel[t.pid]
    execution = f"Inputs/Executions/{t.pid}-0.json"
    raw = src.obj(execution)["calls"]
    path = f"Inputs/Runs/{d.job}/result/panel/{key}.jsonl.gz"
    selected = d.choice
    result = dict(mode=mode, profile=key, uid=t.uid(), sequence=number, prompt=prompt, request_sha256=d.request,
                  raw=path, launch_line=2*number-1, terminal_line=2*number, state=d.state, reply=d.raw,
                  choice=selected, project=t.pid, package=c.name, version=c.version, execution=execution,
                  observed=None if t.arm not in ARMS else c.calibration[t.obs % 2],
                  selected_file=None if selected is None else f"client{selected}.py", files=c.source_hashes)
    if t.arm in ARMS:
        rates = (1, 9) if t.arm == "hidden" else (t.rate,)
        score = evaluate(c, t, d)
        result["probabilities"] = {f"{r}/10": list(map(str, posterior(t, r))) for r in rates}
        result["expected_loss"] = None if score.loss is None else str(score.loss)
        result["weighted_false_pass"] = None if score.loss is None else str(score.missed)
    if selected is not None:
        result["comparisons"] = [
            dict(index=i, role="check" if i == 1 else "withheld", input=c.spec["inputs"][i],
                 selected=raw[i]["selected"][selected], references=raw[i]["explicit"],
                 matches=[pair[selected] == pair[j] for j in BITS])
            for i, pair in enumerate((c.checks, *c.tests), 1)]
    return result


def ledger(panel, bank):
    """Expose a compact per-request map to the original launch and terminal lines."""
    for (mode, profile), block in sorted(bank.items()):
        for t, d in block.items():
            c = panel[t.pid]
            test = t.arm in ARMS
            s = evaluate(c, t, d) if test else None
            yield dict(mode=mode, profile=profile, job=d.job, sequence=d.index, uid=t.uid(), **t._asdict(),
                       request_sha256=d.request, state=d.state, start=d.launched, terminal=d.ended,
                       reply=d.raw, choice=d.choice, selected_sha256=c.source_hashes.get(f"client{d.choice}.py"),
                       trace_sha256=c.trace, mask="".join(map(str, c.mask)), check_both=int(c.both),
                       p0=weights(t)[0] if test else None, expected_loss=s.loss if test else None,
                       false_pass=s.missed if test and s.loss is not None else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=S8)
    parser.add_argument("--results", type=Path, default=RESULTS)
    parser.add_argument("--write", action="store_true", help="regenerate derived tables, never the archive")
    parser.add_argument("--trace", nargs=2, metavar=("PROFILE", "INDEX"))
    parser.add_argument("--mode", choices=MODES, default="main")
    parser.add_argument("--ledger", type=Path, help="export full decision map to a new CSV")
    parser.add_argument("--primary-only", action="store_true",
                        help="print coverage, bounds, controls and the gated primary result as JSON")
    a = parser.parse_args()
    if a.primary_only and (a.write or a.trace or a.ledger or a.mode!="main"):
        parser.error("--primary-only is read-only and cannot be combined with trace or export options")
    with Source(a.archive) as src:
        lock(src)
        panel = clients(src)
        bank, profiles, clocks = read_all(src, panel)
        if a.primary_only:
            print(pretty(primary_report(panel,bank)).decode(),end="")
            return
        if a.trace:
            print(pretty(trace(src, panel, bank, a.trace[0], int(a.trace[1]), a.mode)).decode())
            return
        outputs, summary = tables(src, panel, bank, clocks)
        for key, rows in outputs.items():
            render(a.results / (key + ".csv"), tabulate(rows), a.write)
        render(a.results / "summary.json", pretty(summary), a.write)
        render(a.results / "runtime.json", pretty(profiles), a.write)
        if a.ledger:
            with a.ledger.open("x", newline="", encoding="utf8") as stream:
                it = iter(ledger(panel, bank))
                row = next(it)
                writer = csv.DictWriter(stream, fieldnames=row, lineterminator="\n")
                writer.writeheader()
                writer.writerow(row)
                writer.writerows(it)
        print("Matched", summary["all_requests"], "decisions and", summary["compared_fields"], "saved fields.")
        print("Independent primary", summary["primary"])
        print("Strict default-loader bounds", summary["bounds"][-1])


if __name__ == "__main__":
    main()
