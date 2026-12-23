"""A different, direct calculation from per-site records and decision tables.

Use CPython 3.11. No imports from the scoring or selection code. The independent
calculation here is a software cross-check written for this study.
"""
from __future__ import annotations
import argparse
from collections import Counter,defaultdict
import csv
from fractions import Fraction as F
import gzip
import hashlib
import json
from math import isclose,fsum
from pathlib import Path
import random
from .maccontrol import ready


def rows(p):
    with p.open(encoding="utf8",newline="") as f:
        yield from csv.DictReader(f)


def require(test,detail):
    if not test:
        raise ValueError(detail)


def compare(actual,reference,detail):
    if actual in (None,"") or reference in (None,""):
        require(actual in (None,"") and reference in (None,""),(detail,actual,reference))
    elif not isclose(float(actual),float(reference),rel_tol=1e-12,abs_tol=1.1e-8):
        raise ValueError((detail,actual,reference))


def mean(values):
    v=list(values)
    return sum(v,F())/len(v) if v else None


def percent(q):
    return None if q is None else q*100


def source(folder,out):
    roster=list(rows(folder/"roster.csv"))
    meta={r["repo"]:r for r in rows(out/"inventory.csv")}
    require(len(meta)==len(roster)==len({r["repo_id"] for r in roster}),"one record per repository")
    confirmations=Counter()
    ids=set()
    values=defaultdict(dict)
    stream=iter(rows(out/"sites.csv"))
    cutoff=folder/"cutoff.json"
    n=json.loads(cutoff.read_bytes())["recorded_prefix"] if cutoff.exists() else len(roster)
    for i,r in enumerate(roster):
        repo=r["repo"]
        m=meta[repo]
        if i>=n:
            require(m["status"]=="not_attempted" and m["attempts"]=="0" and
                    not any(m[k] for k in ("started","finished","commit","last_bytes","facts_sha256"))
                    and not (folder/"facts"/(r["repo_id"]+".json.gz")).exists(),"untouched suffix")
            continue
        require(m["status"]!="not_attempted","unexpected gap")
        with gzip.open(folder/"facts"/(r["repo_id"]+".json.gz")) as f:
            p=json.load(f)
        require(p["row"]==r and p["status"]==m["status"],"source join")
        if p["status"]!="ok":
            continue
        data=p["facts"]
        require(p["commit"] not in ids and p["commit"]==m["commit"]==data["commit"],"commit")
        ids.add(p["commit"])
        canonical=json.dumps(data,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
        require(hashlib.sha256(canonical).hexdigest()==m["facts_sha256"],"facts")
        for file in data["files"]:
            path=file["path"]
            safe="./"+path if path[:1] in "=+-@\t\r\n" else path
            for panel,line,col,kind,key in file["sites"]:
                v=next(stream)
                require(list(v.values())==[r["frame"],repo,file["subset"],panel,safe,
                        file["sha256"],str(line),str(col),kind,key],"source coordinate")
                confirmations[panel]+=1
        values[r["frame"]][repo]={k:data[k] for k in "ABC"}
    require(next(stream,None) is None,"unexpected sites")
    return values,dict(confirmations)


def sample_locations(out,frame):
    groups={key:defaultdict(list) for key in "ABCD"}
    for r in rows(out/"sites.csv"):
        if r["frame"]==frame:
            groups[r["panel"]][r["repo"]].append(r)
    return groups


def verify_a(out,frame,ref,facts,locations,previous):
    full=defaultdict(list)
    for r in rows(out/"A_fixtures.csv"):
        if r["frame"]==frame:
            full[r["repo"],r["split"]].append(r)
    summaries={(r["repo"],r["split"]):r for r in rows(out/"A_projects.csv") if r["frame"]==frame}
    copies={r["sha256"] for r in rows(out/"shared_test_blobs.csv")}
    linked=defaultdict(set)
    for r in rows(out/"A_links.csv"):
        if r["frame"]==frame:
            linked[r["repo"]].add(r["fixture"])
    deltas={}
    details={}
    for split in ("payload","noncopied","new_payload","linked","file"):
        eligible={}
        for name,features in facts.items():
            vals=features["A"]
            files=defaultdict(set)
            for loc in locations.get(name,[]):
                key=loc["key"]
                if split=="noncopied" and loc["file_sha256"] in copies:
                    continue
                if split=="new_payload" and vals[key]["payload"] in previous:
                    continue
                if split=="linked" and key not in linked[name]:
                    continue
                files[loc["path"]].add(key)
            selected=set().union(*files.values())
            groups={vals[k]["payload"] for k in selected}
            used={}
            if split=="file":
                candidates=[(path,k) for path,keys in files.items() for k in keys]
            else:
                candidates=[("",k) for k in selected]
            for path,k in candidates:
                pool=set().union(*(keys for f,keys in files.items() if f!=path))
                other=[v for v in pool if vals[v]["payload"]!=vals[k]["payload"]]
                if split=="file" and not other:
                    continue
                diff=sum(vals[v]["L"]-vals[v]["C"] for v in other)
                use="C" if diff>=0 else "L"
                value=vals[k]
                used[path,k]=dict(choice=use,training=len(other),adaptive=value[use],
                    C=value["C"],L=value["L"],oracle=min(value["C"],value["L"]),
                    tie_L=value["L"] if diff==0 else value[use])
            scores=full.get((name,split),[])
            require(len(used)==len(scores),("holdout size",split,name))
            for row in scores:
                h=used[row.get("path",""),row["fixture"]]
                require(all(str(val)==row[key] for key,val in h.items()),("holdout",name))
            keep=bool(used) if split=="file" else len(groups)>=2
            require(str(keep)==summaries[name,split]["eligible"],"project eligibility")
            if keep:
                eligible[name]=[h for h in used.values()]
        target=ref if split=="payload" else ref["sensitivity"][split]
        contrast={name:F(sum(h["C"]-h["adaptive"] for h in items),len(items))
                  for name,items in eligible.items()}
        require(target["projects"]==len(contrast),("eligible",split))
        compare(target["mean_reduction_pp" if split=="payload" else "reduction_pp"],
                percent(mean(contrast.values())),("equal repository weighting",split))
        if split=="payload":
            deltas=contrast
            details=eligible
    n=len(deltas)
    missing=sum(r["frame"]==frame and r["status"] not in ("ok","duplicate_commit")
                for r in rows(out/"inventory.csv"))
    limits=[r for r in rows(out/"A_attrition.csv") if r["frame"]==frame]
    require(len(limits)==missing+1,"attrition rows")
    for k,row in enumerate(limits):
        require((int(row["extra_eligible"]),int(row["observed"]),int(row["unscanned"]))==
                (k,n,missing),"attrition denominators")
        for key,value in (("lower_pp",-1),("upper_pp",1)):
            compare(row[key],percent(mean(list(deltas.values())+[value]*k)),key)
        if k:
            compare(float(row["break_even_pp"]),-100*sum(deltas.values())/k,"zero contrast")
        else:
            require(row["break_even_pp"]=="","no missing effect at k=0")
    for key in ("lower_pp","upper_pp","break_even_pp"):
        compare(ref["attrition"][key],limits[-1][key],"outer bounds")
    different=sum(v!=0 for v in deltas.values())
    require(ref["nonzero"]==different and ref["sparse"]==(n<20 or different<10),"sparsity")
    require(ref["decision"]==("inconclusive" if n<2 else
           "met" if sum(deltas.values())>0 else "not met"),"prediction sign")
    if n:
        for method in ("L","C","adaptive","tie_L","oracle"):
            compare(ref[method+"_pct"],percent(mean(mean(r[method] for r in rs)
                        for rs in details.values())),method)
        compare(ref["pooled_reduction_pp"],percent(mean(x["C"]-x["adaptive"]
                for rs in details.values() for x in rs)),"fixture weights")
        owners=defaultdict(list)
        for repo,y in deltas.items():
            owners[repo.split("/")[0].lower()].append(y)
        compare(ref["owner_pp"],percent(mean(mean(vals) for vals in owners.values())),"owner weights")
    if n>=2:
        names=sorted(deltas)
        rng=random.Random(20261222)
        w=[float(deltas[k]) for k in names]
        draws=sorted(fsum(w[int(n*rng.random())] for _ in range(n))*100/n for _ in range(10000))
        for j,k in ((249,"q025_pp"),(9749,"q975_pp")):
            compare(ref[k],draws[j],"composition")
        for row in rows(out/"A_deletion.csv"):
            if row["frame"]==frame:
                compare(row["deletion_pp"],percent(mean(v for k,v in deltas.items()
                        if k!=row["repo"])),"remove project")
        alt=[]
        for name,items in details.items():
            def risk(arm):
                return mean(mean(x[arm] for x in vals) for key,vals in details.items() if key!=name)
            rule=min(("C","L"),key=risk)
            alt.append(mean(x[rule]-x["adaptive"] for x in items))
        compare(ref["sensitivity"]["other_project_constant"]["local_advantage_pp"],
                percent(mean(alt)),"other-project predictor")


def verify_b(out,frame,ref,facts,locations):
    actual=[r for r in rows(out/"B_fixtures.csv") if r["frame"]==frame]
    decks={k:sorted(v["B"],reverse=True) for k,v in sorted(facts.items())}
    order=[]
    while any(decks.values()):
        for k,d in decks.items():
            if d:
                order.append((k,d.pop()))
    require([(r["repo"],r["fixture"]) for r in actual]==order,"B rotation")
    for i,r in enumerate(actual):
        require(int(r["selected"])==(i<200),"rotation count")
        features=facts[r["repo"]]["B"][r["fixture"]]
        require(all(str(v)==r[k] for k,v in features.items()),"request facts")
    for arm,subset in (("all",actual),("rotation",actual[:200])):
        target=ref[arm]
        require(target["n"]==len(subset) and target["distinct_sorted"]==
                len({r["payload"] for r in subset}),"B coverage")
        for k in ("byte_diff","space_diff","decoded_diff","escape_diff","legacy_bytes",
                  "compact_bytes","space_bytes","escape_bytes"):
            require(target[k]==sum(int(r[k]) for r in subset),"B condition "+k)
        totals=defaultdict(list)
        for x in subset:
            totals[x["repo"]].append(int(x["byte_diff"]))
        compare(target["project_byte_diff_pct"],percent(mean(mean(v) for v in totals.values())),"B weights")


def decision_risk(folder):
    """Enumerate the ten worlds directly for a distinguishing input."""
    rates=defaultdict(dict)
    for row in rows(folder/"choices"/"ledgers.csv"):
        name=row["profile"]
        risks=defaultdict(list)
        for r in rows(folder/"choices"/(name+".csv")):
            if r["arm"]=="order":
                continue
            displayed=int(r["shown"])
            choice=None if r["choice"]=="unusable" else int(r["choice"]!=("AB"[int(r["flip"])]))
            rate=int(r["rate"])
            wrong=sum(choice!=(displayed if j<rate else 1-displayed) for j in range(10))
            risks[r["api"],r["arm"]].append((F(wrong,10),int(choice is None)))
        for cond,records in risks.items():
            require(len(records)==16,"choice count")
            rates[name][cond]=tuple(map(mean,zip(*records)))
    return rates


def verify_c(out,frame,ref,facts,locations,rates):
    recorded={(r["subset"],r["profile"]):r for r in rows(out/"C_profiles.csv") if r["frame"]==frame}
    for subset in ("tests","other","all"):
        by_api=defaultdict(lambda:defaultdict(dict))
        for name,sites in locations.items():
            for s in sites:
                if subset=="all" or subset==s["subset"]:
                    feature=facts[name]["C"][s["key"]]
                    by_api[feature["api"]][name][s["key"]]=feature["diff"]
        proportions={op:mean(mean(d.values()) for d in projects.values()) for op,projects in by_api.items()}
        pooled={op:mean(v for d in projects.values() for v in d.values()) for op,projects in by_api.items()}
        unique={op:mean({k:v for d in projects.values() for k,v in d.items()}.values())
                for op,projects in by_api.items()}
        compare(ref[subset]["project_pct"],percent(mean(proportions.values())),"input sensitivity")
        require(ref[subset]["inputs"]==sum(len(d) for p in by_api.values() for d in p.values()),
                "input count")
        for profile,choices in rates.items():
            row=recorded[subset,profile]
            for prefix,weights in (("",proportions),("within_pool_",pooled),("unique_",unique)):
                for arm in ("raw","provided"):
                    risk=[]
                    for op,p in weights.items():
                        high,low=choices[op,arm]
                        risk.append(p*high+(1-p)*low)
                    compare(row[prefix+arm+"_pct"],percent(mean(risk)),("loss",subset,profile,arm))


def verify_d(out,frame,ref,locations):
    for subset in ("tests","other","all"):
        for analysis in ("explicit","including_omitted"):
            projects={}
            for repo,records in locations.items():
                accepted=[(r["path"],r["key"]!="False") for r in records if
                         (r["subset"]==subset or subset=="all") and
                         (analysis!="explicit" or r["key"]!="omitted")]
                if len({k for k,v in accepted})>=2:
                    projects[repo]=accepted
            summary=ref[subset][analysis]
            require(summary["projects"]==len(projects),"setting coverage")
            local=[]
            constant_true=[]
            majority=[]
            overall=Counter(v for cases in projects.values() for k,v in cases)
            for repo,cases in projects.items():
                files=defaultdict(Counter)
                for k,v in cases:
                    files[k][v]+=1
                total=Counter(v for k,v in cases)
                n=len(cases)
                wrong=0
                for c in files.values():
                    remaining=total-c
                    predict=remaining[True]>=remaining[False]
                    wrong+=c[not predict]
                local.append(F(wrong,n))
                constant_true.append(F(total[False],n))
                if len(projects)>=2:
                    others=overall-total
                    majority.append(F(total[others[False]>others[True]],n))
            for key,val in (("local",local),("true",constant_true),("other_calls",majority)):
                compare(summary[key+"_pct"],percent(mean(val)),("option holdout",key))


def run(folder,out,live=False):
    if live:
        ready(folder,"secondary-check")
    summary=json.loads((out/"summary.json").read_bytes())
    facts,counts=source(folder,out)
    previous={r["payload"] for r in rows(folder/"prior_a.csv")}
    rates=decision_risk(folder)
    if set(facts)!={k for k in "RET" if summary["frames"][k]["flow"]["scans"]}:
        raise ValueError("unexpected frames")
    for frame in "RET":
        if not summary["frames"][frame]["flow"]["attempted"]:
            require(set(summary["frames"][frame])=={"flow"},"unobserved frame")
            continue
        if live:
            ready(folder,"secondary-check-"+frame,6)
        loc=sample_locations(out,frame)
        reference=summary["frames"][frame]
        verify_a(out,frame,reference["A"],facts[frame],loc["A"],previous)
        verify_b(out,frame,reference["B"],facts[frame],loc["B"])
        verify_c(out,frame,reference["C"],facts[frame],loc["C"],rates)
        verify_d(out,frame,reference["D"],loc["D"])
        print("Checked frame",frame,len(facts[frame]),flush=True)
        del loc
    print("Verified site coordinates",counts,"and",len(rates),"original profiles",flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--live",action="store_true")
    a=p.parse_args()
    run(a.folder,a.out,a.live)
