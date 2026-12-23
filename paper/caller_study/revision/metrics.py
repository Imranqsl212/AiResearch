"""Create auditable tables from the two verified analyses, using the standard library."""
from __future__ import annotations

import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

from ..guard import check

ORDER = "s g q a05 c05 a15 a7 c7 a14 c14 gr2 gr8 m7 mn p4".split()
NAMES = ("SmolLM2 360M", "Granite 4.0 350M", "Qwen Coder 1.5B", "Qwen 0.5B",
         "Qwen Coder 0.5B", "Qwen 1.5B", "Qwen 7B", "Qwen Coder 7B", "Qwen 14B",
         "Qwen Coder 14B", "Granite 3.3 2B", "Granite 3.3 8B", "Mistral 7B",
         "Mistral NeMo 12B", "Phi-4 14B")


def signs(positive, negative):
    """Two-sided binomial tail conditional on the nonzero namespace signs."""
    n = positive + negative
    if not n:
        return 1.0  # no direction, retain in the family
    return min(1.0, 2 * sum(math.comb(n, k) for k in range(min(positive, negative)+1)) / 2**n)


def holm(ps):
    order = sorted(range(len(ps)), key=ps.__getitem__)
    adjusted = [None] * len(ps)
    floor = 0.0
    for j, i in enumerate(order):
        floor = max(floor, min(1.0, (len(ps)-j)*ps[i]))
        adjusted[i] = floor
    return adjusted


def scalar(row, pre=""):
    return {pre+k:v for k,v in row.items() if not isinstance(v,(dict,list))}


def write(where, name, rows):
    fields = list(dict.fromkeys(k for row in rows for k in row))
    check(bool(fields), name)
    with (where/(name+".csv")).open("w",encoding="utf-8",newline="") as stream:
        writer = csv.DictWriter(stream,fieldnames=fields,lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def export(report, out, original):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    old = json.loads((original/"summary.json").read_bytes())
    profiles = old["profiles"]
    models = report["models"]
    check(set(models)==set(ORDER) and set(profiles)==set(ORDER[:3]), "roster")
    tags = {a["family"]:a["tag"] for a in json.loads((original.parent/"followup/models.json").read_bytes())}
    tables = defaultdict(list)
    def add(name, **fields):
        tables[name].append(dict(id=f, **fields))

    group = [dict(group="original", model=f, assigned=5128, received=5128, missing=0,
                  valid=5128, length=0, other_invalid=0) for f in profiles] + report["coverage"]
    for row in group:
        check(row["valid"]+row["length"]+row["other_invalid"]==row["received"],"contract")
    assigned, received = [sum(x[k] for x in group) for k in ("assigned","received")]
    check((assigned,received)==(544920,535505),"totals")
    tables["coverage"] = group
    for f, label in zip(ORDER,NAMES,strict=True):
        x = models[f]
        y = profiles[f] if f in profiles else x["bridge"]
        rel, transfer, routing = y["release"],y["transfer_full"],y["routing"]["fresh"]
        summary = x["panels"]
        main, diag = summary["primary"], x["block_detail"]
        aid, order, prior = summary["aid"], summary["order"], x["prior"]
        pairs = x["paired_format"]
        add("profiles", profile=label, tag=tags[f], original=f in profiles, planned_pair=f in ("a7","c7"),
            received=sum(row["received"] for row in group if row["model"]==f),
            format_triplets=pairs["complete_triplets"])
        add("release", **scalar(rel["scores"]), **scalar(rel["sensitivity"],"gap_fraction_"),
            criteria=rel["passes"],**scalar(rel["patterns"]["inference"],"pattern_"))
        add("transfer", **scalar(transfer["controls"],"target_"), screen=transfer["passes"],
            **scalar(transfer["changes"]), **scalar(transfer["module_gain"],"loss_reduction_"),
            **{c+"_"+k:arm[k] for c,arm in transfer["arms"].items()
               for k in ("hits","assigned","loss","usable","repeat") if k in arm})
        blocks = Counter()
        for pkg,b in routing["packages"].items():
            blocks.update({k:b[k] for k in ("both","only_code","only_table","neither")})
            add("files_by_package",package=pkg,**b)
        check(sum(blocks.values())==64,"file pairs")
        add("files", **routing["controls"],screen=routing["passes"],**blocks,
            **{c+"_"+k:arm[k] for c,arm in routing["loss"].items()
               for k in ("strict_trials","strict_hits","model","valid","n","informed") if k in arm})
        controls = {kind+"_"+t:a["correct"] for kind,arm in aid["controls"].items()
                    for t,a in arm["by_target"].items()}
        add("aid", **controls, **scalar(main), **main["sensitivity"],
            **scalar(diag["items"],"item_"),**scalar(diag["sensitivity"],"item_"))
        for row in diag["by_case"]:
            add("aid_sites",**row)
        net = Counter()
        for row in main["by_case"]:
            net[row["namespace"]] += row["net"]
        check(len(net)==54 and sum(net.values())==main["net"],"namespace paired totals")
        pos, neg = sum(u>0 for u in net.values()),sum(u<0 for u in net.values())
        add("namespace_signs",positive=pos,negative=neg,tied=len(net)-pos-neg,
            p_two_sided=signs(pos,neg), testable=bool(pos+neg))
        for i,line in enumerate(diag["hit_transition"]):
            for j,n in enumerate(line):
                add("hit_transitions",numbers_hits=i,posterior_hits=j,blocks=n)
        for strength, forms in aid["by_strength"].items():
            for k,s in forms.items():
                if "blocks" in s:
                    add("strength", high_out_of_ten=strength,form=k,**scalar(s),**scalar(s["blocks"],"block_"))
                else:
                    add("strength_pairs", high_out_of_ten=strength,contrast=k,**s)
        for factor,s in order["factors"].items():
            add("order",factor=factor,**s)
        add("order_profiles",**scalar(order),**order["policy_matches"],**scalar(order["blocks"],"block_"))
        for ref,row in prior["both_orders"].items():
            add("both_orders",reference=ref,**scalar(row),**row["sensitivity"])
        for key,row in prior["conditions"].items():
            add("information",condition=key,**scalar(row),**scalar(row["blocks"],"block_"))
        for key,row in prior["row_changes"].items():
            add("row_order",condition=key,**row)
        for key,row in prior["contrasts"].items():
            add("information_pairs",contrast=key,**row)
        add("schema",**scalar(summary["format_pairs"]))
        for form,sub in [("all",x["length"]), *x["length"]["by_form"].items()]:
            for arm, readings in sub["arms"].items():
                for contract in ("strict","either"):
                    s = readings[contract]
                    add("format",form=form,arm=arm,contract=contract,
                        **scalar(readings),**{k:v for k,v in scalar(s).items() if k!="n"},
                        **scalar(s.get("blocks") or {},"block_"))
            for contrast,stats in sub["pairs"].items():
                for contract,s in stats.items():
                    add("format_assigned",form=form,contrast=contrast,contract=contract,**s)
        for cohort in ("pairs","triplet_pairs"):
            for key,row in pairs[cohort].items():
                for metric in ("valid","correct"):
                    w = row[metric]
                    check(w["gained"]-w["lost"]==w["net"] and w["min_net"]<=w["max_net"],"transition")
                    if row["n_plan"]==row["n"]:
                        check(w["min_net"]==w["max_net"]==w["net"],"complete bound")
                    add("format_matched",subset=cohort,contrast=key,metric=metric,
                        **{k:v for k,v in scalar(row).items() if k!="n"},**w)
    rows = tables["namespace_signs"]
    for row,p in zip(rows,holm([r["p_two_sided"] for r in rows]),strict=True):
        row["p_holm"]=p
    for table,rows in tables.items():
        write(out,table,rows)
    print(f"{received}/{assigned} responses, {assigned-received} unattempted. {len(tables)} CSV tables.")
