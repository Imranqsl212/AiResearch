"""Figures have a standard-library data layer separate from the rendering stack."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from records import HERE, PIDS, Source, decode, render, require, tabulate


def rows(name):
    with (HERE/"results"/(name+".csv")).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def projects():
    descriptions = rows("roster")
    blocks = defaultdict(Counter)
    for x in rows("disclosure"):
        blocks[x["project"]][x["type"]] += 1
    for pid, x, y in zip(PIDS, descriptions, rows("projects"), strict=True):
        require(x["project"] == y["project"] == pid and x["package"] == y["package"], "figure order")
        n, shared = blocks[pid], int(x["shared"])
        a, b = n["correct"], n["reversed"]
        require(sum(n.values()) == (12 if shared else 24), "rate pair counts")
        k = x["mask"].count("1")
        require(k == int(y["changed"]) == int(x["different"]), "behavior mask")
        effect = F(k*(a-b), 20*24)
        profiles = {p:F(y[p+"_delta_exact"]) for p in ("olmo", "rnj", "gemma", "panel")}
        require(effect == profiles["panel"] == sum(profiles.values())/4, "gain decomposition " + pid)
        require(all(abs(v) <= F(1,10) for v in profiles.values()), "figure scale")
        yield dict(project=pid, package=x["package"], shared=shared, check_different=1-int(y["both_pass"]),
                   mask=x["mask"], correct=a if not shared else "", reversed=b if not shared else "",
                   **{p+"_pp": str(100*v) for p,v in profiles.items()})


def intervals():
    for x in rows("contrasts"):
        if x["right"] != "stated":
            continue
        estimates = {k: 100*F(x["exact_"+k]) for k in ("delta","low","high")}
        require(-5 <= estimates["low"] <= estimates["delta"] <= estimates["high"] <= 5, "interval scale")
        yield dict(profile=x["profile"], **{k:str(v) for k,v in estimates.items()})


def suites():
    stated, = (r for r in rows("risks") if r["arm"] == "stated" and r["profile"] == "panel")
    for row in rows("suites"):
        if row["arm"] == "stated":
            yield dict(k=row["k"], count=row["suites"], joint=row["joint_pct"], upper=row["max_joint_pct"],
                       lower=row["min_joint_pct"], registered=stated["false_pass_pct"] if row["k"]=="1" else "")


def receiver():
    """Show only recorded values. Check the two literal prompt fragments as well."""
    from design import clients,schedule
    example, = [x for x in decode((HERE/"results/consumers.json").read_bytes())["examples"]
                if x["project"]=="P11"]
    case, = [x for x in rows("cases") if x["project"]=="P11"]
    with Source() as src:
        panel = clients(src)
        prompts = schedule(panel,"main")
    require(case["profile"]==example["profile"]=="olmo" and case["check_both"]=="1" and
            example["argument"]==[[1,0]] and case["distance"]=="6","illustration")
    for i,entry in enumerate(example["rows"]):
        task,message = prompts[entry["index"]-1]
        file = entry["file"]
        a,b = ("x","y")[i],example["options"]
        p0 = F(example["t0"])
        probs = [p0,1-p0]
        order = [i,1-i]
        lines = [f"geojson={b[j]}: {probs[j]}" for j in order]
        require(task.uid()==entry["uid"] and task.first==i and task.obs==1 and task.rate==9 and
                "\n".join(lines) in message and "B: geojson=False\nA: geojson=True" in message and
                entry["letter"]=="BA"[file]==case[a+"_reply"] and str(entry["index"])==case[a+"_seq"],
                "changed statement of prompt")
        read=example["consumer_by_file_and_setting"][file]
        fixed,own = read[0][0],read[file][0]
        require(all(int(x)==x for x in fixed+own) and own==example["argument"][0],"coordinates")
        fmt = lambda xy: "("+", ".join(str(int(x)) for x in xy)+")"
        yield dict(project=case["project"],version=case["version"],sequence=entry["index"],
                   first=b[i],p_first=probs[i],second=b[1-i],p_second=probs[1-i],
                   reply=entry["letter"],file=file,geojson=b[file],input=fmt(example["argument"][0]),
                   encoded=example["producer"][file],fixed=fmt(fixed),coordinated=fmt(own),
                   rate=case["r"],risk=case[a+"_loss"])


def plots():
    return {name:list(f()) for name,f in (("projects",projects), ("intervals",intervals),
                                          ("suites",suites), ("receiver",receiver))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for name, data in plots().items():
        render(HERE/"figures"/(name+".csv"), tabulate(data), args.write)
    print("Project masks, interval endpoints, suite sensitivity and downstream trace checked")
