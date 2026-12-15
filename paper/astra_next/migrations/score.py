"""Descriptive outcomes on four historical pairs. No extension to the pilot sample."""
import argparse
from collections import Counter
from fractions import Fraction
import gzip
import json
from pathlib import Path

from ..record import check, create, dump, finished, obj_hash
from ..transfer.score import aggregate, select, transitions
from .design import HERE, MATCH, MODES, KEYS, N, ROSTERS, UIDS, verify
from .grade import Bank, ENDPOINTS, grade
from .run import chronology, predecessor_end

GRADES = HERE/"grades.json.gz"
RESULTS = HERE/"results.json"
DELIVERY = ("strict","guarded")


def subset(rows,uid):
    return rows if uid=="all" else select(rows,uid=uid)


def tallies(rows,guard,endpoint="joint"):
    groups = {view:select(rows,view=view) for view in ("raw","masked","confirmed")}
    groups.update({"raw_"+str(n):select(groups["raw"],n=n) for n in MATCH})
    return {name:aggregate(part,endpoint,guard) for name,part in groups.items()}


def contrast(table):
    raw,masked = table["raw"],table["masked"]
    rates = {}
    for name,mass,total in (("preservation","kept_mass","working_mass"),
                            ("repair","repaired_mass","faulty_mass")):
        rates[name] = Fraction(raw[mass],raw[total])-Fraction(masked[mass],masked[total])
    a,b = rates.values()
    rate = lambda n: Fraction(table[f"raw_{n}"]["follow"],table[f"raw_{n}"]["rows"])
    return dict(preservation=str(a),repair=str(b),success=str((a+b)/2),
                target=a>=Fraction(1,20) and b>-Fraction(1,20),
                tighter=a>=Fraction(1,20) and b>-Fraction(1,40),
                one_nine=str(rate(9)-rate(1)),four_six=str(rate(6)-rate(4)))


def breakdown(rows,guard):
    # Balance by start only within the assigned producer x count distribution.
    out = {}
    for s in (0,1):
        part = select(rows,start=s)
        out[("forward","reverse")[s]] = tallies(part,guard)
    return out


def summarize(rows):
    check(len(rows)==4*N and len({r["trial_id"] for r in rows})==4*N,"incomplete grades")
    by_mode = {mode:select(rows,mode=mode) for mode in MODES}
    counts = {m:{d:{u:tallies(subset(part,u),d=="guarded") for u in ("all",*UIDS)}
                 for d in DELIVERY} for m,part in by_mode.items()}
    effects = {m:{d:{u:contrast(x) for u,x in a.items()} for d,a in b.items()} for m,b in counts.items()}
    edit = by_mode["edit"]
    omitted = {u:contrast(tallies([r for r in edit if r["uid"]!=u],True)) for u in UIDS}
    # A sensitivity to each component of the evidence rule, including the strict legacy gate.
    tests = {e:{d:tallies(edit,d=="guarded",e) for d in DELIVERY} for e in ENDPOINTS}
    directions = {d:breakdown(edit,d=="guarded") for d in DELIVERY}
    channel = {d:{v:{a+"_"+b:transitions(select(rows,view=v),a,b,guard=d=="guarded")
                      for a,b in (("pair","one"),("one","edit"),("pair","edit"))}
                  for v in ("raw","masked","confirmed")} for d in DELIVERY}
    changes = [g for g in edit if g["kind"]=="change"]
    implementation = dict(kinds=dict(Counter(g["kind"] for g in edit)),
        distinct_changed=len({g["details"]["sha256"] for g in changes}),
        subject_to_tree=sum(g["details"]["tree"]["status"]!="excluded" for g in changes),
        exhibited_target=sum(g["joint"] is not None for g in changes),
        lost_to_tree=sum(g["complete"] is not None and g["joint"] is None for g in changes),
        target_vs_legacy=sum(g["joint"] is not None and g["allgreen"] is None for g in changes))
    return dict(counts=counts,effects=effects,omit_one=omitted,criteria=tests,
                by_start=directions,channel=channel,implementation=implementation)


def analyze(root=None):
    design = verify()
    recordings = {k:finished(ROSTERS/("migrate_"+k))[1] for k in KEYS}
    blocks = chronology(recordings,predecessor_end())
    check(blocks==design["blocks"],"missing installation")
    bank = Bank(root)
    grades = {k:[grade(r,e,bank) for r,e in recordings[k]] for k in KEYS}
    profiles = {k:summarize(v) for k,v in grades.items()}
    result = dict(design=design,executions=bank.close(),grades_sha256=obj_hash(grades),profiles=profiles)
    data = (dump(grades)+"\n").encode()
    published = (json.dumps(result,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+"\n").encode()
    return data,published


def verify_or_write(root=None,write=False):
    if root is not None or write:
        check(not GRADES.exists() and not RESULTS.exists(),"already scored")
    data,published = analyze(root)
    if root is not None or write:
        create(GRADES,gzip.compress(data,mtime=0))
        create(RESULTS,published)
    check(data==gzip.decompress(GRADES.read_bytes()) and published==RESULTS.read_bytes(),"changed score")
    return json.loads(published)


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    opt = p.add_mutually_exclusive_group()
    opt.add_argument("--execute-in",type=Path)
    opt.add_argument("--write",action="store_true",help="rebuild missing output pair from execution bank")
    args = p.parse_args()
    result = verify_or_write(args.execute_in,args.write)
    print("Migration check",result["executions"])
    for k,p in result["profiles"].items():
        print(k,p["effects"]["edit"]["guarded"]["all"])
