"""Finite-schedule estimands. All primary denominators are fixed."""
import json
from collections import defaultdict, Counter
from .interfaces import parse
from .panel import TASKS, PROFILES, MAIN, LAYOUTS, plan
from .record import RUNS, ROOT, check, build, finished, create
from .identification.score import score as deck_score


def observations(k):
    h, pairs = finished(RUNS/("panel_"+k))
    check([r for r,e in pairs] == build(h["wave"],h["model"],plan(k)), "plan reconstruction failed")
    records = []
    for row, end in pairs:
        m = row["meta"]
        y = parse(end)
        mode = m["labels"].index(y) if y else None
        valid = mode is not None
        follows = mode == m["producer"] if valid else None
        matches = m["matches"]
        optimal = (valid and follows == (matches > 5)) if matches != 5 else None
        correct10 = (matches if follows else 10-matches) if valid else 0
        records.append(dict(m, answer=y, mode=mode, follows=follows, valid=valid, optimal=optimal,
                            correct10=correct10, keep=mode==m["start"], prompt=row["prompt_sha256"],
                            input_tokens=end["input_tokens"], trial=row["trial_id"]))
    return records


def rates(rows):
    return dict(n=len(rows), valid=sum(r["valid"] for r in rows), keep=sum(r["keep"] for r in rows),
                choose_a=sum(r["answer"]=="A" for r in rows),
                follow=sum(r["follows"] is True for r in rows),
                invert=sum(r["follows"] is False for r in rows),
                optimum=sum(r["optimal"] is True for r in rows),
                eligible=sum(r["optimal"] is not None for r in rows),
                expected_correct_numerator=sum(r["correct10"] for r in rows),
                expected_correct_denominator=len(rows)*10)


def breakdown(rows, key):
    groups = defaultdict(list)
    for r in rows:
        groups[str(key(r))].append(r)
    return {k:rates(v) for k,v in sorted(groups.items())}


def probe(recs):
    check(len(recs)==960, "wrong deck size")
    contexts = defaultdict(list)
    for r in recs:
        contexts[(r["task"],r["start"],r["producer"])].append(r)
    check(len(contexts)==16 and all(len(v)==60 for v in contexts.values()),"wrong context count")
    blocks = []
    for (task,s,p), rows in sorted(contexts.items()):
        result = deck_score("quad60", [dict(id=r["row"],follow=r["follows"]) for r in rows])
        check(result["matched"] == rates(rows)["optimum"],"independent scoring mismatch")
        blocks.append(dict(task=task, start=s, producer=p, valid=result["valid"], matched=result["matched"],
                           kept=sum(r["keep"] for r in rows), follow=sum(r["follows"] is True for r in rows),
                           input_lengths=dict(sorted(Counter(str(r["input_tokens"]) for r in rows).items())),
                           fixed_errors=result["fixed"]["min_valid_disagreements"],
                           adaptive_errors=result["adaptive"]["min_valid_disagreements"]))
    return dict(overall=rates(recs), by_count=breakdown(recs,lambda r:r["matches"]),
                by_task=breakdown(recs,lambda r:r["task"]),
                leave_one_out={t:rates([r for r in recs if r["task"]!=t]) for t in TASKS},
                by_action=breakdown(recs,lambda r:"copy_keeps" if r["start"]==r["producer"] else "copy_edits"),
                contexts_beating_four_query_ceiling=sum(b["matched"]>40 for b in blocks),
                valid_distance_to_adaptive_four=sum(b["adaptive_errors"][4] for b in blocks),
                valid_distance_to_fixed_four=sum(b["fixed_errors"][4] for b in blocks), blocks=blocks)


def summarize(rows):
    check(len(rows)==3680, "wrong profile size")
    repeats = defaultdict(list)
    cells = defaultdict(list)
    for r in rows:
        repeats[r["prompt"]].append(r)
        cells[r["kind"],r["arm"]].append(r)
    rep = defaultdict(Counter)
    for group in repeats.values():
        if len(group)==1:
            continue
        check(len(group)==2,"repeat count")
        if group[0]["arm"].startswith("repeat"):
            group.reverse()
        a,b = group
        cell = rep[a["kind"]+"-"+a["arm"]]
        cell["pairs"] += 1
        if a["valid"] and b["valid"]:
            cell["compared"] += 1
            cell["disagree"] += a["mode"]!=b["mode"]
        else:
            cell["incomplete"] += 1
    check(sum(c["pairs"] for c in rep.values())==224,"repeat set")
    decks = {label: probe(cells["map" if label=="map" else "both",
                                "flags" if label=="flags" else "raw"]) for label in MAIN}
    controls = {}
    for kind in LAYOUTS:
        recognized = cells[kind,"recognize"]
        check(len(recognized)==16, "recognition count")
        controls[kind] = dict(recognize=dict(n=16, correct=sum(r["follows"] is True for r in recognized),
                                             valid=sum(r["valid"] for r in recognized)))
        for arm in ("tally","chance","current","other","tie"):
            selected = cells[kind,arm]
            by = breakdown(selected,lambda r:r["other" if arm=="other" else "matches"])
            n = 32 if arm=="tie" else 16
            check(all(s["n"]==n for s in by.values()),"control denominator")
            controls[kind][arm] = by
    return dict(decks=decks, controls=controls, repeats=dict(rep))


def report():
    return {k:summarize(observations(k)) for k in PROFILES}


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    results = report()
    out = ROOT/"panel.json"
    if args.write:
        create(out,json.dumps(results,sort_keys=True,indent=2)+"\n")
    check(json.loads(out.read_bytes()) == results, "panel score drift")
    for k,info in results.items():
        for tag, data in info["decks"].items():
            print(k,tag,data["overall"],data["contexts_beating_four_query_ceiling"])
