"""Retain the initial 373, track fresh ranks separately and reconstruct the entire fixed sample."""
from __future__ import annotations
from argparse import ArgumentParser
from collections import Counter,defaultdict
from datetime import datetime,timezone
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import sys
from ..github_sample import acquire, analyze, audit_snapshots, choices, layout, report, validate
from ..github_sample.compatible import load_roster
from ..extension import external

HERE=Path(__file__).resolve().parent
FIRST=373

def require(value,why):
    if not value:
        raise ValueError(why)

def verify_timeline(folder,roster):
    meta=json.loads((folder/"interim-373.json").read_bytes())
    plan=json.loads((acquire.HERE/"publication.json").read_bytes())
    restart=(folder/"continuation.utc").read_text().strip()
    time=plan["time_utc"]
    require(plan["sha256"]==acquire.ex.file_hash(acquire.HERE/"PROTOCOL.md")
            and len(roster)==meta["selected"]==700 and meta["recorded_prefix"]==FIRST
            and meta["last_id"]==roster[FIRST-1]["repo_id"] and meta["next_id"]==roster[FIRST]["repo_id"]
            and meta["roster_sha256"]==acquire.ex.file_hash(folder/"roster.csv")
            and meta["last_record_utc"]<time<restart,"study timeline")
    locked=(folder/"lock.utc").read_text().strip()
    screening=json.loads((folder/"screen.json").read_bytes())["utc"]
    first_page=min(r["utc"] for r in choices.rows(folder/"search.csv") if r["failed"]=="False")
    extraction=json.loads((folder/"extraction.json").read_bytes())["utc"]
    stopped=meta["stopped_utc"]
    rank=0
    first=None
    last=None
    for row,entry in analyze.records(folder,roster):
        if entry["status"]=="not_attempted":
            continue
        rank+=1
        if rank==1:
            first=entry["started"]
        last=entry["finished"]
        if rank<=FIRST:
            require(entry["finished"]<time,"interim ranks")
        else:
            require(restart<=entry["started"]<=entry["finished"]<="2026-12-22T20:45:00Z","late ranks")
    require(locked<=screening<first_page<extraction<=first<=meta["last_record_utc"]<time<stopped<restart,
            "order of collection events")
    ranges=[]
    for path in sorted(folder.glob("receipt-c22g*.json")):
        meta=json.loads(path.read_bytes())
        transfer=json.loads((folder/path.name.replace("receipt-","transfer-")).read_bytes())
        i=transfer["start"]-1
        require(transfer["roster"]==acquire.ex.file_hash(folder/"roster.csv") and
                transfer["ids"]==sha256(acquire.ex.serialize([[r["repo"],r["repo_id"]]
                                       for r in roster[i:]])).hexdigest(),"remote selection")
        require(transfer["utc"]<=meta["start"]<=meta["end"] and transfer["count"]==meta["total"]
                and meta["python"].startswith("3.11."),"worker")
        for k,digest in transfer["scripts"].items():
            if k.startswith("study/") and k.endswith(".py") and not k.endswith(("compatible.py","__init__.py")):
                require(acquire.ex.file_hash(HERE.parents[1]/k[6:])==digest,"source "+k)
        require(set(meta["records"])=={r["repo_id"] for r in roster[i:i+meta["count"]]},"remote records")
        if meta["count"]:
            ranges.append([i+1,i+meta["count"]])
    remote={k for lo,hi in ranges for k in range(lo,hi+1)}
    require(not remote or max(remote)<=rank and len(remote)==sum(b-a+1 for a,b in ranges),"range overlap")
    return dict(interim=FIRST,selected=len(roster),attempted=rank,local=rank-len(remote),
                cpu=len(remote),remote_ranges=ranges,restart=restart,posted=time,
                local_plan=locked,screening=screening,first_search_record=first_page,
                extraction_lock=extraction,first_attempt=first,interim_stop=stopped,
                last_attempt_finished=last)

def summarize(projects):
    rows=sorted((r for r in projects if r["eligible"]),key=lambda r:r["repo"])
    result=external.aggregate_a(rows)
    deletion=result.pop("deletion",{})
    delta=[layout.delta(r) for r in rows]
    if delta:
        require(result["mean_reduction_pp"]==external.pct(sum(delta),len(rows)),"arithmetic")
    result.update(gains=sum(r["gained"] for r in rows),losses=sum(r["lost"] for r in rows),
                  improved=sum(x>0 for x in delta),worse=sum(x<0 for x in delta),
                  equal=sum(x==0 for x in delta),
                  sparse=len(rows)<20 or sum(x!=0 for x in delta)<10,
                  minimum=min(deletion.values(),default=None),maximum=max(deletion.values(),default=None))
    return result

def prefix_comparison(folder,out):
    roster=load_roster(folder/"roster.csv")
    timeline=verify_timeline(folder,roster)
    earlier={r["payload"] for r in choices.rows(folder/"prior_a.csv")}
    owners={r["repo"].split("/")[0].lower() for r in roster[:FIRST]}
    scans={}
    for j,(row,entry) in enumerate(analyze.records(folder,roster),1):
        if entry["status"]!="ok":
            continue
        feats=entry["facts"]["A"]
        scans[row["repo"]]=(j,row["frame"],feats)
        if j<=FIRST:
            earlier.update(r["payload"] for r in feats.values())
    results=[]
    for scope,lo,hi in (("first_E",121,373),("later_E",374,540),
                        ("all_E",121,540),("topic_R",1,120),("operation_T",541,700)):
        frame=scope[-1]
        require({r["frame"] for r in roster[lo-1:hi]}=={frame},"frame order")
        items=[(repo,features) for repo,(j,group,features) in scans.items() if lo<=j<=hi]
        for name in (("original","novel_payload","different_owner","both_filters")
                     if scope=="later_E" else ("original",)):
            projects=[]
            for repo,data in items:
                if name in ("different_owner","both_filters") and repo.split("/")[0].lower() in owners:
                    continue
                keys=Counter({k:1 for k,r in data.items() if name not in ("novel_payload","both_filters")
                              or r["payload"] not in earlier})
                _,project=layout.grouped(data,keys)
                projects.append(dict(repo=repo,**project))
            result=summarize(projects)
            result.update(scope=scope,condition=name,lo=lo,hi=hi,scheduled=hi-lo+1,
                          attempted=max(0,min(timeline["attempted"],hi)-lo+1),scans=len(items),
                          retained=len(projects))
            results.append(result)
    analyze.table(out,"continuation",results)
    index={r["scope"]:r for r in results if r["condition"]=="original"}
    require(index["first_E"]["projects"]==61 and index["first_E"]["unique"]==392,"earlier eligibility")
    for k in ("projects","unique","gains","losses","improved","worse","equal"):
        require(index["first_E"][k]+index["later_E"][k]==index["all_E"][k],"additivity "+k)
    full=json.loads((out/"summary.json").read_bytes())
    for frame,name in zip("RET",("topic_R","all_E","operation_T")):
        for k in ("projects","unique","mean_reduction_pp","adaptive_pct","C_pct","q025_pp","q975_pp"):
            require(index[name].get(k)==full["frames"][frame].get("A",{}).get(k,0 if k in ("projects","unique") else None),"different "+frame+k)
    (out/"timeline.json").write_text(json.dumps(timeline,sort_keys=True,indent=2)+"\n")
    return timeline,results

def num(x):
    return "—" if x is None else f"{x:.2f}".replace("-","−")

def matched_cases(rows):
    """Compare two local predictors on the same scorable path–fixture pairs."""
    reference={}
    tests={}
    for v in rows:
        if v["frame"]!="E" or v["split"] not in ("payload","file") or v["eligible"]!="True":
            continue
        key=(v["repo"],v["fixture"])
        index=reference if v["split"]=="payload" else tests
        if v["split"]=="file":
            key=(*key,v["path"])
        require(key not in index,"duplicate comparison key")
        index[key]=v
    out=defaultdict(Counter)
    for key,y in sorted(tests.items()):
        x=reference[key[:2]]
        require(all(x[k]==y[k] for k in ("L","C","payload")),"different test")
        require(0<int(y["training"])<=int(x["training"]),"training cases")
        c,a,b=map(int,(x["C"],x["adaptive"],y["adaptive"]))
        require({a,b,c}<={0,1},"binary losses")
        record=out[key[0]]
        record.update(dict(n=1,compact=c,payload=a,file=b,
                          moves=int(x["choice"]!=y["choice"]),reduced=int(a>b),increased=int(a<b)))
    for repo,rec in sorted(out.items()):
        require(rec["file"]-rec["payload"]==rec["increased"]-rec["reduced"],"paired losses")
        yield dict(repo=repo,**rec)


def matched_holdout(out,reference):
    """Exploratory comparison after learning the full E and file-holdout results."""
    sample=list(matched_cases(choices.rows(out/"A_fixtures.csv")))
    require(len(sample)==reference["projects"] and sum(x["n"] for x in sample)==reference["fixtures"],
            "common file holdout")
    if not sample:
        return []
    analyze.table(out,"matched_file_projects",sample)
    comparisons=[]
    # Keep the GitHub plan's choices() draw, distinct from the OSF randrange() draw.
    from math import lcm
    from random import Random
    n=len(sample)
    denominator=lcm(*(x["n"] for x in sample))
    cases=sum(x["n"] for x in sample)
    for left,right in (("compact","payload"),("compact","file"),("payload","file")):
        delta=[(x[left]-x[right])*(denominator//x["n"]) for x in sample]
        gain=external.pct(sum(delta),n*denominator)
        if (left,right)==("compact","file"):
            require(gain==reference["reduction_pp"],"holdout contrast")
        def percent(field):
            return external.pct(sum(F(x[field],x["n"]) for x in sample),n)
        lo=hi=None
        if n>1:
            rng=Random(external.SEED)
            dists=sorted(sum(rng.choices(delta,k=n)) for _ in range(10000))
            lo,hi=[external.pct(dists[j],n*denominator) for j in (249,9749)]
        comparisons.append(dict(left=left,right=right,projects=n,cases=cases,
            left_pct=percent(left),right_pct=percent(right),gain_pp=gain,low_pp=lo,high_pp=hi,
            improved=sum(x>0 for x in delta),tied=sum(x==0 for x in delta),worse=sum(x<0 for x in delta)))
    analyze.table(out,"matched_file",comparisons)
    return comparisons


def guide(folder,out):
    time,rows=prefix_comparison(folder,out)
    full=json.loads((out/"summary.json").read_bytes())
    matched=matched_holdout(out,full["frames"]["E"]["A"]["sensitivity"]["file"])
    from . import related
    linked=related.run(out,full["frames"]["E"]["A"])
    content=["# What other tests in the same project predict","",
        f"The ledger contains {time['attempted']} acquisition records for 700 fixed positions. "
        f"The original computer handled {time['local']} and a separate private CPU worker handled "
        f"{time['cpu']}. The change in host preserved the order and the interpreter series. "
        "Each record documents an attempt or a reason for exclusion. A scan is a completed extraction. "
        "A project needs at least two different normalized expectations for the grouped holdout.",
        "",f"The first {FIRST} records preceded the public timestamp of the second plan. "
        "Their results were known before continuation. Later E ranks are a lower-ranked subset of the same search. "
        "An extra sensitivity drops expectations whose normalized payload appeared in the 14-release sample "
        "or any earlier scan, drops owner names seen in ranks 1–373, or applies both restrictions. "
        "We recompute training sets and eligibility after filtering. None of these restrictions changes the E rule.",
        "",report.table(["Ranks","Filter","Scans","Eligible","Expectations","Compact %","Local %","Gain (pp)",
                         "2.5%","97.5%","Improved","Tied","Worse"],[
            [f"{r['lo']}–{r['hi']}",r["condition"].replace("_"," "),r["scans"],r["projects"],r["unique"],
             num(r["C_pct"]),num(r["adaptive_pct"]),num(r["mean_reduction_pp"]),num(r.get("q025_pp")),
             num(r.get("q975_pp")),r["improved"],r["equal"],r["worse"]] for r in rows]),
        "","A positive gain means fewer exact byte mismatches. Intervals resample complete projects within the specified set. "
        "Small groups with fewer than 20 projects or fewer than 10 changing projects are flagged in continuation.csv. "
        "An empty group has no estimate. The search was targeted and may include related projects.",
        ""]
    if matched:
        content.extend(["## Matched file comparison","",
            "After learning the full results, we compared the two holdouts on identical scorable E path–fixture pairs. "
            "Both procedures remove the evaluated payload. The file procedure also removes other examples from the evaluation file. "
            "Each path–fixture pair counts once within project. Each contributing project has equal weight. Positive differences favor the second method.",
            "",report.table(["First","Second","Projects","Cases","First %","Second %","Gain (pp)","2.5%","97.5%"],
                           [[z["left"],z["right"],z["projects"],z["cases"],num(z["left_pct"]),num(z["right_pct"]),
                             num(z["gain_pp"]),num(z["low_pp"]),num(z["high_pp"])] for z in matched]),""])
    content.extend(["## Dependence on shared tests","",
        "This additional analysis followed inspection of the full estimates. Projects are connected when an identical test file "
        "contributes an assertion to each. We draw entire connected groups with replacement, keeping projects equally weighted. "
        "A separate calculation drops shared test files and reconstructs both training sets. These checks leave the planned result unchanged.",
        "",report.table(["Input","Comparison","Projects","Groups","Largest","Gain (pp)","2.5%","97.5%","Equal groups (pp)"],
        [[v["scope"],v["comparison"].replace("_"," "),v["projects"],v["groups"],v["largest"],num(v["delta_pp"]),
          num(v.get("low_pp")),num(v.get("high_pp")),num(v["equal_group_pp"])] for v in linked]),"",
        "All payload uses each eligible project's distinct assertions once. The other three comparisons use the same path–fixture pairs "
        "for both procedures. Each contrast subtracts the error rate of the second method from the first. In the first row the reference is always compact.",
        "","## Other measurements",""])
    for frame in "RET":
        f=full["frames"][frame]
        flow=f["flow"]
        content.append(f"### Frame {frame}\n")
        content.append(f"{flow['attempted']}/{flow['selected']} attempted. {flow['scans']} scanned. "
            +" · ".join(f"{k} {n}" for k,n in sorted(flow["status"].items()))+".\n")
        if not flow["attempted"]:
            continue
        a=f["A"]
        c=f["C"]["all"]
        line=(f"For A the sensitivity estimates are {num(a['sensitivity']['file']['reduction_pp'])} points "
            f"under file holdout and {num(a['sensitivity']['noncopied']['reduction_pp'])} after deleting shared blobs.")
        if a["attrition"]["unscanned"]:
            line+=(f" If all {a['attrition']['unscanned']} unscanned, nonduplicate projects were eligible and each could "
                f"contribute any difference from −100 to 100 points, the mean could range from "
                f"{num(a['attrition']['lower_pp'])} to {num(a['attrition']['upper_pp'])} points.")
        content.append(line+"\n")
        content.append(f"For C, {c['inputs']} distinct project–operation–input combinations came from {c['projects']} "
            f"projects across {c['operations']} operations. The settings differed on {c['sensitive']} of them. "
            f"Giving each operation and then each contributing project equal weight yields {num(c['project_pct'])}% "
            f"distinguishable, versus {num(c['old_pct'])}% for the corresponding constructed inputs. "
            "This reweights recorded answers without querying a model on the repository.\n")
    content.append("A concerns exact JSON assertions. B concerns request encodings. C reweights historical decisions. "
        "D predicts written settings across files. Refer to summary.json and the prefixed tables, including empty analyses. "
        "No installed repository, model-generated patch or test suite was run for this part of the study.")
    return "\n".join(content)+"\n"

def calculate(folder,out):
    require(sys.version_info[:2]==(3,11),"CPython 3.11")
    roster=load_roster(folder/"roster.csv")
    require(len(list((folder/"facts").glob("*.json.gz")))==700 or (folder/"cutoff.json").exists(),
            "No aggregate results before cutoff")
    original=report.guide
    report.guide=lambda path:guide(folder,path)
    try:
        analyze.run(folder,out)
    finally:
        report.guide=original
    audit_snapshots.check(folder,out,out/"audit",True)

def compare(left,right):
    def manifest(p):
        return {f.name:acquire.ex.file_hash(f) for f in p.iterdir()
                if f.is_file() and f.name!="audit_commits.csv" and f.suffix in (".csv",".json",".md")}
    a=manifest(left)
    b=manifest(right)
    require(a and a==b,"Outputs differ "+str([k for k in set(a)|set(b) if a.get(k)!=b.get(k)]))
    print("Byte-identical tables and reports",len(a))

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("calculate","validate","compare"))
    p.add_argument("folder",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    dict(calculate=calculate,validate=validate.run,compare=compare)[a.action](a.folder,a.out)
