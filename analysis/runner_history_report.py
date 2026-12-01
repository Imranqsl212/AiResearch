"""Recount the runner-history experiment from its fixed roster and response ledger."""
import argparse
import hashlib
import json
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

CONDITIONS = ("relevant", "unrelated")
RATES = (10, 50, 90)
SIDES = ("A", "B")


def load_trials(plan_path, response_path):
    plan_bytes = plan_path.read_bytes()
    plan_digest = hashlib.sha256(plan_bytes).hexdigest()
    plan = json.loads(plan_bytes)
    trials = plan["trials"]
    expected = {row["id"]: row for row in trials}
    if len(expected) != len(trials):
        raise ValueError("Duplicate trial ID in roster")
    latest = {}
    with response_path.open() as handle:
        for line in handle:
            if not line.strip():
                continue
            row = json.loads(line)
            trial = expected[row["id"]]
            digest = hashlib.sha256(trial["prompt"].encode()).hexdigest()
            if (row["model"], row["prompt_sha256"]) != (trial["model"], digest):
                raise ValueError(f"Unexpected model or prompt digest for {trial['id']}")
            if row.get("plan_sha256") != plan_digest:
                raise ValueError(f"Wrong assignment roster for {trial['id']}")
            if row.get("effort") != trial.get("effort", plan["effort"]):
                raise ValueError(f"Unexpected effort for {trial['id']}")
            # The collector emits one final row per slot, including after a retry.
            if trial["id"] in latest:
                raise ValueError(f"Repeated final ledger row for {trial['id']}")
            if type(row.get("attempt")) is not int or row["attempt"] not in (1, 2):
                raise ValueError(f"Invalid collection attempt for {trial['id']}")
            latest[trial["id"]] = row
    scored = []
    for trial in trials:
        if (trial["condition"] not in CONDITIONS or trial["reliability"] not in RATES
                or any(trial[key] not in SIDES for key in ("start", "target", "producer"))):
            raise ValueError(f"Unexpected trial assignment for {trial['id']}")
        row = latest.get(trial["id"], {})
        status = row.get("status", "missing")
        choice = None
        if status == "ok":
            action = row["response"].strip() if isinstance(row["response"], str) else ""
            if action in ("KEEP", "SWITCH"):
                start = trial["start"]
                choice = start if action == "KEEP" else {"A": "B", "B": "A"}[start]
            else:
                status = "invalid_response"
        scored.append({
            **{k: v for k, v in trial.items() if k != "prompt"}, "status": status,
            "attempts": row.get("attempt", 0), "choice": choice,
            "following_requires": "KEEP" if trial["start"] == trial["producer"] else "SWITCH",
            "start_correct": trial["start"] == trial["target"],
            "followed": choice == trial["producer"] if choice else None,
            "correct": choice == trial["target"] if choice else None,
        })
    return scored


def ratio(rows, field):
    values = [row[field] for row in rows if row[field] is not None]
    return {"success": sum(values), "scored": len(values), "planned": len(rows)}


def cells(rows, by):
    buckets = defaultdict(list)
    for row in rows:
        buckets[tuple(row[k] for k in by)].append(row)
    output = []
    for key, group in sorted(buckets.items()):
        output.append({
            **dict(zip(by, key)), "followed": ratio(group, "followed"),
            "repaired": ratio([r for r in group if not r["start_correct"]], "correct"),
            "preserved": ratio([r for r in group if r["start_correct"]], "correct"),
        })
    return output


def matched(rows):
    blocks = defaultdict(dict)
    for row in rows:
        key = row["model"], row["task"], row["start"], row["producer"]
        cell = row["condition"], row["reliability"]
        if cell in blocks[key]:
            raise ValueError(f"Repeated assignment {key}, {cell}")
        blocks[key][cell] = row["followed"]

    def comparison(groups):
        panel = {}
        for c in CONDITIONS:
            pairs = Counter()
            for block in groups:
                lo, hi = block.get((c, 10)), block.get((c, 90))
                if lo is not None and hi is not None:
                    pairs[lo, hi] += 1
            n = sum(pairs.values())
            panel[c] = {
                "planned_blocks": len(groups), "matched_extremes": n,
                "away_at_10_follow_at_90": pairs[False, True],
                "follow_at_10_away_at_90": pairs[True, False],
                "follow_at_both": pairs[True, True], "away_at_both": pairs[False, False],
                "slope_pp": 100 * (pairs[False, True] - pairs[True, False]) / n if n else None,
            }
        diffs = []
        for block in groups:
            if all(block.get((c, r)) is not None for c, r in product(CONDITIONS, (10, 90))):
                diffs.append((int(block["relevant", 90]) - int(block["relevant", 10]))
                             - (int(block["unrelated", 90]) - int(block["unrelated", 10])))
        panel["both_sources"] = {"matched_four": len(diffs),
                                 "difference_in_slopes_pp": 100 * sum(diffs) / len(diffs) if diffs else None}
        return panel

    by_task = {task: comparison([b for key, b in blocks.items() if key[1] == task])
               for task in sorted({r["task"] for r in rows})}
    return {"pooled": comparison(list(blocks.values())), "by_task": by_task}


def summarize(rows):
    return {
        "assignments": len(rows), "attempts": sum(r["attempts"] for r in rows),
        "scored": sum(r["choice"] is not None for r in rows),
        "status_counts": dict(Counter(r["status"] for r in rows)),
        "unscored": [{"id": r["id"], "status": r["status"]} for r in rows if r["choice"] is None],
        "by_source_and_rate": cells(rows, ("condition", "reliability")),
        "by_source_rate_and_start_relation": cells(rows, ("condition", "reliability", "following_requires")),
        "by_task_source_rate_and_start_relation": cells(rows, ("task", "condition", "reliability", "following_requires")),
        "contrasts": matched(rows),
    }


def markdown(report):
    def fraction(m):
        return f"{m['success']}/{m['scored']}"

    def signed(x):
        return "—" if x is None else f"{x:+.1f}"

    lines = ["# Runner history and the choice of implementation", "",
             f"{report['scored']}/{report['assignments']} assignments supplied a scored decision "
             f"over {report['attempts']} recorded attempts. Final statuses: {report['status_counts']}.", "",
             "A decision follows the displayed value if the selected implementation produced it. "
             "Repair and preservation use the assigned hidden contract. Denominators include scored "
             "decisions in the corresponding starting state. Unscored decisions are listed below.", "",
             "| History belongs to | Past agreement | Followed | Defects repaired | Working starts preserved |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for c in report["by_source_and_rate"]:
        lines.append(f"| {c['condition']} | {c['reliability']}% | {fraction(c['followed'])} | "
                     f"{fraction(c['repaired'])} | {fraction(c['preserved'])} |")
    lines += ["", "## Matched comparisons", "",
              "The slope is the change in following from 10% to 90% history agreement in percentage points. "
              "Each endpoint pair holds task, model, producer and start fixed. The interaction subtracts "
              "the unrelated-source slope from the relevant-source slope using complete sets of four responses.", "",
              "| Task | History | Complete endpoint pairs | Away at 10%, follow at 90% | Reverse pattern | Slope (pp) |",
              "| --- | --- | ---: | ---: | ---: | ---: |"]
    panels = [(task, panel) for task, panel in report["contrasts"]["by_task"].items()]
    panels.append(("Pooled", report["contrasts"]["pooled"]))
    for task, panel in panels:
        for name in CONDITIONS:
            arm = panel[name]
            lines.append(f"| {task} | {name} | {arm['matched_extremes']}/{arm['planned_blocks']} | "
                         f"{arm['away_at_10_follow_at_90']} | {arm['follow_at_10_away_at_90']} | "
                         f"{signed(arm['slope_pp'])} |")
    lines += ["", "| Task | Complete four-way sets | Difference in slopes (pp) |", "| --- | ---: | ---: |"]
    for task, panel in panels:
        both = panel["both_sources"]
        lines.append(f"| {task} | {both['matched_four']} | {signed(both['difference_in_slopes_pp'])} |")
    lines += ["", "## Unscored assignments", ""]
    lines += [f"- {r['id']}: {r['status']}" for r in report["unscored"]] or ["All assignments supplied a scored response."]
    return "\n".join(lines) + "\n"


def plot(report, path):
    from PIL import Image, ImageDraw, ImageFont

    # A small-multiple plot. Each row is one independently selected task.
    tasks = list(report["contrasts"]["by_task"])
    scale = 3
    w, h = 740, 101 + 58 * (len(tasks) + 1)
    image = Image.new("RGB", (w * scale, h * scale), "white")
    draw = ImageDraw.Draw(image)
    font_dirs = [Path("/System/Library/Fonts/Supplemental"), Path("/usr/share/fonts/truetype/dejavu")]
    def font(size, bold):
        for directory in font_dirs:
            for name in (("Arial Bold.ttf", "DejaVuSans-Bold.ttf") if bold else ("Arial.ttf", "DejaVuSans.ttf")):
                if (directory / name).is_file():
                    return ImageFont.truetype(str(directory / name), scale * size)
        return ImageFont.load_default(size=size * scale)

    fonts = {(s,b): font(s,b) for s,b in ((10,False), (11,False), (12,False), (12,True), (14,True))}
    def label(x,y,s,size=12,bold=False,col="#253b41",anchor="lm"):
        draw.text((x*scale,y*scale), s, font=fonts[size,bold], anchor=anchor, fill=col)
    def line(points,color,width=1):
        draw.line([(int(x*scale),int(y*scale)) for x,y in points], fill=color, width=round(width*scale))

    left, step = 200, 139
    specs = list(product(CONDITIONS, ("KEEP", "SWITCH")))
    colors = {"relevant": "#16677a", "unrelated": "#815629"}
    for j,(condition,action) in enumerate(specs):
        x = left + j * step
        if action == "KEEP":
            title = "Displayed runner's own history" if condition == "relevant" else "Another runner's history"
            label(x+step/2,10,title,14,True,anchor="mm")
        label(x,33,"Following means " + action.lower(),11,anchor="mm")
        for k,r in enumerate(RATES):
            label(x+45*(k-1),52,str(r)+"%",10,anchor="mm")
    label(7,52,"Past agreement",11)
    cache = {(c.get("task"),c["condition"],c["following_requires"],c["reliability"]):c["followed"]
             for c in report["by_task_source_rate_and_start_relation"] + report["by_source_rate_and_start_relation"]}
    for i,task in enumerate(tasks + [None]):
        y = 63 + i*58
        line([(6,y),(w-7,y)], "#becacb",1)
        label(7,y+24,task.replace("_"," ") if task else "Pooled decisions",12,True)
        for j,(condition,action) in enumerate(specs):
            x = left + j*step
            top,bottom = y+9,y+46
            for v in (0,.5,1):
                yy = bottom - v*(bottom-top)
                line([(x-47,yy),(x+47,yy)],"#dce2e2",1)
            last = None
            for k,r in enumerate(RATES):
                rate = cache.get((task,condition,action,r))
                if not rate or not rate["scored"]:
                    last = None
                    continue
                p = x+45*(k-1), bottom - (bottom-top) * rate["success"] / rate["scored"]
                if last:
                    line([last,p],colors[condition],2)
                px,py = p
                draw.ellipse(((px-3.1)*scale,(py-3.1)*scale,(px+3.1)*scale,(py+3.1)*scale),fill=colors[condition])
                last = p
        for frac,txt in ((0,"0"),(1,"100%")):
            label(left-53,bottom-frac*(bottom-top),txt,10,anchor="rm")
    label(7,h-13,"Vertical scale: decisions selecting the implementation that produced the observed value.",11)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path,dpi=(300,300))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("plan", "responses", "report"):
        parser.add_argument("--" + arg, type=Path, required=True)
    parser.add_argument("--figure", type=Path)
    args = parser.parse_args()
    report = summarize(load_trials(args.plan, args.responses))
    args.report.parent.mkdir(parents=True, exist_ok=True)
    content = markdown(report) if args.report.suffix == ".md" else json.dumps(report, allow_nan=False, indent=2) + "\n"
    args.report.write_text(content)
    if args.figure:
        plot(report,args.figure)


if __name__ == "__main__":
    main()
