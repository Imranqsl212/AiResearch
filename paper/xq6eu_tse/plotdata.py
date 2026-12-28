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
from design import ARMS, PROFILES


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


def keyed(table, *fields, **filters):
    """Read one unambiguous margin, rejecting duplicate keys before plotting."""
    out = {}
    for row in rows(table):
        if all(row[k] == v for k, v in filters.items()):
            key = tuple(row[k] for k in fields)
            if len(key) == 1:
                key = key[0]
            require(key not in out, "duplicate figure input " + table)
            out[key] = row
    return out


def design():
    """Only switched files enter the direction table, including equal-risk switches."""
    parts = keyed("h1_decomposition", "axis", "level")
    risk = keyed("risks", "arm", profile="panel")
    require(all(risk[a]["missing"] == risk[a]["invalid"] == "0" for a in ("hidden","stated")),
            "design coverage")
    hidden, stated = (int(risk[a]["planned"]) for a in ("hidden", "stated"))
    total, switch, same = (parts[k] for k in (("overall","all"), ("file","switch"), ("file","same")))
    require(2*hidden == stated == int(total["pairs"]) == int(same["pairs"]) + int(switch["pairs"])
            and int(total["calls"]) == 8*stated, "matched design")
    counts, changed, pp = 0, 0, F(0)
    for key in ("improved", "worse", "equal", "switch"):
        r = switch if key == "switch" else parts["direction", key]
        n, diff = int(r["switched"]), int(r["changed_calls"])
        effect = 100*F(r["contribution_exact"])
        require(n <= diff <= 8*n, "every switched file changes at least one input")
        if key == "switch":
            require(counts == n == int(total["switched"]) and changed == diff == int(total["changed_calls"])
                    and pp == effect == 100*F(total["contribution_exact"]), "switch accounting")
        else:
            sign = {"improved":1, "worse":-1, "equal":0}[key]
            require(effect == F(80*sign*diff, len(PIDS)*len(PROFILES)*16*8), "call contribution")
            counts += n
            changed += diff
            pp += effect
        yield dict(direction=key, projects=len(PIDS), profiles=len(PROFILES), hidden=hidden,
                   stated=stated, kept=int(same["pairs"]), switches=n, changed=diff,
                   calls_on_switch=8*n, contribution_pp=str(effect))


def contributions():
    """Recover the panel mean from exact project contrasts and original weights."""
    parts = [r for r in rows("h1_decomposition") if r["axis"] == "project"]
    total = F(0)
    for p, r in zip(projects(), parts, strict=True):
        mass = F(r["mass_exact"])
        pp = F(p["panel_pp"])*mass
        require(p["project"] == r["level"] and mass == F(1,len(PIDS)) and
                pp == 100*F(r["contribution_exact"]), "project contribution")
        total += pp
        yield dict(project=p["project"], package=p["package"], weight=str(mass),
                   contrast_pp=p["panel_pp"], contribution_pp=str(pp))
    primary, = (r for r in intervals() if r["profile"] == "panel")
    require(total == F(primary["delta"]), "project sum")


def layout():
    """Each row compares one prompt contrast. Call and pair denominators differ."""
    margins = keyed("presentation_transitions", "arm", "axis", profile="panel", project="all")
    risk = keyed("risks", "arm", profile="panel")
    for arm in ARMS:
        axes = ("flip", "label_only", "menu") + (("first",) if arm == "posterior" else ())
        for axis in axes:
            r = margins.pop((arm, axis))
            n, letters, files, calls, changed = (int(r[k]) for k in ("n","letters","changed","checked","outputs"))
            expected = n-files if axis in ("flip","label_only") else files
            require(0 <= files <= n and letters == expected and 2*n == int(risk[arm]["planned"]) and
                    calls == 8*n and files <= changed <= 8*files, "layout denominators")
            yield dict(arm=arm, axis=axis, pairs=n, letters=letters, files=files,
                       calls=calls, changed_calls=changed)
    require(not margins, "unplotted layouts")


def policies():
    """Use only rules executable with the information available in each arm."""
    models = keyed("theoretical_headroom", "profile", project="all")
    require(set(models) == {"panel", *PROFILES}, "headroom profile coverage")
    losses = {k: F(r["loss_exact"]) for k,r in keyed("counterfactual_results", "policy").items()}
    h, best = losses["file0"], losses["rate_rule"]
    effects = {r["profile"]: F(r["delta"]) for r in intervals()}
    for policy in (*PROFILES, "panel", "file0", "rate_rule"):
        s = losses[policy]
        if policy in models:
            r = models[policy]
            require(int(r["projects"]) == len(PIDS) and
                    h == F(r["hidden_exact"]) == losses["hidden"] and s == F(r["stated_exact"])
                    and best == F(r["bayes_exact"]) and 100*(h-s) == effects[policy]
                    and h-best == F(r["available_exact"]) and s-best == F(r["gap_exact"]),
                    "available and realized risk reductions")
        require(0 <= best <= min(h,s), "attainable minimum")
        yield dict(policy=policy, projects=len(PIDS), hidden_pct=str(100*h), stated_pct=str(100*s),
                   reduction_pp=str(100*(h-s)), gap_pp=str(100*(s-best)))


def plots():
    return {name:list(f()) for name,f in (("projects",projects), ("intervals",intervals),
                                          ("suites",suites), ("receiver",receiver),
                                          ("design",design), ("contributions",contributions),
                                          ("layout",layout), ("policies",policies))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    tables = plots()
    for name, data in tables.items():
        render(HERE/"figures"/(name+".csv"), tabulate(data), args.write)
    print("Verified figure data for " + ", ".join(tables))
