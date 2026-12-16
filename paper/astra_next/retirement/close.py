"""Verify a single externally requested early close without changing the frozen plans."""
import argparse
from datetime import datetime
import json
from pathlib import Path

from .. import record
from ..identity import usage as previous
from ..wording import usage as wording
from ..wording import design as plan
from ..full_rows import usage as histories
from ..compact import usage as patches
from ..menu_order import usage as menu
from ..dual_tally import usage as counts
from ..three_cards import usage as cards
from ..disposition.audit import journal
from ..disposition.final import recover
from ..disposition.schedule import disposition, totals, Journal
from ..migration_usage.audit import _sum
from ..usage.reader import digest, parse, regular, require, utc

HERE = Path(__file__).resolve().parent
DECISION = HERE/"decision.json"
PIN = "775740688ece90a72fcd6487360085eecbe83454351e8bc3b99fbc5e8e815a9b"
FINAL = HERE/"final.json"
RETIRED = dict(full_rows=histories, compact=patches, menu_order=menu,
               dual_tally=counts, three_cards=cards)


def order():
    raw = regular(DECISION).read_bytes()
    require(digest(raw)==PIN, "external decision differs")
    data = parse(raw)
    require(data["retired_without_launch"]==list(RETIRED) and
            data["maximum_replies_per_profile"]==5*plan.N==160 and
            data["block"]==4 and data["stop_after_paired_block"] is True, "incorrect scope")
    return datetime.fromisoformat(data["decision_utc"])


def exact_prefix(journals, decision, ready, stamp):
    when = utc(stamp)
    require(ready<decision<when<=datetime.fromisoformat(plan.STOP),"close outside window")
    for name,j in journals.items():
        require(not j.sealed and not j.unresolved and len(j.received)==160,"wrong prefix "+name)
        require(utc(j.wave.header["frozen_utc"])<=ready,"late freeze")
    require(journals["wording_t"].received[128].start<decision<
            journals["wording_g"].received[128].start,"order outside fifth project")
    blocks = [(name,i*plan.N,(i+1)*plan.N) for i,name in plan.schedule()]
    out = disposition("wording",blocks,journals,plan.START_BEFORE,stamp,ready,when)
    require(out["status"]=="partial" and out["totals"]["received"]==320,"wrong stop")
    out.update(reason="external close after the fifth paired project", original_stop_utc=plan.STOP)
    return out


def joined(prev,journals,n):
    profiles = prev["combined_by_profile"].copy()
    for j in journals.values():
        k = j.wave.profile
        profiles[k] = _sum(profiles[k],j.counts())
    total = _sum(prev["combined"],totals(journals.values()))
    require(all(total[k]==sum(row[k] for row in profiles.values()) for k in total)
            and total["assigned"]==total["received"]+total["missing"]
            and total["missing"]==total["no_record"] and not total["unresolved"],"totals")
    return dict(as_of_utc=prev["as_of_utc"], assigned_rosters=n,
                sealed_rosters=prev["sealed_rosters"],combined=total,
                combined_by_profile=profiles,decision_sha256=PIN)


def unchanged(path,raw,write):
    if write and not path.exists():
        record.create(path,raw)
    require(regular(path).read_bytes()==raw,"changed "+path.name)


def encode(data):
    return (json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()


def verify_wording(write=False):
    decision = order()
    old = regular(previous.FINAL).read_bytes()
    states,paths = previous.gate()
    require(regular(previous.FINAL).read_bytes()==old,"changed predecessor")
    prior = parse(old)
    require(prior["combined"]["assigned"]==39038 and prior["sealed_rosters"]==29 and prior["combined"]["unresolved"]==0,"predecessor")
    if write:
        require(not wording.FINAL.exists() and not FINAL.exists(),"already closed")
    stamp = record.utc() if write else parse(regular(wording.FINAL).read_bytes())["as_of_utc"]
    snapshots,journals,rows = {},{},{}
    paths = paths|wording.PATHS|{"wording/final.json","wording/anchor.py","retirement/decision.json"}
    for name,wave in wording.roster().items():
        p = plan.ROSTERS/name
        permitted = {"freeze.json","plan.jsonl.gz","events.jsonl"}
        require(all(t.name in permitted and not t.is_symlink() for t in p.iterdir()),"mixed journals")
        snap = plan.HERE/(name+".jsonl")
        j = journals[name] = journal(p,wave,snap,write)
        require(j.prefix,"missing prefix")
        snapshots[snap] = j.prefix
        paths.add("wording/"+snap.name)
        rows[name[-1]] = recover(p,j)
    require(set(plan.HERE.glob("*.jsonl*"))<=set(snapshots),"unexpected snapshot")
    status = exact_prefix(journals,decision,utc(prior["as_of_utc"]),stamp)
    out = joined(prior,journals,39)
    out.update(as_of_utc=stamp,wording=status,prior_sha256=digest(old),
               pins_sha256=digest(regular(wording.PINS).read_bytes()))
    require((out["combined"]["assigned"],out["combined"]["max_output_tokens"])==(39678,4523392),
            "wording budget")
    for snap,raw in snapshots.items():
        unchanged(snap,raw,write)
    unchanged(wording.FINAL,encode(out),write)
    return out,rows,dict(states,wording="partial"),paths


def unused(module,decision):
    base = module.PINS.parent
    require(not list(base.glob("*.jsonl*")),"unexpected delivery copy")
    for filename in ("final.json","results.json.gz","executions.json.gz","shape.json.gz","shape.json"):
        p = base/filename
        require(not p.exists() and not p.is_symlink(),"study product after withdrawal")
    group = {}
    for name,wave in module.roster().items():
        folder = base/"rosters"/name
        require(utc(wave.header["frozen_utc"])<decision and
                {x.name for x in folder.iterdir()}=={"freeze.json","plan.jsonl.gz"},"unexpected dispatch")
        group[name] = Journal(wave)
    return group


def gate(write=False):
    out,_,states,paths = verify_wording()
    for name in ("executions.json.gz","results.json.gz"):
        regular(plan.HERE/name)
        paths.add("wording/"+name)
    decision = order()
    journals,details = {},{}
    for key,module in RETIRED.items():
        group = unused(module,decision)
        require(not (journals.keys() & group.keys()),"duplicate roster")
        journals.update(group)
        details[key] = dict(status="absent", reason="withdrawn before launch",
                            rosters=sorted(group), totals=totals(group.values()),
                            pins_sha256=digest(regular(module.PINS).read_bytes()))
        states[key] = "absent"
        paths.update(module.PATHS|{key+"/anchor.py"})
    final = joined(out,journals,39+len(journals))
    final.update(wording_sha256=digest(regular(wording.FINAL).read_bytes()),retired=details)
    c = final["combined"]
    require((final["assigned_rosters"],final["sealed_rosters"],c["assigned"],c["max_output_tokens"],
             c["received"],c["no_record"])==(51,29,50060,5086528,31398,18662),"fixed completion")
    require({p:v["assigned"] for p,v in final["combined_by_profile"].items()}
            ==dict(q=4576,g=22777,t=22707),"profiles")
    if write:
        require(not FINAL.exists(),"final report exists")
    unchanged(FINAL,encode(final),write)
    return states,paths|{"retirement/final.json"}


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--close-prefix",action="store_true")
    action.add_argument("--write",action="store_true")
    args = parser.parse_args()
    if args.close_prefix:
        print(verify_wording(True)[0]["wording"]["totals"])
    else:
        print(gate(args.write)[0])
        print(parse(FINAL.read_bytes())["combined"])
