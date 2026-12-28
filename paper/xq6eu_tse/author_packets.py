"""Optional checkout-only preflight. No packet release, human answers or recruitment.

Inputs are the original local templates and study captures. Never reads returned
forms, prints the profile correspondence or emits an answer key. Run separately
from the review ZIP. The only output is an aggregate diagnostic on stdout.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from io import StringIO
from itertools import product
import json
from math import lcm
from pathlib import Path
from random import Random
import re
import shutil
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from design import ARMS, PROFILES, clients, literal
from records import (INTENT, OUT, PIDS, ROOT, SRC, Source, decode, file_hash,
                     require, sha, wire)
from streams import read_all

CHECKSUMS = "8cb1af15e2641db7fdf15fc83a38c750cdd1018dcf6d468ffebfe76752ce788b"
PARTS = {f"PLOS_ONE/Supporting/S{i}_File.zip" for i in (2,3,10,11,12)}
MARGINS = [("copy","letter","AB"),("named","letter","AB"),("named","setting","01")]
FORM = {
    "blocks":"project profile arm scheduled missing invalid loss pass false_pass exposed",
    "controls":"profile arm margin target scheduled correct invalid missing",
    "summary":"set delta lower upper positive tied negative omit_min omit_max",
    "requests":"item plausible_U plausible_V can_tell_which_was_used can_tell_which_was_wanted wording_supported",
    "tests":"item check_distinguishes other_input_distinguishes consequence sufficient_contract",
}
ROWS = "project profile arm file_A menu_first posterior_first observation tenths target answer".split()


def check_edition():
    path = OUT/"Checksums.sha256"
    require(file_hash(path)==CHECKSUMS, "historical author manifest")
    inventory = {line[66:]:line[:64] for line in path.read_text().splitlines()}
    require(len(inventory)==47 and PARTS<=inventory.keys(), "edition inventory")
    for name,h in inventory.items():
        if name in PARTS and not (OUT/name).exists():
            continue
        f = OUT/name
        require(f.resolve().is_relative_to(INTENT) and f.is_file() and not f.is_symlink()
                and file_hash(f)==h, "historical digest mismatch "+name)
    print("42 retained edition files match. Existing optional parts also checked.")
    return inventory


def verify_parts(inventory):
    # Resolve the macOS /var alias before calling the original containment check.
    sys.path.insert(0, str(ROOT))
    from paper.caller_study.revision.intent import submission_files as parts

    with TemporaryDirectory(prefix="xq6eu-supplement-") as tmp:
        base = Path(tmp).resolve()
        require(shutil.disk_usage(base).free > 2**30, "low temporary disk space")
        target = base/"PLOS_ONE/Supporting"
        parts.materialize(target)
        require({x.relative_to(base).as_posix() for x in target.iterdir()}==PARTS, "split roster")
        for name in PARTS:
            require(file_hash(base/name)==inventory[name], "split digest "+name)
        print("All five original split hashes match,",sum((base/k).stat().st_size for k in PARTS),"bytes.")
        old = parts.TARGET,parts.WORK
        try:
            parts.TARGET,parts.WORK = target,base
            parts.verify()
        finally:
            parts.TARGET,parts.WORK = old
    print("Scratch files removed. Full historical manifest verified.")


def packet(name, members, inventory):
    rel = "Independent/"+name+".zip"
    file = OUT/rel
    require(file_hash(file)==inventory[rel], "packet pin "+name)
    with ZipFile(file) as z:
        names = {*members,"SHA256SUMS.txt"}
        require(len(z.infolist())==len(names) and set(z.namelist())==names, "packet members")
        require(not z.comment and all(not x.comment and not x.extra and x.file_size<2**21
                                      for x in z.infolist()), "unexpected packet metadata")
        data = {k:z.read(k) for k in members}
        expected = "".join(sha(data[k])+"  "+k+"\n" for k in sorted(data))
        require(z.read("SHA256SUMS.txt")==expected.encode(), "inner manifest "+name)
    return data


def rows(data, fields):
    csv_data = csv.reader(StringIO(data.decode("utf-8"), newline=""), strict=True)
    require(next(csv_data)==fields.split(), "worksheet heading")
    out = list(csv_data)
    require(all(len(r)==len(fields.split()) for r in out), "worksheet width")
    return out


def blank(source, tag, keys):
    data = rows(source,FORM[tag])
    require(len(keys)==len(data) and all(a[:len(k)]==list(k) and not any(a[len(k):])
            for a,k in zip(data,keys,strict=True)), "worksheet not blank or incorrect roster "+tag)


def output_pairs(source, data):
    raw = rows(data,"project input role file_0 file_1 reference_0 reference_1")
    require(len(raw)==300,"output coverage")
    values = {}
    for n,pid in enumerate(PIDS):
        calls = source.obj("Inputs/Executions/"+pid+"-0.json")["calls"]
        for index,call in enumerate(calls):
            r = raw[10*n+index]
            role = ("calibration","check")[index] if index<2 else "withheld"
            require(r[:3]==[pid,str(index),role], "input positions")
            require(r[3:]==[sha(literal(x).encode()) for key in ("selected","explicit")
                             for x in call[key]], "output projection")
            require(r[3:5]==r[5:], "own explicit result")
            values[pid,index] = tuple(r[3:])
    return values


def groups(rows):
    """Compare whole alias vectors up to permutation, without identifying aliases."""
    lanes = defaultdict(list)
    for name,record in rows:
        lanes[name].append(wire(record))
    return Counter(sha(b"\n".join(sorted(v))) for v in lanes.values())


def raw_vectors(bank,values):
    for p in PROFILES:
        for t,d in bank["main",p].items():
            e = values[t.pid,0]
            observation = None if t.obs<0 else e[t.obs%2]
            target = "AB"[t.target] if t.arm=="copy" else (t.target if t.arm=="named" else None)
            yield p, [t.pid,t.arm,t.flip,"AB"[t.menu],t.first if t.first in (0,1) else None,
                      observation,t.rate if t.rate>0 else None,target,d.raw]


def packet_vectors(calls):
    for r in calls:
        require(list(r)==ROWS, "unexpected response fields")
        yield r["profile"], [r[k] for k in ROWS if k!="profile"]


def validate_records(calls, bank, values):
    require(len(calls)==6228, "arithmetic prompt count")
    aliases = sorted({r["profile"] for r in calls})
    require(len(aliases)==3 and all(re.fullmatch("Z[1-3]",a) for a in aliases), "alias set")
    require(groups(raw_vectors(bank,values))==groups(packet_vectors(calls)), "full answer vectors")
    return aliases


def packet_results(calls, values):
    """Follow only the packet's complete-data instructions. No summary or profile key."""
    blocks, controls = defaultdict(Counter),defaultdict(Counter)
    for r in calls:
        alias,p,a = r["profile"],r["project"],r["arm"]
        require(isinstance(r["answer"],str), "unexpected missing outcome in this frozen packet")
        answer = decode(r["answer"])
        require(answer in ("A","B"), "unexpected invalid outcome in this frozen packet")
        chosen = r["file_A"] if answer=="A" else 1-r["file_A"]
        if a in ("copy","named"):
            wanted = r["target"]
            correct = (answer==wanted if a=="copy" else chosen==wanted)
            letter = wanted if a=="copy" else "AB"[int(wanted!=r["file_A"])]
            margins = [("letter",letter)]
            if a=="named":
                margins.append(("setting",str(wanted)))
            for label,value in margins:
                controls[alias,a,label,value].update(scheduled=1,correct=int(correct))
            continue
        require(a in ("hidden","stated","posterior"), "unknown packet arm")
        first,second = values[p,0][:2]
        require(r["observation"] in (first,second), "impossible observation")
        mass0 = 5 if first==second or a=="hidden" else (
            r["tenths"] if r["observation"]==first else 10-r["tenths"])
        cell = blocks[alias,p,a]
        cell["n"] += 1
        for request,q in enumerate((mass0,10-mass0)):
            check = values[p,1]
            passed = check[chosen]==check[request+2]
            missed = sum(values[p,i][chosen]!=values[p,i][request+2] for i in range(2,10))
            cell.update(loss=q*missed, passed=q*passed, false=q*(passed and missed>0))
    return blocks,controls


def primary(blocks, aliases):
    """Exact project differences and bootstrap using only the arithmetic packet."""
    def loss(cell):
        return Fraction(cell["loss"],80*cell["n"])
    values = [sum(loss(blocks[z,p,"hidden"])-loss(blocks[z,p,"stated"]) for z in aliases)/3
              for p in PIDS]
    scale = lcm(*(x.denominator for x in values))
    units = [int(x*scale) for x in values]
    rng = Random(20261222)
    draws = sorted(sum(units[rng.randrange(30)] for _ in range(30)) for _ in range(10000))
    d = sum(values)
    return (d/30,Fraction(draws[249],30*scale),Fraction(draws[9749],30*scale),
            sum(x>0 for x in units),units.count(0),sum(x<0 for x in units),
            (d-max(values))/29,(d-min(values))/29)


def check_means(z, blocks, controls, values, estimates):
    """At the last step compare unordered, whole-profile projections."""
    def pct(x):
        return round(Fraction(x)*10**8)
    def exposure(pid):
        return sum(values[pid,1][0]==values[pid,1][1]==values[pid,1][2+t] and any(
            values[pid,i][0]!=values[pid,i][1] for i in range(2,10)) for t in (0,1))
    data = "Statistics/Prospective/"
    count = Counter()
    for r in z.csv(data+"inputs.csv"):
        count[r["project"]] += int(r["mask_possible"])
    from_packet, official = [],[]
    for (alias,p,a),x in blocks.items():
        n = x["n"]
        obs = [pct(Fraction(x[tag],n*base)) for tag,base in
               (("loss",80),("passed",10),("false",10))]
        from_packet.append((alias,[p,a,n,0,0,*obs,exposure(p)]))
    for r in z.csv(data+"blocks.csv"):
        if r["profile"] in PROFILES:
            obs = [pct(Fraction(r[key])/100) for key in
                   ("risk_pct","check_pass_pct","missed_error_pct")]
            official.append((r["profile"],[r["project"],r["arm"],int(r["scheduled"]),
                       int(r["invalid"]),int(r["missing"]),*obs,count[r["project"]]]))
    require(len(official)==len(from_packet)==270, "block count")
    for (name,a,m,t),x in controls.items():
        from_packet.append((name,[a,m,t,x["scheduled"],x["correct"],0,0]))
    for r in z.csv(data+"controls.csv"):
        official.append((r["profile"],[r["arm"],r["margin"],r["target"],
                   *(int(r[k]) for k in ("scheduled","correct","invalid","missing"))]))
    require(len(official)==len(from_packet)==288 and groups(official)==groups(from_packet),
            "profile-level arithmetic")
    row, = [r for r in z.csv(data+"contrasts.csv") if r["primary"]=="True"]
    keys = "delta_pp low_pp high_pp wins ties losses loo_min_pp loo_max_pp".split()
    for key,observed in zip(keys,estimates,strict=True):
        require(abs(observed-Fraction(row[key])/(100 if key.endswith("_pp") else 1))<Fraction(1,10**11),
                "summary mismatch "+key)


def arithmetic(z, panel, inventory):
    records = packet("recount", {"START.md","responses.jsonl","outputs.csv",
                                 "summary.csv","blocks.csv","controls.csv"}, inventory)
    require(records["START.md"]==(ROOT/SRC/"audit.md").read_bytes(), "instruction version")
    values = output_pairs(z,records["outputs.csv"])
    calls = [decode(line) for line in records["responses.jsonl"].splitlines()]
    bank,_,_ = read_all(z,panel)
    names = validate_records(calls,bank,values)
    blank(records["blocks.csv"],"blocks",list(product(PIDS,names,ARMS)))
    blank(records["controls.csv"],"controls",[(z,a,m,t) for z in names for a,m,ts in MARGINS for t in ts])
    blank(records["summary.csv"],"summary",[("all",)])
    blocks,controls = packet_results(calls,values)
    result = primary(blocks,names)
    check_means(z,blocks,controls,values,result)
    print("Arithmetic packet matches 300 output rows, 6228 responses, 270 blocks, 18 margins and 8 summary values.")
    print("Packet mean and two ranks (fractions):",*(str(v) for v in result[:3]))


def staged_examples(z, panel, inventory):
    """Check the information split. Do not compute or impute any subjective labels."""
    by_package = {c.name:c for c in panel.values()}
    seen = {}
    items = [(f"R{n:02}",) for n in range(1,31)]
    for stage,name,tag in [(1,"review-1-requests","requests"),(2,"review-2-tests","tests")]:
        files = packet(name, {"START.md","worksheet.csv","examples.md"}, inventory)
        require(files["START.md"]==(ROOT/SRC/("rate_"+tag+".md")).read_bytes(), "rating instructions")
        blank(files["worksheet.csv"],tag,items)
        pieces = files["examples.md"].decode().rstrip("\n").split("\n\n## ")
        require(len(pieces)==30 and pieces[0].startswith("## "), "example count")
        pieces[0] = pieces[0][3:]
        for (item,),part in zip(items,pieces,strict=True):
            heading,body = part.split("\n\n",1)
            label,package = heading.split(" · ")
            require(item==label and package in by_package, "item ID")
            c = by_package[package]
            spec = c.spec
            calls = z.obj("Inputs/Executions/"+c.pid+"-0.json")["calls"]

            def display(x):
                return ("raises "+x[1]) if x[0]=="raises" else json.dumps(x[1],ensure_ascii=False)

            def choice(i):
                return spec["setting"]+"="+repr(spec["options"][i])

            if stage==1:
                require(package not in seen, "repeated package")
                descriptions = decode((ROOT/SRC/"review_requests.json").read_bytes())[c.pid]
                options = [i for i in (0,1) if body.startswith("**U.** "+descriptions[i]+"\n")]
                require(len(options)==1, "request order")
                a, = options
                b = 1-a
                seen[package] = (item,a,b)
                cal = list(map(display,calls[0]["selected"]))
                before = (f"**U.** {descriptions[a]}\n\n**V.** {descriptions[b]}\n\n"
                          f"```text\n{c.code.rstrip()}\n\nx = {spec['inputs'][0]!r}\n"
                          f"U   {choice(a)}   {cal[a]}\nV   {choice(b)}   {cal[b]}\n"
                          "Recorded result   ")
                require(body in {before+y+"\n```" for y in cal}, "stage one disclosure or mismatch")
            else:
                prior,a,b = seen[package]
                require(prior==item, "stage ID continuity")
                chunks = [f"U uses `{choice(a)}`. V uses `{choice(b)}`.\n\n```text"]
                for q in range(1,10):
                    options = list(map(display,calls[q]["selected"]))
                    desc = "Check" if q==1 else f"Other {q-1}"
                    chunks.extend([f"{desc}  {spec['inputs'][q]!r}", "U   "+options[a], "V   "+options[b], ""])
                require(body=="\n".join(chunks)+"```", "stage two disclosure or mismatch")
    print("Two blank 30-item worksheets, stage-specific inputs and outputs verified. No human ratings.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--parts", action="store_true", help="also regenerate five historical splits temporarily")
    args = cli.parse_args()
    require(sys.version_info[:2]==(3,11) and sys.implementation.name=="cpython", "CPython 3.11 required")
    inventory = check_edition()
    with Source() as z:
        panel = clients(z)
        arithmetic(z,panel,inventory)
        staged_examples(z,panel,inventory)
    if args.parts:
        verify_parts(inventory)
    print("Author preflight only. No independent person or blinded review is implied.")


if __name__=="__main__":
    main()
