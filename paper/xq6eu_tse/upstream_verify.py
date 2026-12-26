"""Offline checks for the post-window literal-input audit, with no new inference.

Observed application values and external test code are not redistributed. The
receipt contains hashes, class names, source locations and process metadata.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction as F
from pathlib import PurePosixPath
import re

from design import PROFILES, clients
from records import (DEADLINE, HERE, PANEL, PIDS, SRC, decode, file_hash, instant, pretty,
                     render, require, sha, tabulate)
from streams import VALID, read_all
from upstream_extract import CAP, TARGETS, encode, file_in_scope

HEX = re.compile("[0-9a-f]{64}")
SCOPE = ("measured", "supported", "imported", "supported_imported")
FAILED = ("download_failure","scan_failure","run_failure")


def fraction(top, bottom):
    return round(float(F(100*top,bottom)), 10) if bottom else None


def metadata(data):
    return dict(driver=data.digests[SRC+"isolated.py"], panel=data.digests[PANEL],
                plan=file_hash(HERE/"UPSTREAM_PLAN.md"), extractor=file_hash(HERE/"upstream_extract.py"),
                collector=file_hash(HERE/"upstream.py"))


def switching(bank, pid, profile):
    decisions = bank["main",profile]
    count = changes = 0
    for t,d in decisions.items():
        if t.pid==pid and t.arm=="posterior" and t.first==0:
            other = decisions[t._replace(first=1)]
            require(other.state==d.state==VALID, "missing posterior choice")
            count += 1
            changes += d.choice != other.choice
    return count,changes


def checked_item(item):
    require(type(item) is list and len(item) in (2,3) and item[1].isidentifier(), "outcome")
    if item[0]=="raises":
        require(len(item)==2, "exception class")
    else:
        require(item[0]=="value" and len(item)==3 and HEX.fullmatch(item[2]), "result type or hash")
    return item


def classify(first, second, allowed):
    for pair in (first,second):
        require(len(pair)==2, "two files")
        for a,b in pair:
            checked_item(a)
            checked_item(b)
    if first!=second:
        return "repeat_failure",False,False
    if any(a!=b for a,b in first):
        return "reference_failure",False,False
    (a,_),(b,_) = first
    ok = all(x[0]!="raises" or x[1] in allowed for x in (a,b))
    if a[0]!=b[0]:
        label = "one_exception"
    elif a[0]=="raises":
        label = "same_exception" if a==b else "distinct_exceptions"
    else:
        label = "same_return" if a==b else "distinct_returns"
        require(a==b or a[2]!=b[2], "type digest")
    return label,ok,a!=b


def child_info(obj,pid):
    require(obj["isolation"]=="read-only-v1" and obj["pid"]==pid and
            obj["python"].startswith("3.11.") and 0 < obj["peak_kib"] < 120*1024, "child metadata")


def screen(raw, client):
    pid = client.pid
    doc = raw["screen"]
    child_info(doc,pid)
    files, sites, totals = doc["files"],doc["sites"],doc["counts"]
    require(totals["members"]<=10000 and totals["regular_bytes"]<=64*1024**2
            and len(files)==totals["tests"] and totals["test_bytes"]<=16*1024**2, "source limits")
    counts = Counter()
    for path,rec in files.items():
        rel = PurePosixPath(path)
        require(not rel.is_absolute() and ".." not in rel.parts and file_in_scope(path), "test scope")
        require(rec["status"] in ("parsed","size","parse_failure"), "scan status")
        counts[rec["status"]] += 1
        if rec["status"]=="size":
            require(rec["bytes"]>512*1024, "size exclusion")
        else:
            require(HEX.fullmatch(rec["sha256"]) and 0<=rec["bytes"]<=512*1024, "source hash")
            counts["bytes"] += rec["bytes"]
    require((totals["large"],totals["failed"],totals["test_bytes"])==
            (counts["size"],counts["parse_failure"],counts["bytes"]), "file totals")
    require(totals["arguments"]==totals["overlap"]+sum(map(len,sites.values())) and
            0<=totals["with_argument"]<=min(totals["arguments"],totals["lexical_calls"]), "argument accounting")
    require(not set(sites).intersection(raw["excluded"]) and raw["choices"]==sorted(sites)[:CAP],
            "not the pre-specified new inputs")
    locations = set()
    for digest, members in sites.items():
        require(HEX.fullmatch(digest) and members, "missing literal location")
        for path,line,col,symbol,bound,index in members:
            loc = (path,line,col,index)
            require(files[path]["status"]=="parsed" and line>0 and col>=0 and index>=0
                    and symbol in TARGETS[pid].split()[1:] and type(bound) is bool
                    and loc not in locations, "misidentified source")
            locations.add(loc)
    return totals


def check_runs(raw, client, packages, support):
    pid = client.pid
    if raw["status"]!="measured":
        return []
    chosen = raw["choices"]
    require(chosen and raw["clients"]=={f:h for f,h in client.source_hashes.items() if f.endswith(".py")},
            "unmatched generated client")
    require(raw["wheels"]=={k:packages[k] for k in support}, "unmatched dependencies " + pid)
    forward,reverse = raw["runs"]
    for i,run in enumerate((forward,reverse)):
        child_info(run,pid)
        require([row[0] for row in run["rows"]]==chosen[::1-2*i] and run["order"]==[i,1-i],
                "order of inputs or settings")
    observations = []
    for x,y in zip(forward["rows"],reversed(reverse["rows"]),strict=True):
        h = x[0]
        require(h==y[0], "input correspondence")
        label,legal,diff = classify(x[1:],y[1:],client.spec["exceptions"])
        locations = raw["screen"]["sites"][h]
        a,b = x[1][0],x[2][0]
        observations.append(dict(project=pid,input_sha256=h,occurrences=len(locations),
            imported=int(any(item[4] for item in locations)), result=label,
            measured=int(not label.endswith("failure")),supported=int(legal),different=int(diff),
            file0=a[0]+" "+a[1],file1=b[0]+" "+b[1]))
    return observations


def measurements(data, roster, panel, raw):
    from estimands import partition
    packages = {r["package"]:r["sha256"] for r in data.obj(SRC+"packages.json")}
    _,support = partition(data,panel)
    previous = instant(DEADLINE)
    seals = metadata(data)
    all_items = []
    inventory = []
    require(len(raw)==len(PIDS), "all release rows required")
    for pid,report in zip(PIDS,raw,strict=True):
        c = panel[pid]
        require(pid==report["pid"] and report["sdist"]==roster[pid]["sha256"]
                and all(report[k]==v for k,v in seals.items()), "audit input " + pid)
        require(previous<=instant(report["started"])<=instant(report["finished"]) and
                report["min_mib"]>=6144 and report["holds"]>=0, "execution timeline")
        previous = instant(report["finished"])
        require(report["excluded"]==sorted(sha(encode(x)) for x in c.spec["inputs"]),
                "original exclusion list")
        status = report["status"]
        require(status in ("no_inputs","measured",*FAILED), "audit status")
        totals = screen(report,c) if status not in ("download_failure","scan_failure") else {}
        if totals:
            require((status=="no_inputs")== (not report["choices"]), "selected cases")
        rows = check_runs(report,c,packages,support[pid])
        all_items.extend(rows)
        available = [x for x in rows if x["measured"]]
        valid = [x for x in available if x["supported"]]
        matched = [x for x in valid if x["imported"]]
        selected = len(report.get("choices",[]))
        site_count = len(report.get("screen",{}).get("sites",{}))
        inventory.append(dict(project=pid,package=c.name,version=c.version,status=status,
            **{k:totals.get(k) for k in ("tests","failed","large","lexical_calls","with_argument",
                                        "arguments","overlap")},
            unique=site_count if totals else None, selected=selected if totals else None,
            unknown=selected-len(available) if totals else None, measured=len(available),
            different=sum(x["different"] for x in available), supported=len(valid),
            supported_different=sum(x["different"] for x in valid), supported_imported=len(matched),
            supported_imported_different=sum(x["different"] for x in matched),
            original_different=sum(c.mask)))
    return inventory, all_items


def selected(item, scope):
    return item["measured"] and all(item[name] for name in scope.split("_"))


def applied_choices(records, observations, bank, details):
    """Cross-check the product formula by looking up the observed outputs directly."""
    pairs = {}
    for profile in PROFILES:
        ledger = bank["main",profile]
        for t, d in ledger.items():
            if t.arm == "posterior" and t.first == 1:
                x = ledger[t._replace(first=0)]
                pairs.setdefault((t.pid,profile),[]).append((x.choice, d.choice))
    outcomes = {}
    for r in records:
        if r["status"] == "measured":
            for key, a, b in r["runs"][1]["rows"]:
                outcomes[r["pid"], key] = (a[0],b[0])
    for r in details:
        pid = r["project"]
        items = [outcomes[pid, item["input_sha256"]] for item in observations
                 if item["project"] == pid and selected(item, r["group"])]
        count = differences = 0
        for a,b in pairs[pid,r["profile"]]:
            for v in items:
                count += 1
                differences += v[a] != v[b]
        require(count == r["attempts"] and differences == r["changed_outputs"],
                "counterfactual output lookup " + pid)


def analysis(observations, panel, bank):
    """Join archived row-order pairs to the same inputs and equal project weights."""
    curves = []
    by_project = []
    pairs = {(pid,profile):switching(bank,pid,profile) for pid in PIDS for profile in PROFILES}
    for scope in SCOPE:
        for pid in PIDS:
            keep = [r for r in observations if selected(r,scope) and r["project"]==pid]
            n = len(keep)
            changed = sum(r["different"] for r in keep)
            for profile in PROFILES:
                length,switched = pairs[pid,profile]
                require(length==(8 if panel[pid].ambiguous else 16), "posterior coverage")
                by_project.append(dict(group=scope,project=pid,profile=profile,inputs=n,different=changed,
                    original_different=sum(panel[pid].mask),pairs=length,switches=switched,
                    attempts=length*n,changed_outputs=switched*changed))
        for name in ("panel",*PROFILES):
            rows = [r for r in by_project if r["group"]==scope and r["inputs"] and
                    (name=="panel" or r["profile"]==name)]
            nprofile = len(PROFILES) if name=="panel" else 1
            count = len(rows)//nprofile
            require(len(rows)==count*nprofile, "profile coverage")
            def total(k):
                return sum(r[k] for r in rows)
            def balanced(k,original=False):
                s = F(0)
                for r in rows:
                    rate = F(r["original_different"],8) if original else F(r["different"],r["inputs"])
                    s += rate * (F(r["switches"],r["pairs"]) if k=="output" else 1)
                return fraction(s,len(rows))
            curves.append(dict(group=scope,profile=name,projects=count,inputs=total("inputs")//nprofile,
                 different=total("different")//nprofile,pooled_pct=fraction(total("different"),total("inputs")),
                 equal_project_pct=balanced("input"),original_pct=balanced("input",True),
                 pairs=total("pairs"),switches=total("switches"),calls=total("attempts"),
                 different_calls=total("changed_outputs"),
                 pooled_call_pct=fraction(total("changed_outputs"),total("attempts")),
                 equal_project_call_pct=balanced("output"),original_call_pct=balanced("output",True)))
    return curves,by_project


def run(data,roster,path,write):
    require(not write or path.resolve()==(HERE/"evidence/upstream.jsonl").resolve(),
            "refresh tables only from the retained artifact")
    records = list(map(decode,path.read_bytes().splitlines()))
    panel = clients(data)
    inventory,items = measurements(data,roster,panel,records)
    bank,_,_ = read_all(data,panel)
    effects,details = analysis(items,panel,bank)
    applied_choices(records,items,bank,details)
    summary = dict(states=dict(Counter(x["status"] for x in inventory)),
                   results=dict(Counter(x["result"] for x in items)),
                   projects=len(records), missing_tests=sum(x["tests"]==0 for x in inventory),
                   projected_calls=4*sum(len(u["rows"]) for r in records for u in r.get("runs",[])),
                   outside_allowlist=sum(x["measured"] and not x["supported"] for x in items),
                   capped=sum((x["unique"] or 0)>CAP for x in inventory),
                   singleton=sum(x["measured"]==1 for x in inventory),
                   projects_different=sum(x["different"]>0 for x in inventory),
                   reported_holds=sum(r["holds"] for r in records),
                   peak_kib=max([u["peak_kib"] for r in records for u in r.get("runs",[])] or [0]),
                   processes=sum(len(r.get("runs",[])) for r in records),
                   start=records[0]["started"],end=records[-1]["finished"],
                   untreated=sum(r["unknown"] or 0 for r in inventory),
                   **{k:sum(x[k] or 0 for x in inventory) for k in
                      ("tests","failed","large","lexical_calls","arguments","overlap","unique","selected")},
                   covered_projects=sum(bool(r["selected"]) for r in inventory))
    if path.resolve()==(HERE/"evidence/upstream.jsonl").resolve():
        for name,rows in (("upstream_projects",inventory),("upstream_items",items),
                          ("upstream_profiles",effects),("upstream_pairs",details)):
            render(HERE/"results"/(name+".csv"),tabulate(rows),write)
        render(HERE/"results/upstream.json",pretty(summary),write)
    print(summary)
    for x in effects:
        if x["profile"]=="panel":
            print(x["group"],x["projects"],x["different"],"/",x["inputs"],x["equal_project_pct"],
                  "row-order outcomes",x["different_calls"],"/",x["calls"])
