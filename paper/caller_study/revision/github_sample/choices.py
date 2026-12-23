"""Check recovered condition-level decisions against the earlier transfer panel."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from itertools import product
import math
from ...operations import OPS
from .extract import file_hash


def rows(path):
    with path.open(encoding="utf-8",newline="") as f:
        yield from csv.DictReader(f)


def old_weights():
    return {op.api:F(sum(op.result(x,0)!=op.result(x,1) for x in op.tests),4)
            for op in OPS}


def loss(counts,arm,sensitivity):
    n=counts[arm+"_assigned"]
    u=counts[arm+"_unusable"]
    h=counts[arm+"_hits"]
    if not (0<=u<=n and 0<=h<=n-u and 0<=sensitivity<=1 and n==16):
        raise ValueError("bad loss arguments")
    return F(u,n)+sensitivity*F(h+9*(n-u-h),10*n)


def profile_counts(data,prior):
    arms=(("order",0),("raw",1),("raw",9),("provided",1),("provided",9))
    conditions=set(product((0,1),repeat=3))
    expected={(op.api,a,r,*c) for op in OPS for a,r in arms for c in conditions}
    seen=set()
    counts=defaultdict(Counter)
    for x in data:
        uid=x["uid"]
        name,arm=x["api"],x["arm"]
        rate,shown,flip,order=(int(x[k]) for k in ("rate","shown","flip","order"))
        cond=(name,arm,rate,shown,flip,order)
        if cond not in expected or uid in seen or x["profile"]!=prior["id"]:
            raise ValueError("design mismatch")
        expected.remove(cond)
        seen.add(uid)
        target="AB"[int(rate==1)^shown^flip]
        if x["target"]!=target or x["choice"] not in ("A","B","unusable"):
            raise ValueError("label mismatch")
        hit=x["choice"]==target
        c=counts[name]
        c[arm+"_assigned"]+=1
        c[arm+"_hits"]+=hit
        c[arm+"_unusable"]+=int(x["choice"]=="unusable")
        if arm=="order":
            c["target_"+str(shown)]+=hit
    if expected or len(seen)!=960:
        raise ValueError("missing decisions")
    ref=old_weights()
    if sum(ref.values())!=F(53,4):
        raise ValueError("constructed inputs")
    total=Counter()
    for c in counts.values():
        total.update(c)
    screen=min(total["target_0"],total["target_1"])>=72
    if str(screen)!=prior["screen"] or any(total[k]!=int(prior[k]) for k in ("target_0","target_1")):
        raise ValueError("control mismatch")
    for arm in ("order","raw","provided"):
        for suffix in ("_hits","_assigned"):
            if total[arm+suffix]!=int(prior[arm+suffix]):
                raise ValueError(arm+suffix)
        if total[arm+"_assigned"]-total[arm+"_unusable"]!=int(prior[arm+"_usable"]):
            raise ValueError("unusable")
        if arm!="order":
            value=sum(loss(counts[name],arm,s) for name,s in ref.items())/len(ref)
            if not math.isclose(float(value),float(prior[arm+"_loss"]),rel_tol=0,abs_tol=5.1e-11):
                raise ValueError("baseline risk mismatch")
    return {k:dict(screen=screen,**v) for k,v in counts.items()}


def recover(folder):
    index={m["profile"]:m for m in rows(folder/"ledgers.csv")}
    prior={row["id"]:row for row in rows(folder/"transfer.csv")}
    if len(index)!=15 or set(index)!=set(prior):
        raise ValueError("profile set")
    output={}
    for profile,meta in sorted(index.items()):
        if not profile.isalnum() or int(meta["recovered"])!=960:
            raise ValueError("profile or count")
        path=folder/(profile+".csv")
        if file_hash(path)!=meta["choices"]:
            raise ValueError("recovered decisions changed")
        output[profile]=profile_counts(rows(path),prior[profile])
    if sum(next(iter(v.values()))["screen"] for v in output.values())!=8:
        raise ValueError("control screen")
    return output
