"""Independently check the three-period summary on stdin against S8.

Only the published ledgers and repeated execution tables in the pinned archive.
No imports from the journal analysis, post hoc calculator or model runner.
"""
from collections import Counter
import csv
from fractions import Fraction as F
from hashlib import sha256
from io import TextIOWrapper
from itertools import product
import json
from math import gcd, lcm
from pathlib import Path
import sys
from zipfile import ZipFile

BASE=Path(__file__).resolve().parents[1]
SOURCE=BASE/"paper/caller_study/output/Intent/S8_File.zip"
PIN="dd0b01e3c5d9f841803cf5bab230dd3d0186c1adb1d336a80b6a376565fdd023"
SELECTED="P01 P05 P07 P17 P23 P30".split()
MODELS=("gemma","olmo","rnj")
ARMS=("hidden","stated","posterior","copy","named")


def ok(cond,msg):
    if not cond:
        raise ValueError(msg)


def read():
    # Preserve the archived type tags and field order when comparing outcomes.
    with SOURCE.open("rb") as stream:
        ok(sha256(stream.read()).hexdigest()==PIN,"S8 digest")
        with ZipFile(stream) as z:
            info={}
            for j in range(1,31):
                pid=f"P{j:02}"
                x,y=(json.loads(z.read(f"Inputs/Executions/{pid}-{h}.json")) for h in range(2))
                ok(json.dumps(x["calls"])==json.dumps(y["calls"]) and len(x["calls"])==10,"rerun")
                distinct=[]
                for i,c in enumerate(x["calls"]):
                    ok(i==c["index"] and json.dumps(c["selected"])==json.dumps(c["explicit"]),"reference")
                    left,right=map(json.dumps,c["explicit"])
                    distinct.append(left!=right)
                info[pid]=distinct
            rows={}
            for mode in ("main","table","repeat"):
                with z.open("Statistics/Prospective/"+mode+"_ledger.csv") as fp:
                    for d in csv.DictReader(TextIOWrapper(fp,encoding="utf8")):
                        tag=(d["profile"], d["pid"],d["arm"],
                             *(int(d[c]) for c in ("flip","menu","obs","rate","first","target")))
                        v=(int(d["flip"]) if d["letter"]=="A" else 1-int(d["flip"]))
                        ok(d["state"]=="valid" and d["letter"] in ("A","B") and int(d["physical"])==v,
                           "binary choice")
                        dest=rows.setdefault(tag,[])
                        ok(len(dest)==("main","table","repeat").index(mode), "duplicate or orphan")
                        ok(not dest or dest[-1]["terminal"]<d["launch"],"period order")
                        dest.append(d)
    ok(len(rows)==6228 and sum(len(x) for x in rows.values())==13668,"coverage")
    for tag,seq in rows.items():
        profile,pid,a,flip,_,obs,rate,_,target=tag
        ok(len(seq)==2+(pid in SELECTED),"selection")
        ok(seq[0]["sequence"]==seq[1]["sequence"] and
           seq[0]["request"]!=seq[1]["request"],"main and omission")
        if len(seq)==3:
            ok(seq[0]["request"]==seq[2]["request"] and
               seq[0]["prompt_sha256"]==seq[2]["prompt_sha256"],"restored request")
        distinct=info[pid]
        v=[int(d["physical"]) for d in seq]
        n=sum(distinct[2:])
        if a in ARMS[:3]:
            ok(distinct[0]==(obs in (0,1)),"observation")
            if a=="hidden" or not distinct[0]:
                risks=[F(n,16)]*2
            else:
                modal=obs if rate==9 else 1-obs
                risks=[F(n if f==modal else 9*n,80) for f in (0,1)]
        else:
            goal=target if a=="named" else flip ^ target
            risks=[F(f!=goal) for f in (0,1)]
        yield dict(p=profile,j=pid,a=a,files=v,d=n,both=not distinct[1],risks=risks,
                   uid=".".join(map(str,tag[1:])),index=[int(d["sequence"]) for d in seq])


def verify_range(vector, answer):
    """Bit sets indexed by cost give attainable totals, without optimizing a linear functional."""
    scale=lcm(*(x.denominator for a,b,u in vector for x in (a,b)))
    ints=[(int(a*scale),int(b*scale),u) for a,b,u in vector]
    g=gcd(*(x for a,b,u in ints for x in (a,b))) or 1
    offset=0
    ways=[1]  # Low bit first. Shift by a nonnegative amount on each update.
    for a,b,free in ints:
        lo=min(a,b)
        offset+=lo//g
        left,right=(a-lo)//g,(b-lo)//g
        if free:
            ways=[(prior<<left)|(prior<<right) for prior in ways]
        else:
            ways=[((ways[i]<<left) if i<len(ways) else 0) | ((ways[i-1]<<right) if i else 0)
                  for i in range(len(ways)+1)]
    ok(answer["exception_candidates"]==len(ways)-1,"budget denominator")
    merged=0
    bracket=exact=None
    for k,bits in enumerate(ways):
        merged|=bits
        low=(merged&-merged).bit_length()-1+offset
        high=merged.bit_length()-1+offset
        if low<=0<=high and bracket is None:
            bracket=k
        if offset<=0 and merged&(1<<-offset) and exact is None:
            exact=k
        for name,threshold in (("restricted",0),("unrestricted",len(ways)-1)):
            if k==threshold:
                ok(list(map(F,answer[name]))==[F(low*g,scale),F(high*g,scale)],"range "+name)
    ok(bracket==answer["span_zero"] and exact==answer["exact_zero"],"support of zero")


def cost_rows(rows):
    counts=Counter((r["j"],r["p"]) for r in rows)
    return [tuple(F(100,counts[r["j"],r["p"]]*len(counts))*r["risks"][v] for v in (0,1))
            for r in rows]


def effects(rows,values):
    for r,w in zip(rows,values,strict=True):
        x,y,z=r["files"]
        yield w[x]-w[y],w[1-x]-w[y],x!=z


def compare_paths(rows,record):
    bins=Counter()
    tally=Counter()
    for r in rows:
        x,y,z=r["files"]
        category=("same" if x==y==z else "middle_only" if x==z else "late_only" if x==y else "early_only")
        bins[category]+=1
        if x==z!=y:
            tally.update(dict(n=1,calls=r["d"],both=r["both"],both_calls=r["both"]*r["d"]))
            diff=r["risks"][y]-r["risks"][x]
            tally.update(["worse" if diff>0 else "better" if diff<0 else "equal"])
    ok(record["n"]==len(rows) and bins==Counter(record["patterns"]) and
       tally==Counter(record["returns"]) and record["calls_total"]==8*len(rows),"trajectories")


def full_pair(cases, arm, result):
    rows=[r for r in cases if r["a"]==arm]
    costs=cost_rows(rows)
    sums=[sum(w[r["files"][i]] for r,w in zip(rows,costs,strict=True)) for i in (0,1)]
    ok(list(map(F,result["error_pct"]))==sums,"full-panel margin")
    expected=Counter(n=len(rows))
    for row in rows:
        x,y=row["files"][:2]
        if x==y:
            continue
        diff=row["risks"][y]-row["risks"][x]
        expected.update(dict(changed=1,calls=row["d"],both=row["both"],both_calls=row["d"]*row["both"]))
        expected.update(["worse" if diff>0 else "better" if diff<0 else "equal"])
    ok(expected==Counter(result["comparison"]),"full-panel switches")


def verify(data):
    cases=list(read())
    ok(set(data["full_pair_only"])==set(ARMS),"full-panel scope")
    for arm in ARMS:
        full_pair(cases,arm,data["full_pair_only"][arm])
    ok(set(data["repeated"])==set(MODELS)|{"panel"},"profile scope")
    for key,entry in data["repeated"].items():
        sample=[r for r in cases if len(r["files"])==3 and key in (r["p"],"panel")]
        ok(len(sample)==(1212 if key=="panel" else 404) and set(entry["arms"])==set(ARMS),"arm scope")
        all_terms=[]
        for arm in ARMS:
            block=[r for r in sample if r["a"]==arm]
            rec=entry["arms"][arm]
            compare_paths(block,rec)
            raw=cost_rows(block)
            ok(len(rec["error_pct"])==3,"loss positions")
            for i,reported in enumerate(rec["error_pct"]):
                ok(sum(w[r["files"][i]] for r,w in zip(block,raw,strict=True))==F(reported),
                   "balanced loss")
            changes=list(effects(block,raw))
            verify_range(changes,rec["difference_pp"])
            if arm in ("hidden","stated"):
                sign=1 if arm=="hidden" else -1
                all_terms.extend((sign*a,sign*b,u) for a,b,u in changes)
            if arm in ARMS[:3]:
                for name in ("calls","switches"):
                    check_counts(block,rec[name],name)
        hs=[F(x)-F(y) for x,y in zip(entry["arms"]["hidden"]["error_pct"],
                                      entry["arms"]["stated"]["error_pct"],strict=True)]
        ok(list(map(F,entry["hidden_minus_stated"]))==hs,"six-project H-S")
        verify_range(all_terms,entry["change_in_contrast_pp"])
        combined=[r for r in sample if r["a"] in ARMS[:3]]
        compare_paths(combined,entry["inference"])
        for name in ("calls","switches","masked","masked_calls"):
            check_counts(combined,entry["inference"][name],name)
        if key!="panel":
            # A single return trajectory needs two boundaries, and two at
            # the starts of the second and third periods always suffice.
            cut=entry["boundaries"]
            ok(any(r["files"][0]==r["files"][2]!=r["files"][1] for r in sample)
               and cut["minimum"]==len(set(cut["cuts"]))==len(cut["cuts"])==2,"regime count")
            steps=0
            for row in sample:
                seq=[v+2076*j for j,v in enumerate(row["index"])]
                for j in range(2):
                    if row["files"][j]!=row["files"][j+1]:
                        steps+=1
                        ok(any(seq[j]<=x<seq[j+1] for x in cut["cuts"]),"uncovered switch")
            ok(cut["unequal_steps"]==steps,"step count")
    ok(set(data["first_examples_in_design_order"])=={"lower","higher","equal"},"example set")
    for k,example in data["first_examples_in_design_order"].items():
        row,=[r for r in cases if r["uid"]==example["uid"] and r["p"]==example["profile"]]
        x,y,z=row["files"]
        diff=row["risks"][y]-row["risks"][x]
        ok(row["files"]==list(example["files"]) and row["index"]==list(example["positions"]) and
           x==z!=y and row["both"] and row["d"]==example["differing_calls"] and
           [row["risks"][i]*80 for i in row["files"]]==example["loss_over_80"] and
           k==("lower" if diff<0 else "higher" if diff>0 else "equal"),"case trace")
    return len(cases)


def check_counts(rows,rec,name):
    # Here the options are totals, not differences from the omission answer.
    v=[]
    for r in rows:
        n=r["d"] if name in ("calls","masked_calls") else 1
        if name.startswith("masked") and not r["both"]:
            n=0
        x,y,z=r["files"]
        v.append((F(n*(x!=y)),F(n*(x==y)),x!=z))
    verify_range(v,rec)


def displayed(value):
    x=F(value)
    if not x:
        return "0"
    m=int(abs(x)*1000+F(1,2))
    return ("−" if x<0 else "")+f"{m//1000}.{m%1000:03}"


def endpoints(pair):
    if F(pair[0])==F(pair[1]):
        return displayed(pair[0])
    return "["+", ".join(map(displayed,pair))+"]"


def check_note(data):
    note=Path(__file__).with_name("XQ6EU_BRACKETS.md").read_text(encoding="utf8")
    rows=[[v.strip() for v in line[1:-1].split("|")] for line in note.splitlines()
          if line.startswith("| ") and not line.startswith(("| Arm |","| Quantity |"))]
    t=data["repeated"]["panel"]
    expected=[]
    for key in ("hidden","stated","posterior","inference","copy","named"):
        heading={"inference":"Inference total","copy":"Copy control","named":"Named control"}
        row=t["inference"] if key=="inference" else t["arms"][key]
        expected.append([heading.get(key,key.title()),row["n"],
                         *(row["patterns"][k] for k in ("same","middle_only","early_only","late_only")),
                         *(row["returns"][k] for k in ("both","better","worse","equal"))])
    for key in ("hidden","stated","posterior","contrast","copy","named"):
        if key=="contrast":
            name,levels,rec="H−S",t["hidden_minus_stated"],t["change_in_contrast_pp"]
        else:
            name=key.title()+(" loss" if key in ARMS[:3] else " error")
            levels=t["arms"][key]["error_pct"]
            rec=t["arms"][key]["difference_pp"]
        expected.append([name,*(displayed(x) if F(x) else "0.000" for x in levels),
                         endpoints(rec["restricted"]),endpoints(rec["unrestricted"]),
                         rec["span_zero"],rec["exact_zero"]])
    ok(rows==[list(map(str,r)) for r in expected],"incorrect printed table")
    return sum(len(line)-1 for line in rows)


if __name__=="__main__":
    result=json.load(sys.stdin)
    print(verify(result),"coordinates.",check_note(result),"numeric table cells.")
    print("Triplets, discrete supports and examples agree.")
