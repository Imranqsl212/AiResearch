"""Offline verification of the separate release cap sensitivity check.

Read the prior census and separate extra receipts. Never execute a library here.
The original capped study and its original assertion joins stay immutable.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from fractions import Fraction as F
from math import comb, prod
from pathlib import Path
import sys

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

import assertions
import dispatch
from design import ARMS, clients, grid, PROFILES
from estimands import partition
from records import (HERE, PIDS, SRC, Source, decode, file_hash, instant, pretty,
                     render, require, sha, tabulate, wire)
from streams import read_all
from upstream import PACKETS, pins
from upstream_extract import CAP
from upstream_verify import (analysis, applied_choices, check_runs, child_info,
                             measurements, metadata)

RECEIPT=HERE/"evidence/cap.jsonl"
OUT=HERE/"results"


def old_csv(name):
    with (OUT/(name+".csv")).open(encoding="utf8",newline="") as f:
        return list(csv.DictReader(f))


def prior_inputs(raw):
    """Enumerate the complement separately from the collection code."""
    for prev in raw:
        sites=prev["screen"]["sites"]
        old=prev["choices"]
        require(not set(old).intersection(prev["excluded"]) and
                old==sorted(sites)[:CAP], "earlier argument order")
        remaining=sorted(set(sites).difference(old))
        for skip in range(0,len(remaining),CAP):
            yield prev,len(old)+skip,remaining[skip:skip+CAP]


def check_scan(row,prev):
    pid=prev["pid"]
    first=row["start_index"]
    original=prev["screen"]
    sites=original["sites"]
    order=sorted(sites)
    scan=row["scan"]
    child_info(scan,pid)
    counts=dict(original["counts"])
    counts["overlap"]=counts["arguments"]-sum(len(sites[h]) for h in order[first:])
    require(scan["counts"]==counts and scan["excluded"]==sha(wire(sorted(prev["excluded"]+order[:first])))
            and scan["files"]==sha(wire(original["files"]))
            and scan["sites"]==sha(wire({h:sites[h] for h in order[first:]})),
            "remaining literals or source census changed")
    require(len(row["gates"])==4 and row["holds"]>=0,"resource records")
    names=("inputs","scan","order-0","order-1")
    for stage,g in zip(names,row["gates"],strict=True):
        normal=g["pressure"]==1 and g["mem_pct"]>=28 and g["reclaimable_kib"]>=900000
        light=g["pressure"]==2 and g["mem_pct"]>=38 and g["reclaimable_kib"]>=1300000
        require(g["label"]==pid+"-tail-"+stage and g["free_mib"]>=6641 and g["swap_delta"]==0
                and 0<=g["cpu"]<=65 and 0<g["peak_kib"]<=100*1024
                and (normal or (stage=="inputs" and light)),"pre-launch health")


def verify_batches(data,panel,raw,extras):
    packages={r["package"]:r["sha256"] for r in data.obj(SRC+"packages.json")}
    _,support=partition(data,panel)
    seals=dict(metadata(data),census=file_hash(PACKETS),note=file_hash(HERE/"CAP_PLAN.md"),
               supplement=file_hash(HERE/"cap_run.py"))
    plan=list(prior_inputs(raw))
    require(len(extras)==len(plan),"incomplete batch count")
    previous=instant(raw[-1]["finished"])
    items=[]
    for (prev,start,expected),record in zip(plan,extras,strict=True):
        pid=prev["pid"]
        require(record["pid"]==pid and record["start_index"]==start and record["choices"]==expected,
                "batches missing, duplicated or reordered")
        require(record["seals"]==seals and record["sdist"]==prev["sdist"]
                and record["clients"]==prev["clients"] and record["wheels"]==prev["wheels"],
                "collection identity")
        require(previous<=instant(record["started"])<=instant(record["finished"]),"batch clock")
        previous=instant(record["finished"])
        require(record["status"]=="measured" and len(record["runs"])==2,
                "incomplete batch, retain unknowns")
        check_scan(record,prev)
        block=check_runs(dict(record,screen=prev["screen"]),panel[pid],packages,support[pid])
        require(all(item["measured"] for item in block),"repeat or explicit-reference failure")
        items.extend(block)
    return items


def project_counts(raw,old,added):
    combined=old+added
    ids={(x["project"],x["input_sha256"]) for x in combined}
    expected={(r["pid"],h) for r in raw for h in r["screen"]["sites"]}
    require(ids==expected and len(ids)==len(combined) and all(x["measured"] for x in combined),
            "incomplete or duplicated argument census")
    for r in raw:
        pid=r["pid"]
        source=set(r["choices"])
        full=[x for x in combined if x["project"]==pid]
        before=[x for x in old if x["project"]==pid]
        tail=[x for x in added if x["project"]==pid]
        require({x["input_sha256"] for x in before}==source,"selection changed")
        counts=Counter(x["result"] for x in tail)
        yield dict(project=pid,original=len(before),extra=len(tail),combined=len(full),
                   original_diff=sum(x["different"] for x in before),
                   extra_diff=sum(x["different"] for x in tail),
                   combined_diff=sum(x["different"] for x in full),
                   both_none=sum(x["file0"]==x["file1"]=="value NoneType" for x in full),
                   extra_supported=sum(x["supported"] for x in tail),
                   extra_imported=sum(x["imported"] for x in tail),
                   extra_unsupported=sum(not x["supported"] for x in tail),
                   **{k:counts[k] for k in ("same_return","distinct_returns","same_exception",
                                          "distinct_exceptions","one_exception")},
                   verification_failures=sum(x["result"].endswith("failure") for x in tail))


def range_counts(total,different,size):
    """Feasible counts in a fixed-size subset, with endpoint multiplicities."""
    require(0<=different<=total and 0<size<=total,"subset dimensions")
    same=total-different
    low=max(0,size-same)
    high=min(size,different)
    ways={i:comb(different,i)*comb(same,size-i) for i in range(low,high+1)}
    require(sum(ways.values())==comb(total,size),"subset accounting")
    return low,high,ways


def ranges(projects,details):
    """The four contrasts have fixed denominators and non-negative coefficients.

    A low or high disagreement count in every project attains all four endpoints
    simultaneously. The enumeration here is combinatorial, not resampling.
    """
    active=[r for r in projects if r["combined"]]
    lower,upper,actual,counts=[],[],[],[]
    for r in active:
        m=r["original"]
        low,high,ways=range_counts(r["combined"],r["combined_diff"],m)
        d=r["original_diff"]
        require(d in ways and m==min(r["combined"],CAP),"original outside cap range")
        positions=[x for x in details if x["group"]=="measured" and x["project"]==r["project"]]
        pairs=sum(x["pairs"] for x in positions)
        flips=sum(x["switches"] for x in positions)
        require(len(positions)==3 and 0<=flips<=pairs and pairs>0,"paired scope")
        counts.append(dict(project=r["project"],available=r["combined"],different=r["combined_diff"],
                           chosen=m,low=low,actual=d,high=high,pairs=pairs,flips=flips,
                           ways_low=ways[low],ways_actual=ways[d],ways_high=ways[high],
                           subsets=sum(ways.values())))
        def terms(k):
            return k,F(k,m),k*flips,F(k*flips,m*pairs)
        lower.append(terms(low))
        upper.append(terms(high))
        actual.append(terms(d))
    denoms=(sum(x["chosen"] for x in counts),len(counts),
            sum(x["chosen"]*x["pairs"] for x in counts),len(counts))
    metrics=("pooled_pct","equal_project_pct","pooled_call_pct","equal_project_call_pct")
    results=[]
    for index,(name,denom) in enumerate(zip(metrics,denoms,strict=True)):
        raw=[F(sum(q[index] for q in series),denom) for series in (lower,actual,upper)]
        require(0<=raw[0]<=raw[1]<=raw[2]<=1,"unordered subset range")
        results.append(dict(metric=name,denominator=denom,
            **{k:str(x) for k,x in zip(("low","actual","high"),raw,strict=True)},
            **{k:round(float(100*x),10) for k,x in zip(("low_pct","actual_pct","high_pct"),raw,strict=True)}))
    return counts,results


def resolve_sites(raw,panel,extras):
    """Read the earlier static receipts without copying any new literal text."""
    logs=[decode(x) for x in assertions.FILE.read_bytes().splitlines()]
    indexed={}
    for record in extras:
        for h,a,b in record["runs"][0]["rows"]:
            key=(record["pid"],h)
            require(key not in indexed,"duplicate additional result")
            indexed[key]=("additional",*[x[0]+":"+x[-1] for x,y in (a,b)])
    sites=[]
    for pid,prev,entry in zip(PIDS,raw,logs,strict=True):
        require(entry["pid"]==prev["pid"]==pid,"assertion order")
        _,rows=assertions.validate(pid,entry,prev,assertions.fingerprint(pid,panel[pid],prev))
        sites.extend(rows)
    require(tabulate(sites)==(OUT/"assertion_sites.csv").read_bytes(),"prior join changed")
    revised=[]
    for row in sites:
        key=row["project"],row["input_sha256"]
        if row["match"]=="unknown":
            origin,a,b,status=assertions.match(indexed.get(key),row["expected_sha256"])
            require(origin=="additional","unmatched site, retain unknown")
            row=dict(row,origin=origin,file0=a,file1=b,match=status)
        else:
            require(key not in indexed,"reused an earlier measurement")
        revised.append(row)
    extra=[s for s in revised if s["origin"]=="additional"]
    require(len(extra)==14 and len(revised)==65
            and len({(s["project"],s["input_sha256"]) for s in revised})==62,
            "static screen denominators")
    return extra,revised


def expectations(raw,panel,extras,bank):
    extra,all_sites=resolve_sites(raw,panel,extras)
    modes=[]
    for scope,rows in (("additional",extra),("union",all_sites)):
        modes.extend(dict(series=scope,**row) for row in assertions.groups(rows))
    paired=list(assertions.paired_expectations(all_sites))
    require(len(paired)==3 and all(x["project"]=="P10" and x["measured"] for x in paired),
            "P10 pairs")
    traces=[]
    # Re-read the paired replies and compare match indicators for each source
    # expectation separately. If both choices match it, it cannot flip.
    for row in old_csv("assertion_links"):
        pid=row["project"]
        lane=bank["main",row["profile"]]
        seqs=[int(row[k+"_seq"]) for k in ("first","second")]
        a,b=sorted((d for d in lane.values() if d.index in seqs),key=lambda x:x.task.first)
        require(a.task.pid==pid=="P10" and a.task.arm=="posterior" and a.task.first==0 and
                b.task==a.task._replace(first=1) and [a.index,b.index]==seqs and
                [a.choice,b.choice]==[int(row[k+"_file"]) for k in ("first","second")],
                "pair identity")
        for pair in paired:
            def matches(kind,file):
                return pair[kind+"_match"] in ("only"+str(file),"both")
            omitted=tuple(int(matches("baseline",d.choice)) for d in (a,b))
            explicit=tuple(int(matches("specified",d.choice)) for d in (a,b))
            opposing=int(omitted!=omitted[::-1] and explicit==omitted[::-1])
            require(opposing==(a.choice!=b.choice)*pair["exclusive_opposites"],"opposed expectations")
            traces.append(dict(project=pid,profile=row["profile"],first_seq=a.index,second_seq=b.index,
                               first_file=a.choice,second_file=b.choice,input_sha256=pair["input_sha256"],
                               series=pair["origin"],omitted_first=omitted[0],omitted_second=omitted[1],
                               explicit_first=explicit[0],explicit_second=explicit[1],opposing_change=opposing))
    keys={(x["profile"],x["first_seq"],x["input_sha256"]) for x in traces}
    require(len(keys)==len(traces)==72,"three arguments by 24 order pairs")
    return extra,modes,paired,traces,all_sites


def caller_misses(sites):
    """Miss counts by chosen default, retaining each source call's keyword."""
    require(sites,"no coverage")
    misses=[0,0]
    for s in sites:
        require(s["match"] in {"both","only0","only1","neither"} and
                s["mode"] in {"omitted","explicit0","explicit1"},"unresolved site")
        for f in (0,1):
            active=f if s["mode"]=="omitted" else int(s["mode"][-1])
            misses[f]+=int(s["match"] not in ("both","only"+str(active)))
    return misses


def compare_targets(sites,panel,bank):
    """Post hoc, by covered project. Count each richer-arm reply exactly once."""
    for pid,c in panel.items():
        linked=[s for s in sites if s["project"]==pid]
        if not linked:
            continue
        miss=caller_misses(linked)
        for left,right in (("hidden","stated"),("stated","posterior")):
            # Marginalize the richer prompt back to its less informative mate.
            # The request is weighted identically before and after each switch.
            flow=Counter()
            reused=Counter()
            odds=Counter()
            for m in PROFILES:
                lane=bank["main",m]
                for t,reply in lane.items():
                    if t.pid!=pid or t.arm!=right:
                        continue
                    mate=t._replace(arm=left,first=-1,rate=-1 if left=="hidden" else t.rate)
                    a,b=lane[mate].choice,reply.choice
                    require(a in (0,1) and b in (0,1),"missing physical selection")
                    reused[m,mate]+=1
                    wrong=(10-t.p0(),t.p0())
                    simulated=(wrong[a]-wrong[b])*sum(c.mask)
                    release=miss[a]-miss[b]
                    flow.update(pairs=1,old_one=a,new_one=b,switched=int(a!=b),
                                request=simulated,sites=release,
                                more_likely=int(simulated>0),less_likely=int(simulated<0),
                                more_matches=int(release>0),fewer_matches=int(release<0),
                                gain_loss=int(simulated>0 and release<0),
                                loss_gain=int(simulated<0 and release>0))
                    odds[m,mate]+=t.p0()
            n=flow["pairs"]
            require(n==(24 if c.ambiguous else 48)*(2 if right=="posterior" else 1)
                    and set(reused.values())=={2} and all(odds[k]==2*k[1].p0() for k in reused),
                    "unbalanced pairs")
            require(flow["sites"]==(flow["old_one"]-flow["new_one"])*(miss[1]-miss[0]),
                    "site composition")
            request=F(flow["request"],80*n)
            release=F(flow["sites"],len(linked)*n)
            yield dict(project=pid,left=left,right=right,sites=len(linked),
                       omitted=sum(s["mode"]=="omitted" for s in linked),
                       miss0=miss[0],miss1=miss[1],left_replies=len(reused),pairs=n,
                       old_one=flow["old_one"],new_one=flow["new_one"],switches=flow["switched"],
                       request_gains=flow["more_likely"],request_losses=flow["less_likely"],
                       site_gains=flow["more_matches"],site_losses=flow["fewer_matches"],
                       gain_loss=flow["gain_loss"],loss_gain=flow["loss_gain"],
                       request_delta=str(request),site_delta=str(release),
                       request_pp=round(float(100*request),10),site_pp=round(float(100*release),10))


def policy_block(client, sites, decisions):
    """Integrate each selected file over both target requests in a single block."""
    miss = caller_misses(sites)
    n = len(decisions)
    require(n and len(client.tests) == 8, "no decisions or missing test inputs")
    flow = Counter()
    for task, choice in decisions:
        p = task.p0()
        require(type(choice) is int and choice in (0, 1) and p in (1, 5, 9), "policy choice")
        flow["file1"] += choice
        flow["shared"] += miss[choice]
        for truth, weight in enumerate((p, 10-p)):
            changes = sum(pair[choice] != pair[truth] for pair in client.tests)
            flow["loss"] += weight*changes
            if client.checks[choice] == client.checks[truth]:
                flow["check"] += weight
                flow["fp"] += weight*bool(changes)
                if miss[choice]:
                    flow["catch" if changes else "refuse_true"] += weight
    block = {k:F(flow[k], 10*n) for k in ("check", "fp", "catch", "refuse_true")}
    refused = block["catch"] + block["refuse_true"]
    block.update(shared=F(flow["shared"], n*len(sites)), local0=F(miss[0],len(sites)),
                 local1=F(miss[1],len(sites)), loss=F(flow["loss"], 80*n),
                 accepted=block["check"]-refused, remaining=block["fp"]-block["catch"],
                 random_catch=refused*block["fp"]/block["check"] if block["check"] else F())
    require(0 <= block["remaining"] <= block["accepted"] <= block["check"] <= 1,
            "unbalanced veto")
    return flow["file1"], block


def policy_comparison(sites, panel, bank, replay):
    """Use only projects with a literal site. Weight each project and profile equally."""
    covered = {r["project"] for r in sites}
    require(covered and covered <= panel.keys(), "missing site coverage")
    by_key = {(r["project"],r["profile"],r["arm"]):r for r in replay}
    require(len(by_key) == len(replay) == len(panel)*len(PROFILES)*len(ARMS), "dispatch blocks")
    for arm in ARMS:
        totals = []
        choices = ones = 0
        for pid in sorted(covered):
            client = panel[pid]
            linked = [r for r in sites if r["project"] == pid]
            tasks = [t for t in grid(pid,client.ambiguous) if t.arm == arm]
            for m in PROFILES:
                lane = bank["main",m]
                require(all(lane[t].state == "valid" for t in tasks), "incomplete choice")
                count, block = policy_block(client, linked, [(t,lane[t].choice) for t in tasks])
                record = by_key[pid,m,arm]
                require((record["file_1"], record["decisions"]) == (count, len(tasks))
                        and all(record[k] == round(float(100*block[v]), 10)
                                for k,v in zip(dispatch.FIELDS, ("loss","check","fp"), strict=True)),
                        "policy disagrees with keyword replay")
                totals.append(block)
                choices += len(tasks)
                ones += count
        means = {k:sum(r[k] for r in totals)/len(totals) for k in totals[0]}
        for key,num,den in (("false_before","fp","check"),("false_after","remaining","accepted")):
            means[key] = means[num]/means[den] if means[den] else None
        row = dict(arm=arm, projects=len(covered), sites=len(sites), decisions=choices, file1=ones)
        for k,v in means.items():
            row[k] = str(v) if v is not None else ""
            row[k+"_pct"] = round(float(100*v), 10) if v is not None else ""
        yield row


def return_sets(items, imported):
    """Select a potential question without seeing choices, requests or hidden results."""
    available, separate, seen = set(), set(), set()
    for r in items:
        pid = r["project"]
        key = pid, r["input_sha256"]
        require(pid in PIDS and key not in seen and r["measured"] == 1, "incomplete argument census")
        seen.add(key)
        if imported and not r["imported"]:
            continue
        if r["result"] in ("same_return", "distinct_returns"):
            available.add(pid)
            if r["result"] == "distinct_returns":
                separate.add(pid)
        else:
            require(r["result"] in ("same_exception","distinct_exceptions","one_exception"),
                    "unexpected comparison")
    return available, separate


def probe_limits(items,panel,bank):
    """Post hoc. A perfect answer can resolve the request where two returns differ."""
    pools = {key:return_sets(items, key == "import") for key in ("all","import")}
    unresolved = {pid for pid,c in panel.items() if c.both}
    risk = {}
    for pid in PIDS:
        c = panel[pid]
        tasks = [t for t in grid(pid,c.ambiguous) if t.arm == "posterior"]
        misses = 0
        for m in PROFILES:
            for t in tasks:
                ans = bank["main",m][t]
                require(ans.state == "valid" and ans.choice in (0,1), "unknown posterior choice")
                misses += t.p0() if ans.choice == 1 else 10-t.p0()
        # A wrong setting is a false pass iff both pass and a withheld call differs.
        risk[pid] = (F(misses,10*len(tasks)*len(PROFILES))
                     if c.both and any(c.mask) else F())
    total = sum(risk.values(),F())/len(PIDS)
    for scope,(available,separate) in pools.items():
        eligible = unresolved & separate
        recovered = sum((risk[p] for p in eligible),F())/len(PIDS)
        yield dict(scope=scope, unresolved=len(unresolved), empty=len(unresolved-available),
                   equal=len((unresolved & available)-separate), informative=len(eligible),
                   projects=" ".join(sorted(eligible)), original=str(total), removed=str(recovered),
                   share_pct=round(float(100*recovered/total),10) if total else "")


def derive(data,path,write):
    require(not write or path.resolve()==RECEIPT.resolve(),"use retained evidence for public tables")
    panel=clients(data)
    raw=[decode(r) for r in PACKETS.read_bytes().splitlines()]
    _,old=measurements(data,pins(data),panel,raw)
    extras=[decode(r) for r in path.read_bytes().splitlines()]
    added=verify_batches(data,panel,raw,extras)
    projects=list(project_counts(raw,old,added))
    bank,_,_=read_all(data,panel)
    metrics=[]
    for name,items,records in (("capped",old,raw),("additional",added,extras),
                               ("union",old+added,raw+extras)):
        table,details=analysis(items,panel,bank)
        applied_choices(records,items,bank,details)
        if name=="capped":
            require(tabulate(table)==(OUT/"upstream_profiles.csv").read_bytes(),
                    "changed capped comparison")
        metrics.extend(dict(series=name,**x) for x in table)
    counts,bounds=ranges(projects,details)
    base,=[x for x in metrics if x["series"]=="capped" and x["group"]=="measured"
            and x["profile"]=="panel"]
    require(all(b["actual_pct"]==base[b["metric"]] for b in bounds),"range check")
    sites,modes,pairs,links,all_sites=expectations(raw,panel,extras,bank)
    targets=list(compare_targets(all_sites,panel,bank))
    limits=list(probe_limits(old+added,panel,bank))
    # Recheck the actual keyword results for both baselines before projecting legacy costs.
    replay,summary,_=dispatch.verify(data)
    require(summary["receipt_sha256"]=="8a6958efb10a40bb2d14e7f84b96d97abf1cb06a2bc4bb2492270a221c0092cf",
            "unexpected scope comparison input")
    policy=list(policy_comparison(all_sites,panel,bank,replay))
    report=dict(start=extras[0]["started"],finish=extras[-1]["finished"],prior=len(old),
                additional=len(added),union=len(old)+len(added),
                source_projects=sum(x["extra"]>0 for x in projects),
                combined_results=dict(Counter(r["result"] for r in old+added)),
                explicit_linked=sum(r["sites"] for r in modes if r["series"]=="union" and r["mode"]!="omitted"),
                explicit_agree=sum(r["specified"] or 0 for r in modes if r["series"]=="union"),
                matched_sites=sum(r["sites"]-r["unknown"] for r in modes if r["series"]=="union"),
                extra_results=dict(Counter(r["result"] for r in added)),
                extra_calls=4*sum(len(t["rows"]) for e in extras for t in e["runs"]),
                scanner_processes=len(extras),execution_processes=sum(len(e["runs"]) for e in extras),
                min_free_mib=min(g["free_mib"] for e in extras for g in e["gates"]),
                maximum_kib=max(t["peak_kib"] for e in extras for t in [e["scan"],*e["runs"]]),
                holds=sum(e["holds"] for e in extras),
                expanded_sites=len(sites),expanded_arguments=len({s["input_sha256"] for s in sites}),
                paired_arguments=len(pairs),paired_applications=len(links),
                opposing_changes=sum(q["opposing_change"] for q in links),
                additional_opposing_changes=sum(q["opposing_change"] for q in links if q["series"]=="additional"),
                subsets=prod(q["subsets"] for q in counts),receipt=file_hash(path))
    if path.resolve()==RECEIPT.resolve():
        for name,rows in (("projects",projects),("items",added),("profiles",metrics),("ranges",bounds),
                          ("subsets",counts),("sites",sites),("modes",modes),("pairs",pairs),("links",links),
                          ("targets",targets),("probes",limits),("policy",policy)):
            render(OUT/("cap_"+name+".csv"),tabulate(rows),write)
        render(OUT/"cap.json",pretty(report),write)
    print(report)
    for m in metrics:
        if m["profile"]=="panel" and m["group"]=="measured":
            print(m["series"],m["projects"],m["different"],"/",m["inputs"],
                  m["equal_project_pct"],m["different_calls"],"/",m["calls"])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",type=Path,default=RECEIPT,help="inspect fresh receipts")
    parser.add_argument("--write",action="store_true",help="write derived files for retained evidence")
    args=parser.parse_args()
    with Source() as z:
        derive(z,args.check,args.write)
