"""Independent, outcome-free S9 roster reconstruction and an exploratory overlap audit.

Use the 128 captured search projections only. No search, repository or model
service is contacted. Decisions about the roster do not receive program outcomes.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
import gzip
import json
from pathlib import Path
import re
import sys

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from history import GITHUB, checked_archive, rows, expect
from records import HERE, decode, file_hash, instant, pin, pretty, render, require, sha, tabulate

SEGMENTS=("interim","continuation")
STAGES=("selected","scanned","eligible")
PRIORITY=("priority1","priority2","priority3")


def pct(f):
    return None if f is None else round(float(f*100),10)


def sources(protocol):
    # Read the topic and phrase lists in their original order.
    r = protocol.partition("for each of ")[2].partition(", in that order")[0].split(", ")
    lists = re.findall(r"(?m)(?:^    [^\n]+\n)+",protocol)
    e,t = [[s.strip() for s in b.splitlines()] for b in lists[:2]]
    require((len(r),len(e),len(t))==(8,18,10),"search sources")
    return dict(R=r,E=e,T=t)


def query(frame,phrase):
    if frame=="R":
        return f"topic:{phrase} language:Python is:public archived:false fork:false stars:>=50 size:10..32768"
    return f'"{phrase}" in:file language:Python extension:py size:300..524288'


def read_pages(z):
    plan = sources(z.read(GITHUB+"PROTOCOL.md").decode())
    screening = decode(z.read("inputs/screen.json"))
    for name,digest in screening["sha256"].items():
        pin(z.read(GITHUB+name),digest,"earlier screening program")
    extraction = decode(z.read("inputs/extraction.json"))
    files = [n for n in z.namelist() if n.startswith("inputs/pages/")]
    recorded = list(rows(z,"inputs/search.csv"))
    ledger = {(x["key"],int(x["page"])):x for x in recorded}
    require(len(set(files))==len(files)==len(ledger)==len(recorded)==128,"page inventory")
    grouped = defaultdict(list)
    byid,byname = {},{}
    visited = []
    previous = instant(screening["utc"])
    stats = []
    for frame,phrases in plan.items():
        limit = {"R":1,"E":5,"T":3}[frame]
        for source,phrase in enumerate(phrases,1):
            tag = f"{frame}{source:02}"
            key = (frame,"E" if frame=="E" else phrase)
            for i in range(1,limit+1):
                name = f"inputs/pages/{tag}-{i}.json"
                rec = decode(z.read(name))
                require(rec["key"]==tag and rec["page"]==i and rec["query"]==query(frame,phrase)
                        and rec["last"]==(i==limit) and not rec["failed"],"source and pagination "+tag)
                require(0<=len(rec["rows"])<=rec["count"]<=100 and rec["attempts"]>0,"page counts")
                require(previous<=instant(rec["utc"])<=instant(extraction["utc"]),"search clock")
                previous = instant(rec["utc"])
                visited.append(name)
                take = rec.pop("rows")
                expect(ledger[tag,i],**rec,retained=len(take))
                for item in take:
                    rid,title = item["id"],item["repo"]
                    require(type(rid) is int and rid>0 and title.count("/")==1 and
                            byid.setdefault(rid,title)==title and byname.setdefault(title.lower(),rid)==rid,
                            "ambiguous search ID or repository name")
                    if frame!="R":
                        require(re.fullmatch("(?:[0-9a-f]{40}|[0-9a-f]{64})",item["blob"]),"blob length")
                        flags = [item[k] for k in ("excerpt","test","strong","weak","literal")]
                        require(all(type(x) is bool for x in flags) and (flags[0] or not any(flags[2:])),
                                "inconsistent screening flags")
                grouped[key].extend(take)
                stats.append(dict(frame=frame,phrase=phrase,page=i,utc=rec["utc"],attempts=rec["attempts"],
                       issue=rec["issues"],partial=int(rec["partial"]),reported=rec["total"],rows=rec["count"],
                       retained=len(take),ids=len({x["id"] for x in take}),
                       test_flags=sum(x.get("test",0) for x in take),id64=sum(len(x.get("blob",""))==64 for x in take)))
    require(set(visited)==set(files) and len(visited)==128,"unexpected saved page")
    return grouped,stats


def rank_key(frame,source,hits):
    def score(flag=None):
        return min(3,len({x["blob"] for x in hits if not flag or x[flag]}))
    if frame=="R":
        weights=(0,0,0)
    elif frame=="E":
        weights=(score("strong"),score("weak"),score())
    else:
        require(frame=="T","frame")
        weights=(int(any(x["literal"] for x in hits)),score(),0)
    tie=sha(("github-v2|"+source+"|"+hits[0]["repo"].lower()).encode())
    return tuple(-n for n in weights),tie


def select(grouped,excluded):
    chosen = []
    summary = []
    assigned = set()
    occupied = set()
    for (frame,source),hits in grouped.items():
        size={"R":15,"E":420,"T":16}[frame]
        eligible = [x for x in hits if frame!="E" or x["test"]]
        pool = defaultdict(list)
        for item in eligible:
            if item["repo"].lower() not in excluded:
                pool[item["id"]].append(item)
        keys={rid:rank_key(frame,source,v) for rid,v in pool.items() if rid not in assigned and
              v[0]["repo"].lower() not in occupied}
        require(len(set(keys.values()))==len(keys),"unresolved selection tie")
        order=sorted(keys,key=keys.get)
        picked=order[:size]
        require(picked,"empty stratum")
        border=keys[picked[-1]][0]
        tied=[k for k in order if keys[k][0]==border]
        tied_selected=[k for k in picked if k in tied]
        summary.append(dict(frame=frame,source=source,hits=len(hits),filtered=len(eligible),candidates=len(pool),
                      still_available=len(keys),target=size,selected=len(picked),
                      earlier=len(pool)-len(keys),at_boundary=len(tied),selected_at_boundary=len(tied_selected),
                      cut_priority=" ".join(str(-n) for n in border),long_blob_rows=sum(
                          len(x.get("blob",""))==64 for x in hits),
                      selected_with_long_blob=sum(any(len(x.get("blob",""))==64 for x in pool[k]) for k in picked)))
        for rank,rid in enumerate(picked,1):
            name=pool[rid][0]["repo"]
            require(rid not in assigned and name.lower() not in occupied,"duplicate selection")
            assigned.add(rid)
            occupied.add(name.lower())
            vec,digest=keys[rid]
            chosen.append(dict(frame=frame,source=source,rank=str(rank),repo=name,repo_id=str(rid),
                               **dict(zip(PRIORITY,map(lambda x:str(-x),vec),strict=True)),tie_sha256=digest))
    return chosen,summary


def leave_payload(values):
    """Hold out all fixtures for one payload via subtraction of group totals."""
    totals=Counter()
    grouped=defaultdict(Counter)
    for key,x in values.items():
        require(re.fullmatch("[a-f0-9]{64}",key) and re.fullmatch("[a-f0-9]{64}",x["payload"]),"fixture identity")
        for policy in ("C","L"):
            require(x[policy] in (0,1),"non-binary outcome")
            totals[policy]+=x[policy]
            grouped[x["payload"]][policy]+=x[policy]
    result={}
    for key,x in values.items():
        group=grouped[x["payload"]]
        fit={k:totals[k]-group[k] for k in ("C","L")}
        chosen="L" if fit["L"]<fit["C"] else "C"
        result[key]=dict(payload=x["payload"],C=x["C"],L=x["L"],train_L_errors=fit["L"],
                         train_C_errors=fit["C"],choice=chosen,adaptive=x[chosen])
    n=len(values)
    loss=sum(x["adaptive"] for x in result.values())
    eligible=len(grouped)>=2
    metrics=dict(n=n,groups=len(grouped),eligible=eligible,C_errors=totals["C"],L_errors=totals["L"],
                 adaptive_errors=loss)
    return metrics,result,F(totals["C"]-loss,n) if eligible else None


def s9_bytes(obj):
    # S9 used JSON with ASCII escapes. The S8 request encoder preserves UTF-8.
    return json.dumps(obj,sort_keys=True,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode("ascii")


def check_terminal(item,log,completed):
    for key in ("status","started","finished","commit","facts_sha256","archive_sha256","duplicate_of"):
        require(log[key]==item.get(key,""),"metadata disagreement "+key)
    require(item["attempts"] and len(item["attempts"])==int(log["attempts"]) and
            item["attempts"][-1]["bytes"]==int(log["last_bytes"]),"delivery accounting")
    require(("facts" in item)==(log["status"]=="ok"),"unexpected or missing facts")
    revision=log["commit"]
    delivery=tuple(log[k] for k in ("archive_sha256","facts_sha256","last_bytes"))
    if log["status"] in ("ok","duplicate_commit"):
        require(re.fullmatch(r"[0-9a-f]{40}",revision) and
                all(re.fullmatch(r"[0-9a-f]{64}",h) for h in delivery[:2]),"missing delivery ID")
        if log["status"]=="ok":
            require(revision not in completed and not log["duplicate_of"],"repeated completion")
            completed[revision]=(log["repo_id"],delivery)
        else:
            require(log["duplicate_of"]!=log["repo_id"] and
                    completed.get(revision)==(log["duplicate_of"],delivery),"unmatched duplicate")
    else:
        require(not any(delivery[:2]) and not log["duplicate_of"],"unexpected complete delivery")


def join(z,selected):
    timeline=decode(z.read("results/timeline.json"))
    cut=timeline["interim"]
    require(cut==373,"interim boundary")
    index=list(rows(z,"results/inventory.csv"))
    scored=[x for x in rows(z,"results/A_projects.csv") if x["split"]=="payload"]
    fixtures=[x for x in rows(z,"results/A_fixtures.csv") if x["split"]=="payload"]
    scores={x["repo"]:x for x in scored}
    fields={(x["repo"],x["fixture"]):x for x in fixtures}
    require(len(scores)==len(scored) and len(fields)==len(fixtures),"duplicate outcome")
    rows_out=[]
    completed={}
    for i,(r,log) in enumerate(zip(selected,index,strict=True),1):
        require(log["repo"]==r["repo"] and log["repo_id"]==r["repo_id"] and log["frame"]==r["frame"],
                "outcome order "+str(i))
        require((i<=cut)==(instant(log["finished"])<=instant(timeline["posted"])),"publication segment")
        item=decode(gzip.decompress(z.read("inputs/facts/"+r["repo_id"]+".json.gz")))
        require(item["row"]==r,"outcome identity")
        check_terminal(item,log,completed)
        observed=log["status"]=="ok"
        effect=None
        n=None
        if observed:
            pin(s9_bytes(item["facts"]),item["facts_sha256"],"source fact record")
            metrics,details,effect=leave_payload(item["facts"]["A"])
            n=metrics["n"]
            require(n==int(log["A_unique"]),"fixture count")
            expect(scores.pop(r["repo"]),**metrics)
            for h,v in details.items():
                expect(fields.pop((r["repo"],h)),**v,frame=r["frame"])
        rows_out.append(dict(position=i,frame=r["frame"],source=r["source"],rank=r["rank"],id=r["repo_id"],
           priority=" ".join(r[k] for k in PRIORITY),segment=SEGMENTS[int(i>cut)],status=log["status"],
           scanned=observed,eligible=effect is not None,unique=n,effect=effect,owner=r["repo"].split("/")[0].lower(),
           commit=log["commit"],last_bytes=int(log["last_bytes"]),archive_sha256=log["archive_sha256"]))
    require(not fields and not scores,"unlinked outcomes")
    return rows_out


def overlap(counts):
    totals = [sum(x.values()) for x in counts]
    require(len(counts)==2 and all(totals),"overlap requires two nonempty stages")
    shared = {k for k in set(counts[0])&set(counts[1]) if all(x[k]>0 for x in counts)}
    weights = {k:min(F(g[k],n) for g,n in zip(counts,totals,strict=True)) for k in sorted(shared)}
    coefficient = sum(weights.values(),F())
    require(0<=coefficient<=1,"overlap coefficient")
    return weights,coefficient


def stratify(logs):
    chosen=[r for r in logs if r["frame"]=="E"]
    groups=defaultdict(list)
    for r in chosen:
        groups[r["segment"],r["priority"]].append(r)
    keys=sorted({r["priority"] for r in chosen},reverse=True)
    rows_out=[]
    for k in keys:
        for part in SEGMENTS:
            g=groups[part,k]
            vals=[r["effect"] for r in g if r["eligible"]]
            lo=sum(vals)/len(vals) if vals else None
            rows_out.append(dict(priority=k,segment=part,selected=len(g),scanned=sum(r["scanned"] for r in g),
                    eligible=len(vals),fixtures=sum(r["unique"] for r in g if r["eligible"]),
                    reduction_pp=pct(lo),exact=lo))
    compare=[]
    for level in STAGES:
        sets=[Counter({r["priority"]:r[level] for r in rows_out if r["segment"]==seg}) for seg in SEGMENTS]
        w,total=overlap(sets)
        sides=[]
        for name in SEGMENTS:
            data={r["priority"]:r for r in rows_out if r["segment"]==name}
            mass=sum(data[k][level] for k in w)
            v=None
            if level=="eligible" and total:
                v=sum(value*data[k]["exact"] for k,value in w.items())/total
            sides.append((sum(r[level] for r in data.values()),mass,v))
        (a,c,x),(b,d,y)=sides
        compare.append(dict(stage=level,interim=a,later=b,shared_strata=len(w),common_interim=c,common_later=d,
             overlap_exact=total,overlap_pct=pct(total),interim_adjusted_pp=pct(x),later_adjusted_pp=pct(y),
             adjusted_difference_pp=pct(x-y) if x is not None else None))
    return rows_out,compare


def repeated(logs):
    seen=defaultdict(list)
    for entry in logs:
        if entry["commit"]:
            seen[entry["commit"]].append(entry)
    for revision,items in sorted(seen.items()):
        if len(items)<2:
            continue
        require(sum(x["scanned"] for x in items)<=1,"duplicate committed input contributed twice")
        for r in items:
            yield dict(revision=revision,position=r["position"],frame=r["frame"],status=r["status"],
                       scanned=int(r["scanned"]),eligible=int(r["eligible"]),last_bytes=r["last_bytes"],
                       archive_sha256=r["archive_sha256"])


def run(z,old):
    grouped,search=read_pages(z)
    exclusions={r["repo"].lower() for r in rows(old,"S5/Statistics/external/inventory.csv")}
    require(len(exclusions)==14 and "encode/starlette" in exclusions,"historical exclusions")
    selected,boundary=select(grouped,exclusions|{"kludex/starlette","imranqsl212/airesearch"})
    require(selected==list(rows(z,"inputs/roster.csv")) and len(selected)==700,"independent selection")
    for a,b in zip(boundary,rows(z,"inputs/selection.csv"),strict=True):
        expect(b,**{k:a[k] for k in b})
    longer={x["id"] for group in grouped.values() for x in group if len(x.get("blob",""))==64}
    logs=join(z,selected)
    for part,name in zip(SEGMENTS,("first_E","later_E"),strict=True):
        vals=[r for r in logs if r["frame"]=="E" and r["eligible"] and r["segment"]==part]
        original,=[x for x in rows(z,"results/continuation.csv") if x["scope"]==name and x["condition"]=="original"]
        expect(original,projects=len(vals),unique=sum(r["unique"] for r in vals),
               mean_reduction_pp=100*sum(r["effect"] for r in vals)/len(vals))
    detail,comparisons=stratify(logs)
    census={}
    for frame in ("R","E","T","all"):
        use=[r for r in logs if frame=="all" or r["frame"]==frame]
        pages=[x for x in search if frame=="all" or x["frame"]==frame]
        seen=[x for (k,s),v in grouped.items() if frame=="all" or k==frame for x in v]
        limit=[x for x in boundary if frame=="all" or x["frame"]==frame]
        census[frame]=dict(queries=len({x["phrase"] for x in pages}),pages=len(pages),
            attempts=sum(x["attempts"] for x in pages),partial=sum(x["partial"] for x in pages),
            rows=len(seen),unique_ids=len({x["id"] for x in seen}),id64_rows=sum(x["id64"] for x in pages),
            selected_with_long_id=sum(x["selected_with_long_blob"] for x in limit),
            selected=len(use),distinct_ids=len({r["id"] for r in use}),owners=len({r["owner"] for r in use}),
            commits=sum(bool(r["commit"]) for r in use),unique_commits=len({r["commit"] for r in use if r["commit"]}),
            scanned=sum(r["scanned"] for r in use),eligible=sum(r["eligible"] for r in use),
            at_split_tie=sum(r["selected_at_boundary"] for r in limit if r["at_boundary"]>r["selected_at_boundary"]))
    out=[{**{k:v for k,v in x.items() if k not in ("owner","commit","effect")}, "exact_reduction":x["effect"]} for x in logs]
    return dict(selection_pages=search,selection_boundary=boundary,selection_join=out,selection_revisions=list(repeated(logs)),
                selection_strata=detail,selection_overlap=comparisons),dict(census=census,
                projects_with_long_identifiers=len(longer),selected_any_source=len(longer&{int(r["id"]) for r in logs}),
                note_sha256=file_hash(HERE/"SELECTION_PLAN.md"))


def main():
    opts=argparse.ArgumentParser(description=__doc__)
    opts.add_argument("--write",action="store_true")
    a=opts.parse_args()
    with checked_archive(9) as z,checked_archive(5) as old:
        outputs,summary=run(z,old)
    for name,rows_out in outputs.items():
        render(HERE/"results"/(name+".csv"),tabulate(rows_out),a.write)
    render(HERE/"results/selection.json",pretty(summary),a.write)
    print(summary["census"]["all"])
    print(outputs["selection_overlap"][-1])


if __name__=="__main__":
    main()
