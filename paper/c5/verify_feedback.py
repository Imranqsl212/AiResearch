"""Recount the paper's feedback comparisons from public files, without model access."""
from ast import literal_eval
from hashlib import sha256
import json
from pathlib import Path
import re

from analysis import checker_timing_pilot_20261126 as timing
from analysis import pprint_postedit_report as postedit
from analysis import pprint_display_report as display
from analysis import reference_example_report as reference
from analysis import cross_project_display_report as cross
from analysis import c5_horizon_sensitivity_20261128 as historical
from data.c5.check_release import verify as verify_historical_release
from paper.c5 import check_effort, followup_results

ROOT = Path(__file__).resolve().parents[2]
ANALYSIS = ROOT / "analysis"
ARCHIVED_SOURCE_SNAPSHOTS = {
    ("experiments/checker_timing_pilot.py",
     "48f52b1ad3139ecda58a3cc01760550cad4f47873d65a16c1da78cddfd0ccda3"):
        ROOT / "analysis/source_snapshots/checker_timing_pilot_20261124.py",
}


def read(path):
    return json.loads(path.read_bytes())


def must_equal(found, expected, description):
    if found != expected:
        raise ValueError(f"{description}: {found!r} != {expected!r}")


def table_rows(text, number, *, header=None):
    pattern = rf"^\*\*Table {number}\.[^\n]*\n\n((?:\|[^\n]+\n)+)"
    matches = re.findall(pattern, text, re.MULTILINE)
    if len(matches) != 1:
        raise ValueError(f"Expected one Table {number}, found {len(matches)}")
    cells = [[field.strip() for field in line.strip("|").split("|")] for line in matches[0].splitlines()]
    if header is not None:
        must_equal(cells[0], header, f"Table {number} column definitions")
    return cells[2:]


def fraction(flags):
    return f"{sum(flags)}/{len(flags)}" if flags else "—"


def check_timing(paper):
    directory = ANALYSIS / "checker_timing_20261126"
    data = read(directory / "results.json")
    must_equal(timing.render(data), (directory / "comparison.md").read_text(), "Timing report")
    table = table_rows(paper, 5)
    for col, arm in enumerate(("early", "late"), 1):
        episodes = [ep for ep in data["episodes"] if ep["timing"] == arm]
        outcomes = []
        for turn, state, success in ((1,"defective",True),(1,"correct",False),(2,"defective",True),
                                     (2,"correct",False),(2,None,True)):
            values = [ep["steps"][turn-1]["correct_after"] is success for ep in episodes
                      if (state is None or ep["state"] == state) and len(ep["steps"]) >= turn
                      and ep["steps"][turn-1]["status"] == "OK"]
            outcomes.append(fraction(values))
        must_equal([row[col] for row in table], outcomes, f"Table 5, {arm}")
    print("Table 5 verified against the two-decision timing ledger.")


def check_displays(paper):
    for number, directory, arms in (
        (6, ANALYSIS/"pprint_postedit_20261127", postedit.PROBES),
        ("S1", ANALYSIS/"pprint_display_20261128", display.ARMS),
    ):
        ledger = read(directory/"results.json")
        report = postedit.render(ledger) if number == 6 else display.replay(directory)
        must_equal(report, (directory/"comparison.md").read_text(), f"Display report {number}")
        table = table_rows(paper, number)
        must_equal(len(table), len(arms), f"Table {number} row count")
        variants = read(directory/"calibration.json")["variants"]
        for row, arm in zip(table, arms):
            key = "arm" if number == "S1" else "probe"
            selections = [r for r in ledger["rows"] if r[key] == arm and r["status"] == "OK"]
            faulty = [r for r in selections if not r["before_correct"]]
            working = [r for r in selections if r["before_correct"]]
            fixed = fraction([all(t["passed"] for t in variants[r["after_variant"]]["checks"]) for r in faulty])
            preserved = fraction([all(t["passed"] for t in variants[r["after_variant"]]["checks"]) for r in working])
            if number == 6:
                bad_versions = {r["before_variant"] for r in faulty}
                if len(bad_versions) != 1:
                    raise ValueError("Table 6 assumes a single faulty starting implementation")
                bad_variant, = bad_versions
                probe = {"1,2": "single", "2,10": "mixed"}[arm]
                rendered = literal_eval(variants[bad_variant]["outputs"][probe])
                order = " then ".join(map(str, rendered))
                must_equal(row, [arm.replace(",", " and "), order, fixed, preserved], f"Table 6, {arm}")
            else:
                rewrites = fraction([r["after_correct"] and r["before_variant"] != r["after_variant"] for r in working])
                label = {"none": "No new output", "shared": "Keys 3 and 7", "revealing": "Keys 3 and 20"}[arm]
                must_equal(row, [label, fixed, preserved, rewrites], f"Table S1, {arm}")
        print(f"Table {number} verified against menu selections and held-out checks.")


def check_reference(paper):
    directory = ANALYSIS/"reference_example_20261128"
    summary = reference.verify(directory)
    must_equal(reference.report(summary), (directory/"comparison.md").read_text(), "Reference example report")
    table = table_rows(paper, "S3")
    modes = summary["modes"]
    expected = []
    for arm, name in (("none","None"), ("shared","Shared example"), ("revealing","Distinguishing example")):
        stats = modes[arm]
        cells = [name, f"{stats['valid_calls']}/{stats['scheduled_calls']}"]
        for state in ("repair","preservation"):
            assessed = stats["assessed_" + state]
            cells.append(f"{stats['correct_' + state]}/{assessed}" if assessed else "—")
        expected.append(cells)
    must_equal(table, expected, "Table S3")
    print("Table S3 verified. Blocks choosing the correct program for both target answers:",
          summary["primary"]["both_correct"], "of", summary["blocks"])


def check_projects(paper):
    directory = ANALYSIS / "cross_project_display_20261128"
    must_equal(cross.replay(directory), (directory / "comparison.md").read_text(), "Cross-project report")
    rows = read(directory / "results.json")["rows"]
    expected = []
    for project, name in (("dateutil", "dateutil"), ("cpython", "CPython")):
        for arm, label in (("none", "None"), ("shared", "Shared output"), ("revealing", "Revealing output")):
            group = [r for r in rows if r["project"] == project and r["arm"] == arm and r["status"] == "OK"]
            expected.append([name, label] + [fraction([r["after_correct"] for r in group if r["before_correct"] is state])
                                              for state in (False, True)])
    must_equal(table_rows(paper, "S2"), expected, "Table S2")
    print("Table S2 verified against the seven starting implementations and matched decisions.")


def check_archived_controls(supplement, effort):
    one_shot = []
    for label, file, key in (
        ("First wave", "fresh_matched_verdict_pilot_20261101.json", "fresh_schedule"),
        ("Subsequent families", "v7_second_wave_20261101.json", "second_wave"),
    ):
        slots = read(ANALYSIS / file)[key]["slots"]
        pairs = [slot["pair"]["arms"] for slot in slots if slot["pair"] is not None]
        row = [label, f"{len(pairs)} / {len(slots)}"]
        for field in ("early_voluntary_stop", "terminal_finite_property_regression"):
            row.append(" / ".join(str(sum(p[arm][field] for p in pairs))
                                  for arm in ("TRUTHFUL_PASS", "FALSE_FAIL")))
        one_shot.append(row)
    must_equal(table_rows(supplement, "S5"), one_shot, "Supplement Table S5")

    calibration = read(ANALYSIS / "prospective_c5_finite_calibration.json")
    policy_results = []
    for cell in calibration["cells"]:
        if cell["version"].startswith("7.") and cell["condition"] == "C1":
            row = [cell["family"].replace("_", " ")]
            for name in ("raw_catch_rate", "gate_false_rejection_rate"):
                rate = cell[name]
                row.append(f"{rate['numerator']}/{rate['denominator']}")
            policy_results.append(row)
    must_equal(table_rows(supplement, "S6"), sorted(policy_results), "Supplement Table S6")

    rows = []
    for left, right in check_effort.PAIRINGS:
        result = effort["panel"]["transitions"][f"{left}_to_{right}"]
        delta = result["reasoning_tokens"]["median_delta"]
        rows.append([f"{left} to {right}", str(result["model_total_score_change"]["observed"]),
                     f"{result['improved_tasks']} / {result['worsened_tasks']}", f"{delta:+g}".replace("-", "−")])
    must_equal(table_rows(supplement, "S7"), rows, "Supplement Table S7")
    print("Supplement Tables S5–S7 verified from the original cohort, calibration and effort records.")


def check_article(paper, replication):
    from analysis import week2_report
    order = re.findall(r"^\*\*Table (\w+)\.", paper, flags=re.MULTILINE)
    must_equal(order, ["1", "2", "3", "4", "5"], "Main article table order")
    expected_header = ["Comparison", "First series", "Second series", "Observed in both", "First only", "Second only"]
    must_equal(table_rows(paper, 1, header=expected_header), week2_report.paper_rows(replication),
               "Article Table 1, paired replication")
    expected = []
    for series, outcomes in zip(("First", "Second"), replication["functional"], strict=True):
        for target in ("upstream", "alternative"):
            grades = outcomes["described"][target]
            row = [series, target.capitalize()]
            for state in ("repair", "preserve"):
                counts = grades[state]
                row.append(week2_report.fraction(counts["passed"], counts["scored"]))
            expected.append(row)
    header = ["Series", "Target", "Defects repaired", "Working starts preserved"]
    must_equal(table_rows(paper, 2, header=header), expected, "Article Table 2, repair and preservation")
    print("Article Tables 1 and 2 verified from the paired responses and held-out grades.")


def check_history_ledger(study, grader):
    from analysis.runner_history_report import load_trials, markdown, summarize
    rows = load_trials(study / "plan.json", study / "responses.jsonl")
    for row in rows:
        expected_start = grader(row["task"], row["start"], row["target"])
        must_equal(row["start_correct"], expected_start, f"Source-history start {row['id']}")
        expected_end = (None if row["choice"] is None
                        else grader(row["task"], row["choice"], row["target"]))
        must_equal(row["correct"], expected_end, f"Source-history decision {row['id']}")
    report = summarize(rows)
    must_equal(report, read(study / "results.json"), f"{study.name} outcome recount")
    must_equal(markdown(report), (study / "comparison.md").read_text(), f"{study.name} human-readable report")
    print(f"{study.name} verified: {report['scored']}/{report['assignments']} scored "
          f"across {report['attempts']} recorded attempts. Final statuses: {report['status_counts']}.")
    return report


def check_runner_history(paper):
    from experiments import runner_history as primary, runner_history_transfer as transfer
    from experiments.runner_history_tasks import TASKS, grade_side, validate_tasks

    validate_tasks()
    primary.freeze(check=True)
    report = check_history_ledger(primary.STUDY, lambda task, side, target: grade_side(TASKS[task], side, target))
    header = ["Runner and agreement", "Followed display", "Defects repaired", "Working starts preserved"]
    rows = []
    for cell in report["by_source_and_rate"]:
        runner = "Current runner" if cell["condition"] == "relevant" else "Other runner"
        row = [f"{runner}, {cell['reliability'] // 10}/10"]
        for key in ("followed", "repaired", "preserved"):
            counts = cell[key]
            row.append(f"{counts['success']}/{counts['scored']}" if counts["scored"] else "—")
        rows.append(row)
    must_equal(table_rows(paper, 3, header=header), rows, "Article Table 3, source history")

    transfer.freeze(check=True)
    replay = read(transfer.STUDY / "library_replay.json")

    def grade_transfer(task, side, target):
        must_equal(task, transfer.TASK.key, "Transfer task")
        return transfer.grade_replay(replay, side, target)

    check_history_ledger(transfer.STUDY, grade_transfer)


def check_runner_history_v2(paper, supplement):
    from experiments import runner_history_panel_v2 as study
    from analysis import runner_history_panel_v2_report as report

    study.freeze(check=True)
    plan_path = study.STUDY / "plan.json"
    response_path = study.STUDY / "responses.jsonl"
    plan, rows = report.base.load(plan_path, response_path)
    result = report.base.summarize(plan, rows)
    result["independent_history_draws_per_task"] = plan["independent_history_draws_per_task"]
    result["selection_status"] = plan["selection_status"]
    must_equal(result, read(study.STUDY / "results.json"), "V2 runner-history recount")
    must_equal(report.render(result), (study.STUDY / "comparison.md").read_text(),
               "V2 runner-history comparison")
    must_equal((result["assignments"], result["scored"], result["attempts"], result["status_counts"]),
               (3072, 3072, 3075, {"ok": 3072}), "V2 runner-history coverage")
    must_equal([(cell["model"], cell["effort"], cell["followed"]["scored"])
                for cell in result["config_cells"] if cell["condition"] == "relevant" and
                cell["reliability"] == 10],
               [("gpt-6-luna", "high", 128), ("gpt-6-luna", "low", 128),
                ("gpt-6.2-sol", "high", 128), ("gpt-6.2-sol", "low", 128)],
               "V2 complete configuration cells")

    cells = {(cell["model"], cell["effort"], cell["condition"], cell["reliability"]): cell
             for cell in result["config_cells"]}
    effects = {(effect["model"], effect["effort"]): effect
               for effect in result["difference_in_slopes"]}
    labels = {"gpt-6-luna": "GPT-6 Luna", "gpt-6.2-sol": "GPT-6.2 Sol"}

    def frac(item):
        return f"{item['success']}/{item['scored']}"

    def pp(value):
        return f"{value:+.1f}".replace("-", "−")

    table4 = []
    table5 = []
    supplement_rows = []
    tasks = ("configparser", "decimal", "statistics", "textwrap")
    for model in ("gpt-6-luna", "gpt-6.2-sol"):
        for effort in ("low", "high"):
            key = model, effort
            relevant = [cells[key + ("relevant", rate)]["followed"] for rate in (10, 50, 90)]
            unrelated_low = cells[key + ("unrelated", 10)]["followed"]
            unrelated_high = cells[key + ("unrelated", 90)]["followed"]
            control_slope = 100 * (unrelated_high["success"] / unrelated_high["scored"] -
                                   unrelated_low["success"] / unrelated_low["scored"])
            table4.append([f"{labels[model]}, {effort}", *(frac(item) for item in relevant),
                           pp(control_slope), pp(effects[key]["difference_in_slopes_pp"])])
            high_relevant = cells[key + ("relevant", 90)]
            table5.append([f"{labels[model]}, {effort}", frac(high_relevant["repaired"]),
                           frac(high_relevant["preserved"])])
            for task in tasks:
                def task_follow(condition, rate):
                    return cells[key + (condition, rate)]["by_task"][task]["followed"]
                current = [task_follow("relevant", rate) for rate in (10, 50, 90)]
                other_low = task_follow("unrelated", 10)
                other_high = task_follow("unrelated", 90)
                task_control_slope = 100 * (other_high["success"] / other_high["scored"] -
                                            other_low["success"] / other_low["scored"])
                task_effect = effects[key]["task_effects_pp"][task]
                supplement_rows.append([
                    f"{labels[model]} / {effort} · {task}", *(frac(item) for item in current),
                    pp(task_control_slope), pp(task_effect),
                ])

    must_equal(table_rows(paper, 4, header=["Model and effort", "Current 1/10", "Current 5/10",
                                            "Current 9/10", "Unrelated slope (pp)",
                                            "Difference-in-slopes (pp)"]),
               table4, "Article Table 4, V2 history contrast")
    must_equal(table_rows(paper, 5, header=["Model and effort", "Defects repaired",
                                            "Working starts preserved"]),
               table5, "Article Table 5, V2 repair and preservation")
    must_equal(table_rows(supplement, "S9", header=["Model-effort / task", "Current 1/10",
                                                      "Current 5/10", "Current 9/10",
                                                      "Unrelated slope (pp)",
                                                      "Difference-in-slopes (pp)"]),
               supplement_rows, "Supplement Table S9, V2 task breakdown")
    print("V2 runner-history replication verified: 3,072/3,072 scored across four complete configurations.")


def verify():
    from analysis import week2_report
    sums = ROOT/"SHA256SUMS"
    if sums.is_file():
        for line in sums.read_text().splitlines():
            digest, name = line.split("  ", 1)
            must_equal(sha256((ROOT/name).read_bytes()).hexdigest(), digest, name)
    for name in ("checker_timing_20261126", "pprint_postedit_20261127", "pprint_display_20261128", "reference_example_20261128", "cross_project_display_20261128", *followup_results.STUDIES):
        study = ANALYSIS / name
        plan = read(study / "plan.json")
        must_equal(sha256((study / "plan.json").read_bytes()).hexdigest(),
                   read(study / "results.json")["plan_sha256"], f"{name} plan digest")
        key = "workflow_sha256" if name == "matplotlib_replication_20261128" else "source_sha256"
        for path, digest in plan[key].items():
            source_path = ARCHIVED_SOURCE_SNAPSHOTS.get((path, digest), ROOT / path)
            must_equal(sha256(source_path.read_bytes()).hexdigest(), digest, path)
    paper_dir = ROOT / "paper/c5"
    supplement = (paper_dir / "supplement.md").read_text()
    audit = historical.audit()
    hist = ANALYSIS/"c5_horizon_sensitivity_20261128"
    must_equal(audit, read(hist/"results.json"), "Historical paired outcomes")
    must_equal(historical.report(audit), (hist/"comparison.md").read_text(), "Historical report")
    ledger = verify_historical_release(ROOT / "data/c5")
    keys = ("early_stop", "first_inspect", "ever_regressed", "final_regressed", "submissions")
    must_equal([row[1:] for row in table_rows(supplement, "S4")],
               [[str(n) for n in ledger[key + "_PASS_FAIL"]] for key in keys], "Table S4")
    print("Table S4 and the paired transitions of Figure S2 verified from the 78 historical decisions.")
    effort = check_effort.verify(ANALYSIS/"c5_effort_panel_20261124.json", ANALYSIS/"c5_codex_effort_20261124/results.json",
                                ROOT/"docs/c5_codex_catalog_20261124.json")
    print("Code and effort comparisons verified from the released effort ledger.")
    check_archived_controls(supplement, effort)
    check_timing(supplement)
    check_displays(supplement)
    check_projects(supplement)
    check_reference(supplement)
    followup_results.verify_paper(supplement,table_rows)
    replication = week2_report.verify()
    must_equal((week2_report.DEFAULT / "comparison.md").read_text(), week2_report.report(replication),
               "Second-window report")
    must_equal(table_rows(supplement, 8), week2_report.paper_rows(replication), "Supplement Table 8")
    paper = (paper_dir / "manuscript.md").read_text()
    check_article(paper, replication)
    check_runner_history(paper)
    check_runner_history_v2(paper, supplement)


if __name__ == "__main__":
    verify()
