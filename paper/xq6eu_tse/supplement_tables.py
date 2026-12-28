"""Verify selected Markdown table cells against recomputed numbers.

Only listed columns are checked. This supplements (and never replaces) the
paper's claim register. Positional checks catch swapped rows and denominators.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction as F
from pathlib import Path
import re
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from records import HERE, PIDS, decode, render, require, tabulate

OUT = HERE / "results"


def data(name):
    if name.endswith(".json"):
        return decode((OUT / name).read_bytes())
    with (OUT / (name+".csv")).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def one(rows, **conditions):
    row, = [r for r in rows if all(r[k] == str(v) for k, v in conditions.items())]
    return row


def fields(row, keys):
    return [row[k] for k in keys.split()]


def num(value, decimals=2, signed=False):
    v = (Decimal(value.numerator)/value.denominator if isinstance(value, F)
         else Decimal(str(value))).quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)
    return ("+" if signed and v > 0 else "") + str(v).replace("-", "−")


def pct(value):
    return num(value)+"%"


def rows(doc):
    groups = []
    current = None
    for n, text in enumerate(doc.splitlines(), 1):
        if not text.startswith("|"):
            current = None
        elif text.startswith("| "):
            if current is None:
                current = []
                groups.append(current)
            else:
                require(text.endswith("|"), "table end")
                current.append((n,[x.strip() for x in text[1:-1].split("|")]))
        else:
            require(current == [] and re.fullmatch(r"\|[-|: ]+\|", text), "table header rule")
    return groups


def checked(line, actual, expected):
    require(len(actual) == len(expected), f"{line} column count")
    cols = []
    for i, (shown, item) in enumerate(zip(actual, expected, strict=True), 1):
        if item is not None:
            require(shown == str(item), f"{line}, column {i}. Read {shown!r}, expected {item!r}")
            cols.append(str(i))
    require(cols, "no numeric column")
    return " ".join(cols)


def ledger(name, number, files, expected):
    doc = HERE / (name+".md")
    table = rows(doc.read_text(encoding="utf8"))[number-1]
    files = files.split()
    for path in files:
        require((HERE/path).is_file(), "evidence "+path)
    for i, ((n, actual), expected_row) in enumerate(zip(table, expected, strict=True), 1):
        cols = checked(f"{doc.name} L{n}", actual, expected_row)
        yield dict(document=doc.name, table=number, row=i, line=n, columns=cols,
                   data=" ".join(files))


def assertions():
    out = []
    for label, r in zip(("Omitted", "Explicit option 0", "Explicit option 1"),
                        data("assertion_modes"), strict=True):
        out.append([label, r["sites"], int(r["sites"])-int(r["unknown"]),
                    *fields(r, "only0 only1 both neither unknown")])
    yield from ledger("ASSERTIONS", 1, "results/assertion_modes.csv", out)
    labels = {"only0":"Only file 0", "only1":"Only file 1", "unknown":"Unknown"}
    out = []
    for k in ("7af43a91af61","509c6e4a51b8","d69214a1f8d7"):
        r, = [x for x in data("assertion_pairs") if x["input_sha256"].startswith(k)]
        out.append(["`"+k+"`", f'{r["baseline_line"]}, {r["specified_line"]}',
                    labels[r["baseline_match"]], labels[r["specified_match"]]])
    yield from ledger("ASSERTIONS", 2, "results/assertion_pairs.csv", out)


def historical():
    time_rows = []
    for r in data("parallel_work")[:5]:
        label = {"S9 protocol commit":"S9 Git commit",
                 "XQ6EU registration":"XQ6EU submission"}.get(r["event"],r["event"])
        time_rows.append([label, *fields(r, "finished ok other_finished in_progress future")])
    yield from ledger("CHRONOLOGY", 1, "results/parallel_work.csv", time_rows)
    frame = data("selection.json")["census"]
    rows_ = []
    for name, key in (("Topic R","R"),("Assertion E","E"),("Operation T","T"),("Union","all")):
        v = fields(frame[key], "queries pages rows unique_ids selected scanned eligible")
        rows_.append([name,*[format(i,",") for i in v]])
    yield from ledger("SELECTION", 1, "results/selection.json", rows_)
    rows_ = [[r["stage"].capitalize(), *fields(r,"interim later common_interim common_later"),
              r["overlap_exact"]+" = "+pct(r["overlap_pct"])] for r in data("selection_overlap")]
    yield from ledger("SELECTION", 2, "results/selection_overlap.csv", rows_)

    out = []
    for r in data("file_effect"):
        if r["segment"] != "all" or r["weighting"] != "repository":
            continue
        label = r["scope"].capitalize()+", "+{"C":"compact","L":"legacy"}[r["tie"]]
        out.append([label, *fields(r, "projects cases smaller"),
                    *map(pct,fields(r, "payload_pp reference_pp file_pp")),
                    *[num(k,2,True) for k in fields(r, "total_pp size_pp composition_pp")]])
    yield from ledger("FILE_EFFECTS", 1, "results/file_effect.csv", out)
    out = []
    for label, scope, rule in (("Shared test","full","blob"),("Owner","full","owner"),
                               ("Either","full","union"),("After filtering, shared test","unshared","blob")):
        r = one(data("file_clusters"),scope=scope,rule=rule,comparison="composition",unit="paired")
        out.append([label,r["groups"],r["largest"],num(r["delta_pp"]),
                    num(r["low_pp"])+" to "+num(r["high_pp"]), num(r["equal_group_pp"])])
    yield from ledger("FILE_EFFECTS", 2, "results/file_clusters.csv", out)

    parts = data("locations.json")["partitions"]
    out = []
    for k in ("all","largest","others"):
        a = one(parts,scope=k,route="earlier")
        b = one(parts,scope=k,route="github")
        out.append([None,a["pairs"]+b["pairs"],a["pairs"],b["pairs"],b["added"]])
    yield from ledger("LOCATIONS", 1, "results/locations.json", out)


def sensitivity():
    out = []
    for k in ("any_given_pass", "mismatch_given_pass", "passed_given_mismatch"):
        r = one(data("denominators"), profile="panel", arm="stated", metric=k)
        out.append([None, r["exact"], pct(r["estimate_pct"]),
                    num(r["low_pct"])+"–"+pct(r["high_pct"])])
    yield from ledger("UNCERTAINTY", 1, "results/denominators.csv", out)
    out = []
    for k in ("all_inputs", "normal_returns", "same_five_serialized", "parsed_native", "parsed_ignore_order"):
        r = one(data("endpoints"), profile="panel", method=k)
        out.append([None, r["different"]+"/"+r["cases"], r["projects"], num(r["delta_pp"],4),
                    " / ".join(fields(r,"wins ties losses"))])
    yield from ledger("UNCERTAINTY", 2, "results/endpoints.csv", out)
    cases = defaultdict(list)
    for p in data("mix_calls"):
        for arm in ("stated","posterior"):
            cases[p["project"],arm].append(F(p["hidden_minus_"+arm]))
    def bound(arm, scope, budget):
        if scope == "omit":
            groups = [cases[p,arm] for p in PIDS]
            require(all(len(g) == 8 for g in groups),"omission grid")
            lo, hi = [sum(sum(g)-extreme(g) for g in groups)*F(100,7*len(groups)) for extreme in (max,min)]
        else:
            record = one(data("mix_bounds"), arm=arm, scope=scope, budget=budget)
            lo, hi = [100*F(r) for r in fields(record,"min_exact max_exact")]
        a, b = (num(v,3,True) for v in (lo,hi))
        return a if lo == hi else f"[{a}, {b}]"
    out = [[None, bound("stated",k,v), bound("posterior",k,v)]
           for k,v in (("each","0"),("omit",""),("each","1/8"),("mean","1/8"),("each","7/8"))]
    yield from ledger("INPUT_MIX", 1, "results/mix_bounds.csv results/mix_calls.csv", out)
    ranges, thresholds = [], []
    for state in ("valid","including_invalid"):
        rec = data("loader.json")["sets"][state]
        caps = [one(data("loader_crossings"),states=state,threshold=k)["cap"]
                for k in ("nonnegative_mean","positive_mean","benchmark_mean")]
        ranges.append([None, num(rec["low_pp"],3,True), num(rec["high_pp"],3,True), *caps])
        thresholds.append([None,*fields(rec["per_project"],"upper_nonnegative lower_positive lower_benchmark")])
    yield from ledger("LOADER", 1, "results/loader.json results/loader_crossings.csv", ranges)
    yield from ledger("LOADER", 2, "results/loader.json", thresholds)
    out = []
    for a in (10,20,30):
        v, w, z = [one(data("design_scenarios"), n=n, amplitude_pp=a, mean_pp=5,
                       method="finite_draws") for n in (30,60,120)]
        out.append([f"±{a}",v["p_positive"],pct(v["direction_pct"]),pct(v["benchmark_pct"]),
                    pct(w["direction_pct"]),pct(z["direction_pct"])])
    yield from ledger("DESIGN_SCENARIOS", 1, "results/design_scenarios.csv", out)
    out = [[None,None,"at most "+str(threshold)] for threshold in (250-1,250-1,10000-9750)]
    yield from ledger("DESIGN_SCENARIOS", 2, "design_scenarios.py", out)


def behavior():
    out = []
    for r in data("consumers.json")["examples"]:
        require(r["profile"] == "olmo", "consumer example")
        out.append([None," and ".join(f'{d["index"]} {d["letter"]}→{d["file"]}' for d in r["rows"]),None])
    yield from ledger("CONSUMERS", 1, "results/consumers.json", out)
    out = []
    for scope in ("withheld","release"):
        for r in data("consumer_totals"):
            if r["source"] == scope:
                out.append([scope.capitalize()+" "+r["project"],
                            *fields(r, "inputs producer fixed0 fixed1 coordinated both_miss_same")])
    yield from ledger("CONSUMERS", 2, "results/consumer_totals.csv", out)
    out = []
    for scope in ("withheld","release"):
        for item, label in (("producer","Producer"), ("fixed","Fixed readback"),
                            ("coordinated","Coordinated readback")):
            records = [one(data("consumer_risks"),source=scope,arm=k,endpoint=item)
                       for k in ("hidden","stated","posterior")]
            first = records[0]
            h = {"withheld":"withheld","release":"release arguments"}[scope]
            title = f'{first["projects"]} projects, {first["inputs"]} {h}' if item == "producer" else "Same"
            out.append([title,label,*[pct(r["loss_pct"]) if F(r["loss"]) else "0%" for r in records]])
    yield from ledger("CONSUMERS", 3, "results/consumer_risks.csv", out)

    out = [[r["project"],r["index"],r["split"].capitalize(),None,"Yes" if int(r["different"]) else "No"]
           for r in data("exposure") if r["projected"]]
    yield from ledger("EXPOSURE", 1, "results/exposure.csv", out)
    out = []
    names = {"both":("Yes","Yes"),"input":("Yes","No"),"output":("No","Yes"),"neither":("No","No")}
    classes = data("exposure.json")["withheld"]["classes"]
    for name, labels in names.items():
        r = classes[name]
        out.append([*labels,r["inputs"],r["different"],num(r["contribution_pp"],6)])
    totals = [sum(r[k] for r in classes.values()) for k in ("inputs","different")]
    out.append(["All","All",*totals,num(sum(F(r["exact"]) for r in classes.values())*100,6)])
    yield from ledger("EXPOSURE", 2, "results/exposure.json", out)


def models():
    out = []
    labels = {"olmo":"OLMo Instruct","rnj":"Rnj","gemma":"Gemma","think":"OLMo Think"}
    metadata = decode((HERE/"evidence/gguf.json").read_bytes())
    for key, title in labels.items():
        obj = one(metadata, profile=key)
        subset = [r for r in data("token_lengths") if r["profile"] == key]
        def total(k):
            return format(sum(int(r[k]) for r in subset),",")
        offsets = {r["bare_residuals"].split(":")[0] for r in subset
                   if r["bare_residuals"].endswith(":"+r["n"])}
        off, = offsets
        require(all(r["bare_residuals"] == off+":"+r["n"] for r in subset), "nonconstant residual")
        out.append([title,format(obj["tokens"],","),format(obj["merges"],","),total("n"),
                    f"{int(off):+d}",total("framed_matches"),total("runner_matches")])
    yield from ledger("MODEL_AUDIT", 1, "evidence/gguf.json results/token_lengths.csv", out)
    out = []
    for name, arms in (("H1",("hidden","stated")), ("Stated plus posterior",("posterior",)),
                       ("Direct controls",("copy","named"))):
        subset = [r for r in data("repeat_effects") if r["arm"] in arms]
        n, switch, diff, both = [sum(int(r[k]) for r in subset)
                                 for k in ("pairs","switched","outputs_changed","both")]
        out.append([name,n,switch,f"{diff}/{8*n:,}",both])
    yield from ledger("MODEL_AUDIT", 2, "results/repeat_effects.csv", out)


def protocol():
    out = []
    labels = {"implemented":"Implemented", "unadapted_loader":"Require unchanged Rnj loader",
              "initial_client_driver":"Require initial client driver","both":"Require both"}
    for r in data("harness_bounds"):
        out.append([labels[r["scope"]],r["complete_blocks"],r["complete_projects"],num(r["block_mean_pp"],4),
                    r["hidden_unknown"]+" / "+r["stated_unknown"],
                    num(r["low_pp"],4)+" to "+num(r["high_pp"],4,True)])
    yield from ledger("PROTOCOL_MATRIX", 2, "results/harness_bounds.csv", out)
    disclosure = []
    for name, label in (("implemented", "Implemented configuration"),
                        ("unadapted_loader", "Original Rnj loader"),
                        ("initial_client_driver", "Initial client driver"),
                        ("both", "Both original components")):
        r = one(data("harness_bounds"), scope=name)
        low, high = (100 * F(r[key]) for key in ("low", "high"))
        limits = num(low, 4) if low == high else num(low, 4) + " to " + num(high, 4, True)
        disclosure.append([label, r["complete_blocks"]+"/90", r["complete_projects"]+"/30",
                           r["hidden_unknown"]+" / "+r["stated_unknown"], limits])
    yield from ledger("TRANSPARENT_CHANGES", 3, "results/harness_bounds.csv", disclosure)
    counts = Counter(int(r["http"]) for r in data("doc_links"))
    groups = (("200",(200,)), ("202 or 203",(202,203)),("302",(302,)),("403",(403,)),
              ("405",(405,)),("503",(503,)),("No HTTP status",(0,)))
    out = [[label,sum(counts[n] for n in numbers),None] for label,numbers in groups]
    require(sum(r[1] for r in out)==sum(counts.values()), "unexpected web status")
    yield from ledger("LINK_AUDIT", 2, "results/doc_links.csv", out)


def release_cap():
    count_keys="project original extra combined original_diff extra_diff combined_diff both_none"
    counts=[fields(r,count_keys) for r in data("cap_projects") if int(r["extra"])]
    yield from ledger("CAP",1,"results/cap_projects.csv",counts)
    outcomes=[]
    table=data("cap_profiles")
    for label,series,group in (("Capped","capped","measured"), ("Additional","additional","measured"),
                               ("Union","union","measured"),
                               ("Union with both restrictions","union","supported_imported")):
        x=one(table,profile="panel",series=series,group=group)
        outcomes.append([label,x["projects"],x["different"]+"/"+x["inputs"],
                         *map(pct, fields(x,"pooled_pct equal_project_pct original_pct")),
                         x["different_calls"]+"/"+format(int(x["calls"]),","),
                         *map(pct, fields(x,"equal_project_call_pct original_call_pct"))])
    yield from ledger("CAP",2,"results/cap_profiles.csv",outcomes)
    bounds=[]
    for k,desc in (("pooled_pct","Differing inputs, pooled"),
                   ("equal_project_pct","Differing inputs, equal project"),
                   ("pooled_call_pct","Changed applications, pooled"),
                   ("equal_project_call_pct","Changed applications, equal project")):
        row=one(data("cap_ranges"),metric=k)
        bounds.append([desc,*[pct(100*F(row[name])) for name in ("low","actual","high")]])
    yield from ledger("CAP",3,"results/cap_ranges.csv",bounds)


def sequence():
    summary = data("sequence_summary")
    times, limits = [], []
    for kind, label in (("rows","Probability order"), ("rate_distinct","Unique observation"),
                        ("rate_shared","Shared observation")):
        r=one(summary,series=kind,profile="panel",early="all")
        def residual(k):
            n=int(r["uncovered_"+k])
            m=int(r["changed_calls_"+k])
            unit="switch" if n==1 else "switches"
            return f"{n} {unit}, {m} calls" if n or m else "0"
        limits.append([label if kind=="rows" else "Rate, "+label.lower(),r["blocks"],
                       f'{r["switched"]} / {int(r["pairs"]):,}',r["minimum"],
                       f'{r["above_1"]} / {r["above_2"]}',residual("1"),residual("2")])
        for j,key in enumerate(("file0","file1") if kind=="rows" else ("low","high")):
            pos=f"Probability list, file {j} first" if kind=="rows" else f"{label}, 0.{1+8*j}"
            x=one(summary,series=kind,profile="panel",early=key)
            times.append([pos,x["pairs"],f'{x["min_gap"]} / {float(x["median_gap"]):g} / {x["max_gap"]}',
                          x["switched"], f'{x["first"]} / {x["second"]}' if kind=="rows" else "—",
                          f'{x["optimal"]} / {x["reversed"]}' if kind=="rate_distinct" else "—",
                          x["both_pass"],f'{x["changed_calls"]} / {int(x["calls"]):,}'])
    yield from ledger("SEQUENCE",1,"results/sequence_summary.csv",times)
    yield from ledger("SEQUENCE",2,"results/sequence_summary.csv",limits)


def retrospective():
    """Verify displayed values from exact fractions, including the small strata."""
    risks = data("sort_risks")
    differences = data("sort_mixtures")
    out = []
    for profile,label in (("olmo","OLMo"),("rnj","Rnj"),("gemma","Gemma"),("panel","Equal profiles")):
        def loss(policy):
            return F(one(risks,scope="main",profile=profile,policy=policy)["loss"])
        spread = F(one(differences,scope="main",profile=profile)["slope"])
        require(spread==loss("low")-loss("high"), "ordering sign")
        values = [loss(k) for k in ("stated","posterior","high","low")]+[spread]
        out.append([label,*[num(100*v,4) for v in values]])
    yield from ledger("DISPLAY_ORDER",1,"results/sort_risks.csv results/sort_mixtures.csv",out)

    out = []
    cells = data("sort_cells")
    for policy,label in (("stated","Rate only"),("posterior","Both probability orders within each layout"),
                         ("letterA","The probability of the setting assigned to A first"),
                         ("letterB","The probability of the setting assigned to B first")):
        v = F(one(cells,scope="main",profile="panel",project="P09",policy=policy)["loss"])
        out.append([label,f"{v} = {pct(v*100)}"])
    yield from ledger("CONVENTIONS",1,"results/sort_cells.csv",out)
    out = []
    for level,label in (("project","Project"),("evidence","Also observation and rate"),
                        ("layout","Also assignment and menu"),("profile","Also profile")):
        line = one(data("convention_limits"),profile="panel",level=level,condition="common")
        h,r = F(1,2),F(line["radius"])
        out.append([label,f"[{num(h-r)}, {num(h+r)}]",f'[{num(F(line["floor"]))}, 1]',
                    line["adverse_at_half"]+f" / {len(PIDS)}"])
    yield from ledger("CONVENTIONS",2,"results/convention_limits.csv",out)

    contrasts = [("hidden","stated","Hidden − stated"),("stated","posterior","Stated − posterior"),
                 ("hidden","posterior","Hidden − posterior"),("stated","high","Stated − larger first"),
                 ("stated","low","Stated − smaller first"),("low","high","Smaller − larger first")]
    out = []
    bounds = data("observer_bounds")
    def bound(v):
        return num(100*F(v),4) if F(v) else "0"
    for left,right,label in contrasts:
        parts = []
        typed = set()
        for condition in ("common","by_request"):
            for floor in (0,1):
                r = one(bounds,left=left,right=right,profile="panel",reader="output",
                        condition=condition,floor=floor)
                typed.add(bound(r["typed"]))
                parts.append(f'[{bound(r["minimum"])}, {bound(r["maximum"])}]')
        base, = typed
        out.append([label,base,*parts])
    yield from ledger("OBSERVERS",1,"results/observer_bounds.csv",out)
    out = []
    anchors = data("observer_anchors")
    for contract,label in (("typed","All eight, typed"),
                           ("native","Native document comparison and fixed receivers"),
                           ("ignore_order","Mapping order ignored and fixed receivers")):
        rate = set()
        points = []
        for i in (0,1,5):
            left,right,_ = contrasts[i]
            line = one(anchors,left=left,right=right,profile="panel",subset="combined",contract=contract)
            require(line["distinctions0"]==line["distinctions1"],"common denominator")
            rate.add(line["distinctions0"]+f' / {8*int(line["measured"])}')
            points.append(num(100*F(line["delta"]),4))
        n, = rate
        out.append([label,n,*points])
    yield from ledger("OBSERVERS",2,"results/observer_anchors.csv",out)

    out, costs = [],[]
    for frame,scope,heading,caption in [
            ("R","full","R, topic search","R"),("E","full","E, enriched for assertions","E"),
            ("T","full","T, enriched for operations","T"),("all","full","All three, inventory only","All eligible"),
            ("all","unshared","Remove cross-repository file copies, reapply eligibility","Unshared and re-eligible")]:
        subset = dict(frame=frame,scope=scope)
        funnel = data("body_funnel")
        start = one(funnel,stage="all",**subset)
        out.append([heading,*fields(start,"base_repos base_sites base_strings"),
                    *(one(funnel,stage=key,**subset)["sites"]
                      for key in ("linked","literal","same_sorted","same_compact"))])
        count = one(data("body_totals"),**subset)
        costs.append([caption,*fields(count,"strings compact legacy adaptive one sorted_two ordered_two per_string ordered_any")])
    yield from ledger("BODY_CONTRACTS",1,"results/body_funnel.csv",out)
    yield from ledger("BODY_CONTRACTS",2,"results/body_totals.csv",costs)


def review_capacity():
    table = data("review_budget")
    source = "results/review_budget.csv"
    def record(rule,cap="matched",name="panel"):
        return one(table,capacity=cap,profile=name,rule=rule)
    def conditional(row):
        return "Undefined" if not F(row["accepted"]) else pct(100*F(row["mismatch"])/F(row["accepted"]))
    labels = (("Check alone","uniform","0"),("Order disagreement","disagree","matched"),
              ("Uniform at matched volume","uniform","matched"),
              ("Probability at matched volume","probability","matched"))
    out = []
    for label,rule,cap in labels:
        row = record(rule,cap)
        out.append([label,num(100*F(row["referred"]),3)+"%",
                    *(pct(100*F(row[k])) for k in ("accepted","silent","mismatch")),conditional(row)])
    yield from ledger("REVIEW_BUDGET",1,source,out)
    rules = ("disagree","uniform","probability")
    out = []
    for name,label in (("olmo","OLMo"),("rnj","Rnj adjusted"),("gemma","Gemma"),("panel","All profiles")):
        out.append([label,*(conditional(record(r,name=name)) for r in rules),
                    *fields(record("probability",name=name),"lower equal higher")])
    yield from ledger("REVIEW_BUDGET",2,source,out)
    out = []
    for cap in ("0","1/8","1/4","1/2","1"):
        out.append([cap,pct(100*F(record("uniform",cap)["accepted"])),
                    *(conditional(record(r,cap)) for r in rules)])
    yield from ledger("REVIEW_BUDGET",3,source,out)


def response_rules():
    d=data("response_maps")
    src="results/response_maps.csv"
    arms=("stated","posterior")
    out=[]
    for label,profile in (("OLMo","olmo"),("Rnj adjusted","rnj"),("Gemma","gemma"),("Panel","panel")):
        for a in arms:
            r=one(d,scope="main",arm=a,profile=profile,group="all")
            out.append([label,a.title(),*fields(r,"pairs more opposite split masked masked_calls")])
    yield from ledger("RESPONSE_MAPS",1,src,out)
    out=[]
    for a in arms:
        for label,group in (("All four","four_correct"),("Other","other")):
            r=one(d,scope="main",arm=a,profile="panel",group=group)
            out.append([a.title(),label,*fields(r,"pairs more opposite split"),num(r["signed"],0),
                        num(F(r["contribution"]),4,True)])
    yield from ledger("RESPONSE_MAPS",2,src,out)
    out=[]
    for a in arms:
        for label,scope in (("Panel","main"),("Six original","subset"),
                            ("Six repeat","repeat"),("Code omitted","table")):
            r=one(d,scope=scope,arm=a,profile="panel",group="all")
            out.append([label,a.title(),r["split"]+"/"+r["pairs"],
                        *fields(r,"copy_disagree named_disagree decisions"),
                        *(pct(100*F(r[k])) for k in ("risk","copy_map","named_map"))])
    yield from ledger("RESPONSE_MAPS",3,src,out)


def caller_targets():
    out=[]
    for r in data("cap_targets"):
        if r["left"]=="stated":
            out.append([*fields(r,"project sites pairs switches"),
                        num(100*F(r["request_delta"]),2,True),num(100*F(r["site_delta"]),2,True),
                        *fields(r,"gain_loss loss_gain")])
    yield from ledger("CAP",4,"results/cap_targets.csv",out)


def release_probes():
    out=[]
    for r in data("cap_probes"):
        name={"all":"All","import":"Matching import"}[r["scope"]]
        out.append([name,*fields(r,"unresolved empty equal informative original removed"),
                    pct(100*F(r["removed"])/F(r["original"]))])
    yield from ledger("CAP",5,"results/cap_probes.csv",out)

    policy=[]
    for r in data("cap_policy"):
        policy.append([r["arm"].title(),r["decisions"],
                       *(num(100*F(r[k]),3) for k in
                         ("loss","shared","local0","local1","refuse_true","catch",
                          "random_catch","false_before","false_after"))])
    yield from ledger("CAP",6,"results/cap_policy.csv",policy)


def upper_endpoint():
    records = data("loader_endpoint.json")["comparisons"]
    require([(r["allow_invalid"], r["distinct_projects"]) for r in records] ==
            [(False,False),(False,True),(True,False),(True,True)], "edit scope")
    require(records[2]["levels"] == records[3]["levels"], "distinct restriction at one change")
    out = []
    for selection, mode in zip(records[:3], ("Switch files", "Switch files in distinct projects",
                                             "Switch files or invalidate a reply"), strict=True):
        k = selection["crossings"]["seeded"]["k"]
        require(k == selection["crossings"]["empirical"]["k"], "law-specific minimum")
        row = selection["levels"][k-1]
        out.append([mode, k, *(f"{v:,}" for v in
                             (row["all_sets"],row["seeded_sets"],row["empirical_sets"],row["hits"]["both"]))])
    yield from ledger("LOADER", 3, "results/loader_endpoint.json", out)


def validate(write):
    functions = (assertions,historical,sensitivity,behavior,models,protocol,release_cap,sequence,retrospective,
                 review_capacity,response_rules,caller_targets,release_probes,upper_endpoint)
    checked_rows = [row for func in functions for row in func()]
    count, tables, files = 0, set(), set()
    for r in checked_rows:
        count += len(r["columns"].split())
        tables.add((r["document"], r["table"]))
        files.add(r["document"])
    render(OUT/"supplement_tables.csv", tabulate(checked_rows), write)
    print(count, "cells in", len(checked_rows), "rows from", len(tables), "tables in", len(files), "notes")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    validate(p.parse_args().write)
