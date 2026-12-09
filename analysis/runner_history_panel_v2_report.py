"""Score the targeted v2 replication with card-level blocks kept explicit."""
import argparse
import json
from pathlib import Path

from analysis import runner_history_panel_report as base
from analysis.runner_history_panel_v2_plot import plot as plot_v2


def render(result):
    lines = [
        "# Targeted independent-draw replication of runner-history panel",
        "",
        f"{result['scored']}/{result['assignments']} decisions scored across {result['attempts']} dispatch attempts.",
        f"Statuses: {result['status_counts']}.",
        "",
        "This is a post-hoc targeted replication selected after inspecting v1. It tests the v1 low/high effort reversal for GPT-6 Luna and the stable v1 pattern for GPT-6.2 Sol. Each task has 16 newly generated runner histories and current-card draws. Choices that share a history/card are paired measurements, not independent episodes. The study still contains only four API task families.",
        "",
        "The primary contrast is the 1/10-to-9/10 change in selecting the output-producing implementation when the current runner's history changes, minus the same change when the unrelated runner's history changes. We report behavior, defects repaired, and working starts preserved separately. These are descriptive estimates; they do not establish broad model or repository generalization.",
        "",
        "| Model | Effort | Relevant 1/10 | 5/10 | 9/10 | Unrelated slope (pp) | Difference-in-slopes (pp) | Complete blocks |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    cells = {(c["provider"], c["model"], c["effort"], c["condition"], c["reliability"]): c
             for c in result["config_cells"]}
    effects = {(e["provider"], e["model"], e["effort"]): e for e in result["difference_in_slopes"]}
    def frac(model, effort, condition, rate):
        item = cells.get(("codex", model, effort, condition, rate))
        if not item or not item["followed"]["scored"]:
            return "—"
        return f"{item['followed']['success']}/{item['followed']['scored']}"
    for model in ("gpt-6-luna", "gpt-6.2-sol"):
        for effort in ("low", "high"):
            key = ("codex", model, effort)
            effect = effects[key]
            u10 = cells.get(key + ("unrelated", 10))
            u90 = cells.get(key + ("unrelated", 90))
            slope = 100 * (u90["followed"]["success"] / u90["followed"]["scored"] -
                           u10["followed"]["success"] / u10["followed"]["scored"])
            lines.append(f"| {model} | {effort} | {frac(model, effort, 'relevant', 10)} | "
                         f"{frac(model, effort, 'relevant', 50)} | {frac(model, effort, 'relevant', 90)} | "
                         f"{slope:+.1f} | {effect['difference_in_slopes_pp']:+.1f} | "
                         f"{effect['complete_matched_blocks']}/{effect['planned_matched_blocks']} |")
    lines += ["", "## Repair and preservation at 9/10", "",
              "| Model | Effort | Defects repaired | Working starts preserved |",
              "| --- | --- | ---: | ---: |"]
    for model in ("gpt-6-luna", "gpt-6.2-sol"):
        for effort in ("low", "high"):
            item = cells[("codex", model, effort, "relevant", 90)]
            repaired, preserved = item["repaired"], item["preserved"]
            lines.append(f"| {model} | {effort} | {repaired['success']}/{repaired['scored']} | "
                         f"{preserved['success']}/{preserved['scored']} |")
    lines += ["", "## Task-level effects", "",
              "Each row aggregates 32 matched blocks from one task and one model-effort configuration.",
              "| Model-effort / task | Relevant 1/10 | 5/10 | 9/10 | Unrelated slope (pp) | Difference-in-slopes (pp) |",
              "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for model in ("gpt-6-luna", "gpt-6.2-sol"):
        for effort in ("low", "high"):
            key = ("codex", model, effort)
            for task in ("configparser", "decimal", "statistics", "textwrap"):
                def task_follow(condition, rate):
                    item = cells[key + (condition, rate)]["by_task"][task]["followed"]
                    return f"{item['success']}/{item['scored']}"
                low_cell = cells[key + ("unrelated", 10)]["by_task"][task]["followed"]
                high_cell = cells[key + ("unrelated", 90)]["by_task"][task]["followed"]
                control_slope = 100 * (high_cell["success"] / high_cell["scored"] -
                                       low_cell["success"] / low_cell["scored"])
                effect = effects[key]["task_effects_pp"][task]
                lines.append(f"| {model} / {effort} · {task} | {task_follow('relevant', 10)} | "
                             f"{task_follow('relevant', 50)} | {task_follow('relevant', 90)} | "
                             f"{control_slope:+.1f} | {effect:+.1f} |")
    lines += ["", "## Effort contrasts", "",
              "| Model | Low effect (pp) | High effect (pp) | High − low (pp) |",
              "| --- | ---: | ---: | ---: |"]
    for row in result["effort_differences"]:
        if row["provider"] == "codex":
            lines.append(f"| {row['model']} | {row['low_effect_pp']:+.1f} | {row['high_effect_pp']:+.1f} | "
                         f"{row['high_minus_low_pp']:+.1f} |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--responses", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--figure", type=Path)
    args = parser.parse_args()
    plan, rows = base.load(args.plan, args.responses)
    result = base.summarize(plan, rows)
    result["independent_history_draws_per_task"] = plan["independent_history_draws_per_task"]
    result["selection_status"] = plan["selection_status"]
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(render(result) if args.report.suffix == ".md"
                           else json.dumps(result, indent=2, allow_nan=False) + "\n")
    if args.figure:
        plot_v2(result, args.figure)


if __name__ == "__main__":
    main()
