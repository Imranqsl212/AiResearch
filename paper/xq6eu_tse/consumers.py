"""Offline audit of three exploratory downstream compatibility studies.

No consumer implementation or producer package is imported. The 24 original
readbacks are reconstructed a second way directly from the archived results.
"""
from __future__ import annotations

import argparse
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import re
import sys

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from consumer_run import EVIDENCE, FRAMES, PLAN, UPSTREAM, identity, tag
from design import ARMS, BITS, PROFILES, Task, clients, type_tree
from records import DEADLINE, HERE, Source, decode, file_hash, instant, pretty, render, require, sha, tabulate, wire
from streams import VALID, read_all
from upstream_extract import encode

KINDS = ("producer","fixed","coordinated")
SOURCES = ("withheld","release")
HEX = re.compile("[0-9a-f]{64}")
REPEAT = EVIDENCE.with_name("consumers_repeat.jsonl")


def mean(xs):
    v = list(xs)
    return sum(v,F())/len(v)


def pct(v):
    return round(float(100*v),10)


def decode_line(text,swap):
    """Direct signed delta decoder at scale 10^5, for the finite P11 cases."""
    at = [0,0]
    index = bits = accum = 0
    result = []
    for char in text:
        digit = ord(char)-63
        require(0<=digit<=63 and bits<=30,"polyline character or range")
        accum += (digit%32)<<bits
        if digit>=32:
            bits += 5
            continue
        at[index] += -(accum//2+1) if accum%2 else accum//2
        if index==1:
            result.append(tuple(v/100000 for v in at[::-1 if swap else 1]))
        index = 1-index
        bits = accum = 0
    require(index==bits==0,"incomplete coordinate")
    return result


def recover(pid,value,setting):
    """Independent finite reconstruction. Reject operations outside this frame."""
    if pid=="P11":
        return decode_line(value,setting)
    output = {}
    if pid=="P19":
        for action,path,edits in value:
            require(action=="add" and path=="" and edits,"unexpected patch for empty dictionary")
            for k,v in edits:
                require(k not in output,"overlapping patch entries")
                output[k] = v
    else:
        require(pid=="P21" and setting in ("underscore","dot"),"unknown splitter")
        sep = {"underscore":"_","dot":"."}[setting]
        for k,v in value.items():
            names = k.split(sep)
            node = output
            for s in names[:-1]:
                node = node.setdefault(s,{})
                require(type(node) is dict,"incompatible nesting")
            require(names[-1] not in node,"overlapping keys")
            node[names[-1]] = v
    return output


def check_value(item,reader):
    if item["status"]=="raises":
        require(set(item)=={"status","name"} and item["name"].isidentifier(),"exception class")
        return
    require(item["status"]=="value" and HEX.fullmatch(item["typed"]),"value type tag")
    if reader:
        require(set(item)=={"status","typed","normalized"} and HEX.fullmatch(item["normalized"]),
                "reader shape")
    else:
        require(set(item)=={"status","typed","read"} and len(item["read"])==2,"producer shape")
        for result in item["read"]:
            check_value(result,True)


def key(out,reader=True):
    if out["status"]=="raises":
        return ("raises",out["name"])
    return ("value",out["normalized" if reader else "typed"])


def value(row,a,t,kind,ref=False):
    """Return the equivalent observation as a tagged value or an exception."""
    require(kind in KINDS and a in BITS and t in BITS,"endpoint")
    prod = row["pairs"][a][int(ref)]
    if kind=="producer":
        return key(prod,False)
    r = a if kind=="coordinated" else t
    return key(prod["read"][r])


def one_receipt(data,client,old,r,prev):
    pid = client.pid
    require(r["status"]=="complete" and len(r["runs"])==2 and not client.ambiguous,"incomplete receiver")
    for k,v in identity(data,client,old).items():
        require(r[k]==v,"changed pin "+pid+" "+k)
    require(max(prev,instant(old["finished"]))<=instant(r["started"]) and
            r["minimum_free_mib_so_far"]>=6144 and r["waits_so_far"]>=0,"audit clock or disk")
    prev = instant(r["started"])
    runs = r["runs"]
    for i,run in enumerate(runs):
        require(prev<=instant(run["started"])<=instant(run["ended"])<=instant(r["ended"]),"execution time")
        require(run["order"]==[i,1-i] and run["pid"]==pid,"ambiguous receiver run")
        prev = instant(run["ended"])
    require(("rescan" in r)==bool(old["choices"]),"release rescan")
    for x in [*runs,*([r["rescan"]] if old["choices"] else [])]:
        require(x["isolation"]=="read-only-v1" and x["python"].startswith("3.11.") and
                0<x["peak_kib"]<120*1024,"receiver environment")
    rows = runs[0]["rows"]
    require(rows==runs[1]["rows"][::-1],"receiver order disagreement")
    inputs = client.spec["inputs"][2:]
    expected = [("withheld",sha(encode(x))) for x in inputs]+[("release",h) for h in old["choices"]]
    require([(x["source"],x["digest"]) for x in rows]==expected and
            len({h for s,h in expected})==len(rows),"missing, repeated or extra inputs")
    originals = data.obj(f"Inputs/Executions/{pid}-0.json")["calls"][2:]
    require(len(old["runs"])==(2 if old["choices"] else 0),"release execution count")
    previous = {row[0]:row[1:] for row in old["runs"][0]["rows"]} if old["choices"] else {}
    require(set(previous)==set(old["choices"]),"no upstream run")
    for i,row in enumerate(rows):
        check_value(row["original"],True)
        require(len(row["pairs"])==2,"two settings")
        if i<8:
            require(row["original"]==tag(pid,inputs[i],type_tree),"original input digest")
        for a,pair in enumerate(row["pairs"]):
            candidate,reference = pair
            require(candidate==reference and candidate["status"]=="value","producer or reference failure")
            check_value(candidate,False)
            if i<8:
                old_call = originals[i]["selected"][a]
                require(old_call[0]=="value" and old_call[-1]==candidate["typed"],"archived file output")
                for t,setting in enumerate(client.spec["options"]):
                    expected_read = recover(pid,old_call[1],setting)
                    require(candidate["read"][t]==tag(pid,expected_read,type_tree),
                            "manual and package readbacks disagree "+pid)
            else:
                for side in BITS:
                    y = previous[row["digest"]][a][side]
                    require(y[0]=="value" and y[2]==pair[side]["typed"],"release return differs")
    return rows


def validate(data,panel,receipt):
    old = {r["pid"]:r for r in map(decode,UPSTREAM.read_bytes().splitlines())}
    records = list(map(decode,receipt.read_bytes().splitlines()))
    require([r["pid"] for r in records]==list(FRAMES),"receiver inventory")
    prev = instant(DEADLINE)
    tested = {}
    for r in records:
        pid = r["pid"]
        tested[pid] = one_receipt(data,panel[pid],old[pid],r,prev)
        prev = instant(r["ended"])
    return records,tested


def describe(pid,source,items):
    for i,row in enumerate(items):
        # Recovery bits index the producer first and the fixed consumer second.
        original = key(row["original"])
        recovered = {(a,t):int(value(row,a,t,"fixed")==original) for a,t in product(BITS,repeat=2)}
        matched = [value(row,a,a,"coordinated") for a in BITS]
        yield dict(project=pid,source=source,ordinal=i+1,execution_index=i+2 if source=="withheld" else None,
                   input_sha256=row["digest"],
                   producer=int(value(row,0,0,"producer")!=value(row,1,0,"producer")),
                   fixed0=int(value(row,0,0,"fixed")!=value(row,1,0,"fixed")),
                   fixed1=int(value(row,0,1,"fixed")!=value(row,1,1,"fixed")),
                   coordinated=int(matched[0]!=matched[1]),
                   **{f"recover{a}{t}":v for (a,t),v in recovered.items()},
                   both_miss_same=int(matched[0]==matched[1]!=original),
                   reader_exceptions=sum(v["status"]=="raises" for p in row["pairs"] for v in p[0]["read"]))


def choice(bank,profile,task):
    d = bank["main",profile][task]
    require(d.task==task and d.state==VALID and type(d.choice) is int and d.choice in BITS,
            "requires valid complete decisions")
    return d


def opportunities(pid,bank,arm,profile):
    profiles = PROFILES if profile=="panel" else (profile,)
    rates = (-1,) if arm=="hidden" else (1,9)
    orders = BITS if arm=="posterior" else (-1,)
    for p,flip,menu,o,rate,first in product(profiles,BITS,BITS,BITS,rates,orders):
        task = Task(pid,arm,flip,menu,o,rate,first)
        d = choice(bank,p,task)
        weights = (5,5) if arm=="hidden" else tuple(rate if t==o else 10-rate for t in BITS)
        yield p,d,weights


def mismatch(row,a,t,kind):
    return value(row,a,t,kind)!=value(row,t,t,kind,ref=True)


def risk(pid,source,items,bank,arm,profile,kind):
    # Loss relative to the requested readback and exact recovery of the input
    # are two separate questions. A shared loss of precision affects only one.
    count = lost = miss = 0
    for _,d,weights in opportunities(pid,bank,arm,profile):
        count += 1
        a = d.choice
        for row,t in product(items,BITS):
            lost += weights[t]*mismatch(row,a,t,kind)
            if kind!="producer":
                miss += weights[t]*(value(row,a,t,kind)!=key(row["original"]))
    base = 10*count*len(items)
    require(count=={"hidden":8,"stated":16,"posterior":32}[arm]*(3 if profile=="panel" else 1),
            "full arm coverage")
    return dict(project=pid,source=source,inputs=len(items),profile=profile,arm=arm,endpoint=kind,
                actions=count,weighted_calls=base,weight_lost=lost,loss=F(lost,base),
                loss_pct=pct(F(lost,base)),input_failure=F(miss,base) if kind!="producer" else None)


def orders(pid,source,items,bank):
    pairs = changed = 0
    wire = fixed0 = fixed1 = coordinated = expected = 0
    for p,d,weights in opportunities(pid,bank,"posterior","panel"):
        if d.task.first!=0:
            continue
        e = choice(bank,p,d.task._replace(first=1))
        pairs += 1
        a,b = d.choice,e.choice
        changed += a!=b
        for row in items:
            wire += value(row,a,0,"producer")!=value(row,b,0,"producer")
            coordinated += value(row,a,0,"coordinated")!=value(row,b,0,"coordinated")
            diff = [value(row,a,t,"fixed")!=value(row,b,t,"fixed") for t in BITS]
            fixed0 += diff[0]
            fixed1 += diff[1]
            expected += sum(w*different for w,different in zip(weights,diff,strict=True))
    require(pairs==48 and all(0<=x<=changed*len(items) for x in (wire,fixed0,fixed1,coordinated)),
            "paired posterior")
    return dict(project=pid,source=source,inputs=len(items),pairs=pairs,switches=changed,
                applications=pairs*len(items),producer=wire,fixed0=fixed0,fixed1=fixed1,
                fixed_expected=F(expected,10),coordinated=coordinated)


def witness(data,client,bank,case,by_input):
    """Reconstruct only a public, registered example. Release inputs remain hashed."""
    pid = client.pid
    i = next(r["execution_index"] for r in by_input if r["source"]=="withheld" and r["producer"])
    row = data.obj(f"Inputs/Executions/{pid}-0.json")["calls"][i]
    files = [c[1] for c in row["selected"]]
    readers = [[recover(pid,x,t) for t in client.spec["options"]] for x in files]
    uid = {task.uid():task for task in bank["main",case["profile"]] if task.pid==pid}
    trace = []
    for name in ("x","y"):
        d = choice(bank,case["profile"],uid[case[name+"_uid"]])
        require(d.index==int(case[name+"_seq"]) and d.choice==int(case[name+"_choice"]) and
                d.request==case[name+"_request"] and d.letter==case[name+"_reply"],"trace link")
        trace.append(dict(index=d.index,uid=d.task.uid(),request=d.request,letter=d.letter,file=d.choice,
                          file_sha256=client.source_hashes[f"client{d.choice}.py"]))
    require(trace[0]["file"]!=trace[1]["file"],"need a changed file")
    return dict(project=pid,execution_index=i,withheld_index=i-1,argument=client.spec["inputs"][i],
                options=client.spec["options"],producer=files,consumer_by_file_and_setting=readers,
                profile=case["profile"],path=case["raw"],t0=case["p0"],rows=trace)


def pool(risks):
    for source,arm,kind in product(SOURCES,ARMS,KINDS):
        rows = [r for r in risks if (r["source"],r["arm"],r["profile"],r["endpoint"])==
                (source,arm,"panel",kind)]
        require([r["project"] for r in rows]==list(FRAMES)[:3 if source=="withheld" else 2],"project support")
        val = mean(r["loss"] for r in rows)
        recovery = mean(r["input_failure"] for r in rows) if kind!="producer" else None
        yield dict(source=source,projects=len(rows),inputs=sum(r["inputs"] for r in rows),
                   arm=arm,endpoint=kind,loss=val,loss_pct=pct(val),input_failure=recovery,
                   input_failure_pct=pct(recovery) if recovery is not None else None)


def run(data,panel,bank,receipt):
    records,tested = validate(data,panel,receipt)
    def csv_by_pid(name):
        with (HERE/"results"/(name+".csv")).open(newline="",encoding="utf8") as f:
            return {r["project"]:r for r in csv.DictReader(f)}
    cases = csv_by_pid("cases")
    projects = csv_by_pid("projects")
    arguments,risks,changes,totals,examples = [],[],[],[],[]
    for pid,rows in tested.items():
        for source in SOURCES:
            items = [x for x in rows if x["source"]==source]
            if not items:
                require((source,pid)==("release","P21"),"unexpected missing frame")
                continue
            detail = list(describe(pid,source,items))
            arguments.extend(detail)
            cols = list(detail[0])[5:]
            counts = dict(project=pid,source=source,inputs=len(items),
                          **{k:sum(x[k] for x in detail) for k in cols})
            totals.append(counts)
            change = orders(pid,source,items,bank)
            require(change["switches"]==int(cases[pid]["switches"]) and
                    all(change[k]==counts[k]*change["switches"] for k in
                        ("producer","fixed0","fixed1","coordinated")),"posterior counts")
            changes.append(change)
            if source=="withheld":
                require([x["producer"] for x in detail]==list(panel[pid].mask),"execution mask")
                examples.append(witness(data,panel[pid],bank,cases[pid],detail))
            for arm,kind in product(ARMS,KINDS):
                group = [risk(pid,source,items,bank,arm,p,kind) for p in (*PROFILES,"panel")]
                require(mean(r["loss"] for r in group[:-1])==group[-1]["loss"],"profile averaging")
                if source=="withheld" and kind=="producer":
                    for r in group:
                        require(r["loss_pct"]==float(projects[pid][r["profile"]+"_"+arm+"_pct"]),
                                "risk does not match registered scoring")
                risks.extend(group)
    combined = []
    for source in SOURCES:
        use = [r for r in totals if r["source"]==source]
        delta = [r for r in changes if r["source"]==source]
        require([r["project"] for r in use]==[r["project"] for r in delta],"alignment")
        combined.append(dict(source=source,projects=len(use),
            **{k:sum(x[k] for x in use) for k in ("inputs","producer","fixed0","fixed1","coordinated","both_miss_same")},
            **{k:sum(x[k] for x in delta) for k in ("pairs","switches","applications")},
            **{"changes_"+k:sum(x[k] for x in delta) for k in ("producer","fixed0","fixed1","coordinated")}))
    metadata = dict(plan_sha256=file_hash(PLAN),receipts_sha256=file_hash(receipt),examples=examples,
                    started=records[0]["started"],ended=records[-1]["ended"],
                    processes=sum(len(r["runs"]) for r in records),
                    max_peak_kib=max(x["peak_kib"] for r in records for x in r["runs"]),
                    min_free_mib=records[-1]["minimum_free_mib_so_far"],waits=records[-1]["waits_so_far"],
                    static_scans=sum("rescan" in r for r in records),
                    producer_calls=8*len(arguments),reader_calls=16*len(arguments))
    return dict(consumer_inputs=arguments,consumer_totals=totals,consumer_profiles=risks,consumer_summary=combined,
                consumer_orders=changes,consumer_risks=list(pool(risks))),metadata


def compare_example_metadata(info,stored):
    # Illustrations are JSON displays. CPython represents pairs from the
    # decoder as tuples. JSON stores these as arrays. Actual readback type
    # tags are checked separately on each candidate and reference above.
    for k in ("examples","processes","static_scans","producer_calls","reader_calls","plan_sha256"):
        require(wire(info[k])==wire(stored[k]),"repeat display differs "+k)


def check_repeat(data,panel,alternative):
    base,original = validate(data,panel,EVIDENCE)
    repeat,items = validate(data,panel,alternative)
    require(instant(base[-1]["ended"])<=instant(repeat[0]["started"]),"overlapping repeat")
    require(wire(original)==wire(items),"changed output in verification repeat")
    return dict(receipt=file_hash(alternative),started=repeat[0]["started"],ended=repeat[-1]["ended"],
                min_free_mib=repeat[-1]["minimum_free_mib_so_far"],waits=repeat[-1]["waits_so_far"],
                max_peak_kib=max(x["peak_kib"] for r in repeat for x in r["runs"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    parser.add_argument("--receipt",type=Path,help="verify a fresh replay without updating released evidence")
    a = parser.parse_args()
    require(not (a.write and a.receipt),"fresh replay cannot replace results")
    with Source() as data:
        panel = clients(data)
        bank,_,_ = read_all(data,panel)
        out,info = run(data,panel,bank,a.receipt or EVIDENCE)
        info["repeat"] = check_repeat(data,panel,a.receipt or REPEAT)
    for name,rows in out.items():
        render(HERE/"results"/(name+".csv"),tabulate(rows),a.write)
    if a.receipt:
        stored = decode((HERE/"results/consumers.json").read_bytes())
        compare_example_metadata(info,stored)
    else:
        render(HERE/"results/consumers.json",pretty(info),a.write)
    print(info["producer_calls"],"producer calls,",info["reader_calls"],"readbacks. Verified both orders.")
    for r in out["consumer_orders"]:
        print(r)


if __name__=="__main__":
    main()
