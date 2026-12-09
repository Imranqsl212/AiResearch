"""Score and summarize the frozen multi-model runner-history panel."""
import argparse
import hashlib
import json
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

CONDITIONS = ("relevant", "unrelated")
RATES = (10, 50, 90)


def load(plan_path, responses_path):
    plan_bytes = plan_path.read_bytes()
    plan_hash = hashlib.sha256(plan_bytes).hexdigest()
    plan = json.loads(plan_bytes)
    trials = plan["trials"]
    expected = {row["id"]: row for row in trials}
    if len(expected) != len(trials):
        raise ValueError("Duplicate ID in frozen panel")
    latest = {}
    attempts = Counter()
    for line in responses_path.read_text().splitlines():
        if not line.strip():
            continue
        response = json.loads(line)
        trial = expected.get(response.get("id"))
        if trial is None:
            raise ValueError(f"Response absent from roster: {response.get('id')}")
        if response.get("plan_sha256") != plan_hash:
            raise ValueError(f"Wrong roster hash for {trial['id']}")
        for field in ("provider", "model", "effort", "prompt_sha256"):
            if response.get(field) != trial[field]:
                raise ValueError(f"Mismatched {field} for {trial['id']}")
        old = latest.get(trial["id"])
        if old and old["status"] == "ok":
            raise ValueError(f"Duplicate successful response for {trial['id']}")
        latest[trial["id"]] = response
        attempts[trial["id"]] += 1

    rows = []
    for trial in trials:
        response = latest.get(trial["id"], {})
        status = response.get("status", "missing")
        choice = None
        if status == "ok":
            answer = response.get("response")
            answer = answer.strip() if isinstance(answer, str) else ""
            if answer in ("KEEP", "SWITCH"):
                choice = trial["start"] if answer == "KEEP" else ({"A": "B", "B": "A"}[trial["start"]])
            else:
                status = "invalid_response"
        rows.append({
            **{key: value for key, value in trial.items() if key != "prompt"},
            "status": status, "choice": choice,
            "attempts": int(response.get("attempt", attempts[trial["id"]])),
            "reported_models": response.get("reported_models", []),
            "followed": choice == trial["producer"] if choice else None,
            "correct": choice == trial["target"] if choice else None,
            "start_correct": trial["start"] == trial["target"],
        })
    return plan, rows


def frac(values, planned=None):
    known = [value for value in values if value is not None]
    return {"success": sum(known), "scored": len(known), "planned": len(values) if planned is None else planned}


def summarize(plan, rows):
    by_config_cell = defaultdict(list)
    by_config = defaultdict(list)
    statuses = Counter()
    total_attempts = 0
    for row in rows:
        config = row["provider"], row["model"], row["effort"]
        by_config[config].append(row)
        by_config_cell[config + (row["condition"], row["reliability"])].append(row)
        statuses[row["status"]] += 1
        total_attempts += row["attempts"]

    cells = []
    for key, group in sorted(by_config_cell.items()):
        provider, model, effort, condition, reliability = key
        cells.append({
            "provider": provider, "model": model, "effort": effort,
            "condition": condition, "reliability": reliability,
            "followed": frac([row["followed"] for row in group]),
            "repaired": frac([row["correct"] for row in group if not row["start_correct"]]),
            "preserved": frac([row["correct"] for row in group if row["start_correct"]]),
            "by_task": {
                task: {
                    "followed": frac([row["followed"] for row in group if row["task"] == task]),
                    "repaired": frac([row["correct"] for row in group if row["task"] == task and not row["start_correct"]]),
                    "preserved": frac([row["correct"] for row in group if row["task"] == task and row["start_correct"]]),
                }
                for task in sorted({row["task"] for row in group})
            },
        })

    blocks = defaultdict(dict)
    for row in rows:
        key = (row["provider"], row["model"], row["effort"], row["task"],
               row["replicate"], row["start"], row["target"])
        cell = row["condition"], row["reliability"]
        if cell in blocks[key]:
            raise ValueError(f"Duplicate matched cell {key} {cell}")
        blocks[key][cell] = row["followed"]

    configs = sorted({(row["provider"], row["model"], row["effort"]) for row in rows})
    effects = []
    for provider, model, effort in configs:
        config = provider, model, effort
        group = [(key, block) for key, block in blocks.items() if key[:3] == config]
        complete = []
        for key, block in group:
            needed = [(condition, rate) for condition in CONDITIONS for rate in (10, 90)]
            if all(block.get(key) is not None for key in needed):
                complete.append((key, block))
        block_effects = []
        for key, block in complete:
            delta = ((int(block["relevant", 90]) - int(block["relevant", 10]))
                     - (int(block["unrelated", 90]) - int(block["unrelated", 10])))
            block_effects.append({
                "task": key[3], "replicate": key[4], "start": key[5], "target": key[6],
                "difference_in_slopes": delta,
            })
        per_task = defaultdict(list)
        for block in block_effects:
            per_task[block["task"]].append(block["difference_in_slopes"])
        resolved = sorted({name for row in by_config[config] for name in row["reported_models"]})
        effects.append({
            "provider": provider, "model": model, "effort": effort,
            "planned_matched_blocks": len(group), "complete_matched_blocks": len(complete),
            "reported_models": resolved,
            "matched_block_effects": block_effects,
            "difference_in_slopes_pp": (
                100 * sum(block["difference_in_slopes"] for block in block_effects) / len(block_effects)
                if block_effects else None
            ),
            "task_effects_pp": {
                task: 100 * sum(values) / len(values)
                for task, values in sorted(per_task.items())
            },
        })

    config_index = {(row["provider"], row["model"], row["effort"]): row for row in effects}
    effort_differences = []
    for provider, model in sorted({(source, name) for source, name, _ in configs}):
        low = config_index.get((provider, model, "low"))
        high = config_index.get((provider, model, "high"))
        default = config_index.get((provider, model, "default"))
        effort_differences.append({
            "provider": provider, "model": model,
            "low_effect_pp": low["difference_in_slopes_pp"] if low else None,
            "high_effect_pp": high["difference_in_slopes_pp"] if high else None,
            "default_effect_pp": default["difference_in_slopes_pp"] if default else None,
            "high_minus_low_pp": (
                high["difference_in_slopes_pp"] - low["difference_in_slopes_pp"]
                if low and high and low["difference_in_slopes_pp"] is not None
                and high["difference_in_slopes_pp"] is not None else None
            ),
        })
    return {
        "design": plan["design"], "plan_sha256": hashlib.sha256((json.dumps(plan,ensure_ascii=False,indent=2)+"\n").encode()).hexdigest(),
        "assignments": len(rows), "scored": sum(row["choice"] is not None for row in rows),
        "attempts": total_attempts, "status_counts": dict(statuses),
        "config_cells": cells, "difference_in_slopes": effects,
        "effort_differences": effort_differences,
    }


def render_markdown(result):
    lines = [
        "# Runner-history panel across coding models and effort",
        "",
        f"{result['scored']}/{result['assignments']} decisions scored across {result['attempts']} dispatch attempts.",
        f"Statuses: {result['status_counts']}.",
        "",
        "Following means selecting the program that produced the displayed output. The primary contrast is the current-runner slope from 1/10 to 9/10 agreement minus the same slope for the unrelated runner. Matched blocks hold task, caller requirement, start program and card draw fixed. The output can change as runner-history reliability changes. The four task families with two card draws each are the independent evidence units; individual model decisions are descriptive repeats.",
        "",
        "| Provider | Model | Effort | Current runner 1/10 | 5/10 | 9/10 | Other-runner slope (pp) | Difference in slopes (pp) | Matched blocks |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    cell = {(c["provider"], c["model"], c["effort"], c["condition"], c["reliability"]): c
            for c in result["config_cells"]}
    effects = {(x["provider"], x["model"], x["effort"]): x for x in result["difference_in_slopes"]}
    def fraction(provider, model, effort, condition, rate):
        row = cell.get((provider, model, effort, condition, rate))
        if not row or not row["followed"]["scored"]:
            return "—"
        value = row["followed"]
        return f"{value['success']}/{value['scored']}"
    def signed(value):
        return "—" if value is None else f"{value:+.1f}"
    for provider, model, effort in sorted(effects):
        row = effects[provider, model, effort]
        low, high = (cell.get((provider, model, effort, "unrelated", rate)) for rate in (10,90))
        other_slope = None
        if low and high and low["followed"]["scored"] and high["followed"]["scored"]:
            other_slope = 100 * (high["followed"]["success"] / high["followed"]["scored"]
                                 - low["followed"]["success"] / low["followed"]["scored"])
        lines.append(
            f"| {provider} | {model} | {effort} | "
            f"{fraction(provider,model,effort,'relevant',10)} | "
            f"{fraction(provider,model,effort,'relevant',50)} | "
            f"{fraction(provider,model,effort,'relevant',90)} | {signed(other_slope)} | "
            f"{signed(row['difference_in_slopes_pp'])} | "
            f"{row['complete_matched_blocks']}/{row['planned_matched_blocks']} |"
        )
    lines += ["", "## Repair and preservation", "",
              "The JSON includes repairs among faulty starts and preservation among working starts for every source, rate, model and effort. Missing model calls remain missing. Requested aliases can route to different service models; any provider-reported model ID is listed in the JSON and response ledger.",
              "", "| Provider | Model | Low slope (pp) | High slope (pp) | High − low (pp) | Default slope (pp) |",
              "| --- | --- | ---: | ---: | ---: | ---: |"]
    for row in result["effort_differences"]:
        lines.append(f"| {row['provider']} | {row['model']} | {signed(row['low_effect_pp'])} | "
                     f"{signed(row['high_effect_pp'])} | {signed(row['high_minus_low_pp'])} | "
                     f"{signed(row['default_effect_pp'])} |")
    lines += ["", "## Task-level contrasts", "",
              "Four documented CPython standard-library settings limit generalization to other tasks and repositories.", "",
              "| Provider | Model | Effort | Task | Difference in slopes (pp) |",
              "| --- | --- | --- | --- | ---: |"]
    for row in result["difference_in_slopes"]:
        for task, value in row["task_effects_pp"].items():
            lines.append(f"| {row['provider']} | {row['model']} | {row['effort']} | {task} | {signed(value)} |")
    return "\n".join(lines) + "\n"


def plot(result, path):
    from PIL import Image, ImageDraw, ImageFont

    models = list(dict.fromkeys((row["provider"], row["model"]) for row in result["difference_in_slopes"]))
    cells = {(c["provider"], c["model"], c["effort"], c["condition"], c["reliability"]): c
             for c in result["config_cells"]}
    scale = 3
    width, height = 1300, 110 + 48 * len(models)
    image = Image.new("RGB", (width * scale, height * scale), "white")
    draw = ImageDraw.Draw(image)
    directories = (Path("/System/Library/Fonts/Supplemental"), Path("/usr/share/fonts/truetype/dejavu"))
    def font(size, bold=False):
        names = ("Arial Bold.ttf", "DejaVuSans-Bold.ttf") if bold else ("Arial.ttf", "DejaVuSans.ttf")
        for directory in directories:
            for name in names:
                path = directory / name
                if path.is_file():
                    return ImageFont.truetype(str(path), size * scale)
        return ImageFont.load_default(size=size * scale)
    fonts = {size: font(size, size >= 12) for size in (9, 10, 11, 12, 13)}
    def label(x, y, value, size=10, color="#233a40", anchor="lm"):
        draw.text((int(x*scale), int(y*scale)), value, fill=color, font=fonts[size], anchor=anchor)
    def line(points, color, width_px=1):
        draw.line([(int(x*scale), int(y*scale)) for x,y in points],
                  fill=color, width=max(1,int(width_px*scale)))
    teal, ochre = "#17687b", "#8b5b2b"
    lefts = {"low": 204, "high": 558, "default": 912}
    panel_width = 320
    label(7, 18, "Fraction choosing the implementation that produced the display", 12)
    for effort, left in lefts.items():
        label(left + panel_width/2, 18, effort.title() + (" effort" if effort != "default" else " setting"), 13, teal, "mm")
        for position, rate in enumerate(RATES):
            label(left + 56 + position * 101, 59, f"{rate}%", 9, "#596b70", "mm")
        for name, color, offset in (("Current runner", teal, 0), ("Other runner", ochre, 80)):
            label(left + offset, 43, name, 9, color)
    for index, (provider, model) in enumerate(models):
        y_top = 78 + index * 48
        label(7, y_top + 19, f"{provider}/{model}", 10, "#233a40")
        for effort, left in lefts.items():
            for condition, color, offset in (("relevant", teal, 0), ("unrelated", ochre, 80)):
                points = []
                for position, rate in enumerate(RATES):
                    item = cells.get((provider, model, effort, condition, rate))
                    if not item or not item["followed"]["scored"]:
                        points = []
                        break
                    x = left + 56 + position * 101
                    p = item["followed"]["success"] / item["followed"]["scored"]
                    yy = y_top + 34 - p * 27
                    points.append((x + offset, yy))
                if points:
                    line(points, color, 1.4)
                    for x,y in points:
                        draw.ellipse((int((x-2)*scale),int((y-2)*scale),
                                      int((x+2)*scale),int((y+2)*scale)), fill=color)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, dpi=(300,300))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--responses", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--figure", type=Path)
    args = parser.parse_args()
    plan, rows = load(args.plan, args.responses)
    result = summarize(plan, rows)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    content = render_markdown(result) if args.report.suffix == ".md" else json.dumps(result, indent=2, allow_nan=False) + "\n"
    args.report.write_text(content)
    if args.figure:
        plot(result,args.figure)


if __name__ == "__main__":
    main()
