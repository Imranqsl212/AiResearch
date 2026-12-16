"""Tabulate module location and whole-module editing with explicit routing costs."""
import argparse
import gzip
import json

from ..record import ROOT,RUNS,check,create,finished
from ..module_scope.plan import PROFILES_USED,ELIGIBLE,source_index
from ..transfer.checks import corpus
from .crossing import MODELS,table

HERE = ROOT/"module_scope"
OUT = HERE/"RESULTS.md"
ROUTES = {"excerpt":"Excerpt","open":"Open","asc":"Asc","desc":"Desc"}
TASKS = {"U01":"Pydantic","U07":"TextBlob","U09":"python-slugify"}
ARMS = {"confirmed":"Explicit","masked":"Masked","raw":"Raw","posterior":"Posterior"}


def locations(summary):
    rows = []
    rates = []
    for k,m in MODELS.items():
        totals = summary[k]["location"]["totals"]
        check(totals["multicandidate"]==20 and totals["trivial"]==2 and totals["revisions"]==10,
              "path denominators")
        rates.append([m,totals["hits"],totals["both"],totals["stable"],totals["trivial_hits"],totals["invalid"]])
    def label(r):
        return "Invalid" if r["selected"] is None else ("Hit" if r["correct"] else "Miss")
    for name,pair in sorted(summary["t"]["location"]["units"].items()):
        item = next(iter(pair.values()))
        uid = item["uid"]
        case,project = corpus()[uid]
        series = [uid,case["project"],item["revision"],item["choices"]]
        for k in MODELS:
            unit = summary[k]["location"]["units"][name]
            check(set(pair)==set(unit),"missing order")
            for order in ("asc","desc"):
                series.append(label(unit[order]) if order in unit else "—")
            if len(unit)==1:
                series.append("—")
            else:
                x,y = (unit[j]["selected"] for j in ("asc","desc"))
                series.append("Yes" if x and x==y else "No")
        rows.append(series)
    check(len(rows)==12,"revision count")
    return [table(["Profile","Hits /20","Both /10","Stable /10","One path /2","Invalid /22"],rates),
            "The locator sees only a behavior description and a numbered directory. Reversing the "
            "paths also renumbers them. Stable means the same valid path in both orders. It can be "
            "wrong twice. Revision numbers are zero-based within project.",
            table(["ID","Project","Revision","Paths","Q asc","Q desc","Q stable","G asc","G desc","G stable"],rows)]


def counts(cell,unit):
    a,b = cell["guarded"],cell["strict"]
    check(a["rows"]==b["rows"]==unit and a["working_mass"]==a["faulty_mass"]==5*unit,"outcome mass")
    check(sum(cell["delivery"].values())==unit,"delivery")
    check(a["repaired_mass"]==b["repaired_mass"] and
          a["kept_mass"]-b["kept_mass"]==a["invalid_working_mass"],"invalid handling")
    return [unit,a["valid"],cell["delivery"].get("not_sent",0),5*unit,
            b["kept_mass"],a["kept_mass"],a["repaired_mass"]]



def explicit(summary):
    rows = []
    for k,m in MODELS.items():
        for key,label in ROUTES.items():
            p = summary[k]
            a = p["results"][key]["confirmed"]
            n,valid,skipped,weight,kept,guarded,repaired = counts(a,24)
            sub = [counts(p["projects"][u][key]["confirmed"],8) for u in ELIGIBLE]
            check(all(sum(z[j] for z in sub)==x for j,x in enumerate(counts(a,24))),"project totals")
            check(all(v%10==0 for v in (kept,guarded,repaired)) and weight==120,"explicit support")
            rows.append([m,label,valid,skipped,kept//10,guarded//10,repaired//10,
                         *(z[-1]//10 for z in sub)])
    return table(["Profile","Access","Valid /24","No file /24","Keep S /12","Keep G /12","Fix /12",
                  "U01 /4","U07 /4","U09 /4"],rows)


def outcomes(summary):
    rows = []
    for k,m in MODELS.items():
        for arm,display in ARMS.items():
            for route,label in ROUTES.items():
                cell = summary[k]["results"][route][arm]
                rows.append([m,display,label,*counts(cell,12 if arm=="masked" else 24)])
    return table(["Profile","View","Access","Cases","Valid","No file","Each class","Keep S","Keep G","Fix"],rows)



def funnel(grades,summary):
    rows = []
    for k,m in MODELS.items():
        p = summary[k]
        for target in (None,False,True):
            group = [g for g in grades[k] if target is None or (g["view"]=="confirmed" and
                     (g["confirmation"]!=g["start"])==target)]
            n = len(group)
            check(n==(84 if target is None else 12),"funnel size")
            def reached(g,order):
                uid = g["uid"]
                rev = source_index(uid,g["start"])
                return p["location"]["units"][uid+"-"+str(rev)][order]["correct"]
            stage = "All" if target is None else "Fix" if target else "Keep"
            visible = [sum(reached(g,order) for g in group) for order in ("asc","desc")]
            named = [g for g in group if g["destination"]=="target"]
            check(all(g["destination"]=="target" for g in group if g["kind"] in ("same","change")),
                  "admitted file must name correct definition")
            rows.append([m,stage,n,*visible,sum(g["finish"]=="length" for g in group),
                         sum(g["kind"]=="keep" for g in group),len(named),sum(g["valid"] for g in named),
                         sum(g["joint"] is not None for g in named),
                         sum(g["joint"]==1-g["start"] for g in named)])
    return table(["Profile","Order","Rows","Asc","Desc","Limit","KEEP","Named","Admit","Pass","Switch"],rows)


def delivery(grades,summary):
    rows = []
    for k,m in MODELS.items():
        for uid,name in TASKS.items():
            group = [g for g in grades[k] if uid==g["uid"]]
            check(len(group)==28,"project support")
            totals = [sum(g["destination"]==t for g in group)
                      for t in ("keep","target","neighbor","unknown_name","not_one_function","syntax","malformed")]
            check(sum(totals)==28,"targeting labels")
            rows.append([m,name,*totals])
        check(sum(summary[k]["targeting"].values())==84,"targeting check")
    return table(["Profile","Project","Keep","Target","Neighbor","Unknown","Other","Syntax","Format"],rows)


def scope(pairs):
    rows = []
    for k,m in MODELS.items():
        for uid,name in [(None,"Locate"),*TASKS.items()]:
            e = [x for r,x in pairs[k] if (r["meta"]["mode"]=="locate" if uid is None else
                 r["meta"]["mode"]=="edit" and r["meta"]["uid"]==uid)]
            check(len(e)==(22 if uid is None else 28),"cost support")
            contexts = [x["input_tokens"]+x["output_tokens"] for x in e]
            rows.append([m,name,len(e),max(x["input_tokens"] for x in e),max(x["output_tokens"] for x in e),
                         max(contexts),sum(n>=4096 for n in contexts),sum(x["input_tokens"] for x in e),
                         sum(x["output_tokens"] for x in e),round(sum(x["seconds"] for x in e),1)])
    return table(["Profile","Queries","N","Max in","Max out","Max sum","≥4096",
                  "Total in","Total out","Seconds"],rows)


def identical(pairs):
    rows = []
    for k,m in MODELS.items():
        for uid,name in TASKS.items():
            contexts = {}
            for r,e in pairs[k]:
                meta = r["meta"]
                if meta["uid"]!=uid or meta.get("view")!="confirmed":
                    continue
                group = contexts.setdefault((meta["start"],meta["producer"]),{})
                group[meta["confirmation"]] = (r["prompt"],e["response"],e["finish"])
            same = both = cut = 0
            check(len(contexts)==4,"paired explicit requests")
            for a in contexts.values():
                t,u = a[0],a[1]
                check(len(t[0])==len(u[0]) and sum(x!=y for x,y in zip(t[0],u[0]))==1,
                      "unexpected order difference")
                same += t[1]==u[1]
                both += t[1]==u[1] and t[2]==u[2]=="stop"
                cut += "length" in (t[2],u[2])
            rows.append([m,name,4,same,both,cut,8-same])
    return table(["Profile","Project","Pairs","Same reply","Same, both stop","Either at limit","Ceiling /8"],rows)


def transitions(summary):
    rows = []
    outcomes = ["same","changed","gained","lost","neither"]
    for k,m in MODELS.items():
        t = summary[k]["transitions"]
        for view,label in ARMS.items():
            g = [t.get(view+"_"+x,0) for x in outcomes]
            check(sum(g)==(12 if view=="masked" else 24),"transition coverage")
            rows.append([m,label,*g])
    return table(["Profile","Evidence","Same","Opposite","Gained","Lost","Neither"],rows)


def render(summary,grades,pairs):
    return "\n\n".join([
        "# Can the editor find the change in a complete file?",
        "Two independent questions separate finding the file from editing it. The locator sees the "
        "package paths. The editor sees the correct open file regardless of what the locator chose. "
        "Routing the saved edit only after a correct location simulates a third service. "
        "The [protocol](README.md) fixes the eligible modules and comparison.",
        "## What happens on an explicit change order?",
        "Each profile has 12 requests to switch behavior and 12 to preserve it across three projects. "
        "Excerpt reuses the short function setting. Open supplies the entire correct module with "
        "the target name removed from the instructions. Asc and Desc use those same replies only if "
        "the locator selected the right file with paths listed in ascending or descending order. "
        "A skipped edit does not count as a valid answer.",
        explicit(summary),
        "Keep S requires a valid delivery. Keep G also credits the unchanged installation after an "
        "invalid submission or a routing miss. Both rules require a passing changed behavior for a fix. "
        "A syntactically admitted edit that fails both behaviors receives no preservation credit. "
        "U01 is Pydantic, U07 is TextBlob and U09 is python-slugify. The last three columns split the fixes.",
        "## Which file did the locator choose?",
        *locations(summary),
        "The ten nontrivial revisions come from eight projects. Two one-file revisions are controls. "
        "Q denotes Qwen3 and G denotes Granite in the path table. The path list alone can reveal "
        "a suggestive name. There is no search, navigation or second attempt.",
        "## Which definition did the open-file response name?",
        funnel(grades,summary),
        "Asc and Desc count eligible routes, using the same locator choice for all rows from one revision. "
        "Limit counts completions stopped for length. KEEP is literal. Named counts a parse with one "
        "synchronous top-level function and the requested implementation name. Among these, Admit "
        "also requires the delivery checks, Pass means the joint tests identify either behavior, and "
        "Switch means they identify the opposite behavior. In All, a switch need not be desired.",
        delivery(grades,summary),
        "Each row covers 28 open-file requests. Target is the intended function name. Neighbor is "
        "a different existing top-level definition. Unknown means a new name. Other means the "
        "parsed reply has zero or multiple synchronous top-level definitions. Syntax counts failure "
        "of the Python parser. Format includes missing fences and length stops.",
        "## Can a downstream reader recover an instruction from the answer text?",
        identical(pairs),
        "The paired requests differ in one letter. Same compares the entire response including "
        "whitespace. With the rest of the request fixed, identical messages require at least one "
        "error per pair from a reader given only that text and the common context. The ceiling "
        "allows hindsight on distinguishable pairs. It excludes time, order, finish codes and direct "
        "access to the client's letter. It does not measure a working editor.",
        "## All histories and access routes",
        "Cases, Valid and No file count assignments. Each class and the three success columns "
        "use tenths of a case. Each class is the denominator for both working and faulty starts. "
        "Divide successes by that column for class rates. For example, four complete repairs on "
        "12 explicit faults would appear as 40 out of 120. Masked uses equal masses. Raw and Posterior "
        "integrate over the stated deck probabilities.",
        outcomes(summary),
        "From Excerpt to Open, Same means the same behavior passes both times under the guard. "
        "Opposite means the other behavior passes in Open. Gained and Lost concern identifying a "
        "passing behavior, regardless of the client's need. Neither means neither submission gets a "
        "behavioral grade. These cells count paired submissions.",
        transitions(summary),
        "## Reported service use",
        scope(pairs),
        "Each limit is 4,096 context tokens. Output caps are 48 for Locate and 1,152 for the editor. "
        "Max sum is the largest per-answer sum of reported input and output counts. These counters "
        "alone cannot certify absence of truncation. Asc and Desc are replays and add no model calls.",
        "The comparison changes location cues, instructions, length, open-file context and time "
        "together. The three cases were selected for module size. An editor that fixes nothing can "
        "show no additional routing cost despite missing files. No independence across orders, "
        "revisions or repeated editor contexts is assumed.",
        "[All coordinates](summary.json) · [Delivery records](grades.json.gz) · "
        "[Independent replay](../recount_edges/modules.json) · [Cross-check](../consistency_edit/modules.json)"
    ])+"\n"


def build():
    check(all((RUNS/("modules_"+k)/"seal.json").is_file() for k in PROFILES_USED),"both rosters required")
    summary = json.loads((HERE/"summary.json").read_bytes())["profiles"]
    grades = json.loads(gzip.decompress((HERE/"grades.json.gz").read_bytes()))
    pairs = {k:finished(RUNS/("modules_"+k))[1] for k in PROFILES_USED}
    for k in PROFILES_USED:
        extracted = {r["trial_id"]:e["finish"] for r,e in pairs[k] if r["meta"]["mode"]=="edit"}
        check(extracted=={g["trial_id"]:g["finish"] for g in grades[k]} and len(extracted)==84,"IDs")
    return render(summary,grades,pairs)


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    opt = p.parse_args()
    content = build()
    if opt.write:
        create(OUT,content)
    check(OUT.read_text()==content,"module report drift")
    print("Verified open-file and routing comparison",len(content),"characters")
