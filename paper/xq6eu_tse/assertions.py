"""Offline comparison with literal expectations in pinned release test sources.

The optional local --scan mode only reads ASTs in bounded CPython children.
It never runs external code or makes a model request. See ASSERTION_PLAN.md.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import io
from pathlib import Path
import resource
import runpy
import subprocess
import sys
import tempfile

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from assertion_extract import FUNCTIONS, STEPS, read_tests
from design import clients, outcome
from records import (HERE, ROOT, SRC, PIDS, Source, decode, file_hash, instant, pretty, render,
                     require, sha, tabulate, wire)
from reexecute import utc
from upstream import pins, PACKETS
from upstream_extract import encode
from upstream_verify import HEX, measurements, child_info


FILE = HERE/"evidence/assertions.jsonl"
MODES = ("omitted","explicit0","explicit1")
LABELS = ("only0","only1","both","neither","unknown")
COLS = ("project","source","line","column","kind","mode","input_sha256","expected_type",
        "expected_sha256","origin","file0","file1","match")


def eligible(pid,files):
    if pid not in FUNCTIONS:
        return "unsupported_wrapper"
    if not any(x["status"]=="parsed" for x in files.values()):
        return "no_parsed_test"
    return "eligible"


def seals(data):
    return dict(driver=data.digests[SRC+"isolated.py"], plan=file_hash(HERE/"ASSERTION_PLAN.md"),
                reader=file_hash(HERE/"assertion_extract.py"), arguments=file_hash(PACKETS),
                literal_reader=file_hash(HERE/"upstream_extract.py"))


def child(job):
    require(sys.platform=="darwin" and sys.flags.no_site and sys.flags.isolated,"isolated Mac child")
    driver = ROOT/SRC/"isolated.py"
    require(job["pid"] in FUNCTIONS and file_hash(driver)==job["driver"],"expected driver")
    core = runpy.run_path(str(driver))
    tag = core["isolate"]([])
    path = Path("source.tar.gz")
    require(file_hash(path)==job["sdist"],"release hash")
    audit = read_tests(path,job["pid"],job["spec"],job["files"])
    sys.stdout.buffer.write(encode(dict(pid=job["pid"],isolation=tag,python=sys.version.split()[0],
                      peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024,files=audit)))


def scan(data,roster,panel,raw,path,prior=None):
    from application_replay import get, include
    require(sys.platform=="darwin" and sys.flags.no_site and sys.flags.isolated
            and sys.version_info[:2]==(3,11),"macOS CPython 3.11 -ISB")
    include(data,["isolated.py","resources.py","../github_sample/maccontrol.py"])
    sys.path.insert(0,str(ROOT))
    from paper.caller_study.revision.intent import resources
    base = seals(data)
    old = list(map(decode,prior.read_bytes().splitlines())) if prior else []
    with path.open("xb") as stream:
        for i,(pid,prev) in enumerate(zip(PIDS,raw,strict=True)):
            pin = roster[pid]
            files = prev["screen"]["files"]
            record = dict(base,started=utc(),pid=pid,sdist=pin["sha256"],status=eligible(pid,files))
            if record["status"]=="eligible":
                with tempfile.TemporaryDirectory(prefix="assertion-tse-") as root:
                    tmp = Path(root)
                    case = dict(pid=pid,files=files,spec=panel[pid].spec,sdist=pin["sha256"],driver=base["driver"])
                    resources.ready(tmp,"preflight-"+pid)
                    status = "download_failure"
                    try:
                        target = tmp/"source.tar.gz"
                        get(pin["source"],target,pin["size"],pin["sha256"])
                        require(target.stat().st_size==pin["size"],"release length")
                        status = "scan_failure"
                        with resources.slot(tmp):
                            resources.ready(tmp,"assertions-"+pid,heavy=True)
                            run = subprocess.run([sys.executable,"-ISB",str(HERE/"assertions.py"),"--child"],
                                input=encode(case),capture_output=True,cwd=tmp,check=True,timeout=20,
                                env={"PATH":"/usr/bin:/bin","LC_ALL":"C","LANG":"C","TZ":"UTC"})
                        require(len(run.stdout)<8*1024**2,"output bound")
                        result = decode(run.stdout)
                        child_info(result,pid)
                        record.update(report=result,status="read")
                    except (ValueError,subprocess.SubprocessError) as exc:
                        record.update(status=status,error=type(exc).__name__)
                    probes = list(map(decode,(tmp/"health.jsonl").read_bytes().splitlines()))
                    record.update(holds=sum(not q["ok"] for q in probes),min_mib=min(q["free_mib"] for q in probes))
            record.update(finished=utc())
            stream.write(wire(record)+b"\n")
            stream.flush()
            print(pid,record["status"],flush=True)
            if prior:
                require(record["status"]==old[i]["status"] and
                        record.get("report",{}).get("files")==old[i].get("report",{}).get("files"),
                        "disagrees with retained evidence "+pid)


def fingerprint(pid,client,prev):
    """Index previously verified program runs. No fresh executions or assertions."""
    by_hash = {}
    def insert(h,phase,results):
        require(h not in by_hash and len(results)==2,"non-unique execution")
        by_hash[h] = (phase,*results)
    cal = [outcome(pid,client.spec["exceptions"],r) for r in client.calibration]
    results = [cal,client.checks,*client.tests]
    for i,(value,pair) in enumerate(zip(client.spec["inputs"],results,strict=True)):
        origin = ("calibration","check")[i] if i<2 else "hidden"+str(i-1)
        insert(sha(encode(value)),origin,pair)
    if prev["status"]=="measured":
        first,second = prev["runs"]
        for a,b in zip(first["rows"],reversed(second["rows"]),strict=True):
            if a!=b or any(x!=y for x,y in a[1:]):
                continue
            insert(a[0],"release",[x[0]+":"+x[-1] for x,y in a[1:]])
    return by_hash


def match(pair,digest):
    if pair is None:
        return ("unmatched","","","unknown")
    origin,first,second = pair
    key = "value:"+digest
    status = ("neither","only0","only1","both")[int(first==key)+2*int(second==key)]
    return origin,first,second,status


def validate(pid,record,previous,measured):
    old = previous["screen"]["files"]
    group = eligible(pid,old)
    if group!="eligible":
        require(record["status"]==group and "report" not in record,"incorrect eligibility")
        return {},[]
    require(record["min_mib"]>=6144 and record["holds"]>=0,"resource guard")
    if record["status"]!="read":
        require(record["status"] in ("download_failure","scan_failure")
                and record["error"] and "report" not in record,"missing release")
        return {},[]
    report = record["report"]
    child_info(report,pid)
    require(set(report["files"])=={k for k,f in old.items() if f["status"]=="parsed"},"source coverage")
    tally = Counter(dict.fromkeys(STEPS,0))
    sites = []
    seen = set()
    for path,f in sorted(report["files"].items()):
        require(f["sha256"]==old[path]["sha256"],"wrong source")
        nums = [f["counts"][k] for k in STEPS]
        require(nums==sorted(nums,reverse=True) and nums[-1]==len(f["sites"]),"screen counts")
        tally.update(f["counts"])
        for item in f["sites"]:
            loc = (path,item["line"],item["column"])
            h = item["input_sha256"]
            require(loc not in seen and loc[1]>0 and loc[2]>=0 and item["kind"] in ("assert","assertEqual")
                    and item["mode"] in MODES and HEX.fullmatch(h) and HEX.fullmatch(item["expected_sha256"])
                    and item["expected_type"] in ("int","float","bool","str","NoneType","list"),
                    "invalid assertion location")
            seen.add(loc)
            if h not in previous["excluded"]:
                require(any(x[:3]==list(loc) and x[4] for x in previous["screen"]["sites"].get(h,[])),
                        "no matching input at site")
            orig,a,b,status = match(measured.get(h),item["expected_sha256"])
            row = dict(project=pid,source=path,**item,origin=orig,file0=a,file1=b,match=status)
            sites.append({k:row[k] for k in COLS})
    return dict(tally),sites


def totals(rows):
    unique = {}
    conflicts = defaultdict(set)
    for row in rows:
        k = (row["project"],row["input_sha256"],row["mode"])
        e = row["expected_sha256"]
        conflicts[k].add(e)
        unique[k+(e,)] = row
    return dict(sites=len(rows),distinct=len(unique),conflicts=sum(len(v)>1 for v in conflicts.values()),
                matched_projects=len({r["project"] for r in rows if r["match"]!="unknown"}))


def groups(rows):
    for mode in MODES:
        subset = [r for r in rows if r["mode"]==mode]
        distinct = {(r["project"],r["input_sha256"],r["expected_sha256"]):r for r in subset}
        counts = Counter(x["match"] for x in distinct.values())
        yield dict(mode=mode,**totals(subset),**{k:counts[k] for k in LABELS},
                   specified=None if mode=="omitted" else counts["only"+mode[-1]]+counts["both"])


def paired_expectations(rows):
    """Post-screen illustration. Include unmatched inputs and every location."""
    seen = defaultdict(list)
    for row in rows:
        seen[row["project"],row["input_sha256"]].append(row)
    for (pid,h),examples in sorted(seen.items()):
        for a in (x for x in examples if x["mode"]=="omitted"):
            for b in (x for x in examples if x["mode"]!="omitted"):
                require(all(a[k]==b[k] for k in ("origin","file0","file1")),"input reuse")
                measured = a["origin"]!="unmatched"
                opposing = {a["match"],b["match"]}=={"only0","only1"}
                yield dict(project=pid,input_sha256=h,origin=a["origin"],measured=int(measured),
                    baseline_source=a["source"],baseline_line=a["line"],baseline_match=a["match"],
                    specified_source=b["source"],specified_line=b["line"],specified_mode=b["mode"],
                    specified_match=b["match"],different=int(a["expected_sha256"]!=b["expected_sha256"]),
                    exclusive_opposites=int(opposing) if measured else None)


def links(data,panel,examples):
    """Replay decisions for input pairs that have both kinds of expectations."""
    from design import PROFILES, schedule
    from streams import read_all
    from casebook import check_rows
    from estimands import evaluate
    bank,_,_ = read_all(data,panel)
    prompts = dict(schedule(panel,"main"))
    for pid in sorted({x["project"] for x in examples}):
        cases = [x for x in examples if x["project"]==pid and x["measured"]]
        for prof in PROFILES:
            trials = bank["main",prof]
            for t,x in sorted(trials.items(),key=lambda item:item[1].index):
                if t.pid!=pid or t.arm!="posterior" or t.first!=0:
                    continue
                y = trials[t._replace(first=1)]
                check_rows(x,y,prompts)
                a,b = (evaluate(panel[pid],v.task,v).loss for v in (x,y))
                changed = sum(e["exclusive_opposites"] and x.choice!=y.choice for e in cases)
                yield dict(project=pid,profile=prof,first_seq=x.index,second_seq=y.index,
                    first_file=x.choice,second_file=y.choice,first_loss=str(a),second_loss=str(b),
                    switch=int(x.choice!=y.choice),changed_loss=int(a!=b),measured_pairs=len(cases),
                    exclusive_flips=changed)


def evaluate(data,roster,panel,raw,path,write,scanning=False):
    require(not write or path.resolve()==FILE.resolve(),"derived results require retained evidence")
    summaries = []
    sites = []
    keys = seals(data)
    end = instant(raw[-1]["finished"])
    logs = list(map(decode,path.read_bytes().splitlines()))
    for pid,previous,record in zip(PIDS,raw,logs,strict=True):
        require(record["pid"]==pid and record["sdist"]==roster[pid]["sha256"]
                and all(record[k]==v for k,v in keys.items()),"provenance "+pid)
        require(end<=instant(record["started"])<=instant(record["finished"]),"timeline")
        end = instant(record["finished"])
        x,found = validate(pid,record,previous,fingerprint(pid,panel[pid],previous))
        sites.extend(found)
        summaries.append(dict(project=pid,package=panel[pid].name,status=record["status"],
            tests=previous["screen"]["counts"]["tests"],**{k:x.get(k) for k in STEPS},**totals(found)))
    state = dict(Counter(s["status"] for s in summaries))
    rows = list(groups(sites))
    paired = list(paired_expectations(sites))
    traces = list(links(data,panel,paired)) if paired else []
    inspected = [x for x in sites if x["match"]!="unknown"]
    skipped = {(x["project"],x["input_sha256"]) for x in sites if x["match"]=="unknown"}
    queues = {x["pid"]:sorted(x["screen"]["sites"]) for x in raw}
    ranks = [queues[p].index(h)+1 for p,h in skipped if h in queues[p]]
    from upstream_extract import CAP
    extra = dict(projects=len({x["project"] for x in paired}),pairs=len(paired),
                 measured=sum(x["measured"] for x in paired),opposite=sum(x["exclusive_opposites"] or 0 for x in paired),
                 orders=len(traces),switched=sum(x["switch"] for x in traces),
                 different_risk=sum(x["changed_loss"] for x in traces),
                 applications=sum(x["measured_pairs"] for x in traces),
                 flipped=sum(x["exclusive_flips"] for x in traces))
    report = dict(**totals(sites),status=state,by_mode=rows,
                  matched=len(inspected),unknown=len(sites)-len(inspected),
                  missing_inputs=len(skipped),outside_cap=sum(i>CAP for i in ranks),
                  missing_projects=sorted({k for k,_ in skipped}),
                  unique_inputs=len({(x["project"],x["input_sha256"]) for x in sites}),
                  matched_inputs=len({(x["project"],x["input_sha256"]) for x in inspected}),
                  explicit_matched=sum(x["mode"]!="omitted" for x in inspected),
                  explicit_agree=sum(x["specified"] or 0 for x in rows),paired=extra,
                  origin=dict(Counter(x["origin"] for x in sites)),
                  **{k:sum(x[k] or 0 for x in summaries) for k in STEPS},
                  read_files=sum(len(x.get("report",{}).get("files",{})) for x in logs))
    if path.resolve()==FILE.resolve() and not scanning:
        public = io.StringIO(newline="")
        out = csv.DictWriter(public,fieldnames=COLS,lineterminator="\n")
        out.writeheader()
        out.writerows(sites)
        for name,content in (("assertion_sites.csv",public.getvalue().encode()),
                             ("assertion_projects.csv",tabulate(summaries)),("assertion_modes.csv",tabulate(rows)),
                             ("assertions.json",pretty(report))):
            render(HERE/"results"/name,content,write)
        for name,items in (("pairs",paired),("links",traces)):
            if items:
                render(HERE/"results"/("assertion_"+name+".csv"),tabulate(items),write)
    print(report)
    require(not set(state).intersection(("scan_failure","download_failure")),"incomplete source evidence")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--child",action="store_true",help=argparse.SUPPRESS)
    p.add_argument("--scan",action="store_true",help="macOS only, fetch pinned releases to read test sources")
    p.add_argument("--compare",action="store_true",help="compare scan with the saved file-level records")
    p.add_argument("--evidence",type=Path)
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    if args.child:
        child(decode(sys.stdin.buffer.read()))
        return
    with Source() as data:
        raw = list(map(decode,PACKETS.read_bytes().splitlines()))
        panel = clients(data)
        roster = pins(data)
        measurements(data,roster,panel,raw)
        if args.scan:
            require(args.evidence and not args.evidence.exists() and not args.write,"fresh evidence path required")
            scan(data,roster,panel,raw,args.evidence,FILE if args.compare else None)
        require(args.scan or not args.compare,"--compare requires --scan")
        evaluate(data,roster,panel,raw,args.evidence or FILE,args.write,args.scan)


if __name__=="__main__":
    main()
