"""Order an edit from one active pair. Average over positions, never over repeated offers."""
import csv
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

from ..deploy.rules import equal,single
from ..mechanical.control import assignments,METHODS
from ..mechanical.policies import take_controls
from ..transfer.checks import corpus
from ..record import check,frozen,RUNS
from .rules import GAIN,HIT,MARGINS

FIXED=tuple(f"position_{i+1}" for i in range(10))
MASKED=("masked_coin","masked_follow","masked_keep")
SERVICES=(*METHODS,"ideal")
SCOPES=("all","option","release")
AUDIT=Path(__file__).resolve().parents[1]/"card_audit/results.csv"


def order(same,requested,executed):
    """True means request the other behavior. No position or other label enters."""
    check(type(same) is bool and requested in ("A","B") and executed in ("A","B"),"bad card")
    return (requested==executed)!=same


def actions(text,installed):
    name,out=single(r"Today (Iris|Opal) ran a mode\. Its true output \(JSON\) was (.+)\.",text)
    same=equal(installed,json.loads(out))
    req=single(name+r" requested: ([AB ]+)",text).split()
    ran=single(name+r" executed:  ([AB? ]+)",text).split()
    check(len(req)==len(ran)==10,"unreadable pair row")
    if ran==["?"]*10:
        return dict(masked_follow=F(not same),masked_keep=F(0),masked_coin=F(1,2))
    entries=[F(order(same,x,y)) for x,y in zip(req,ran,strict=True)]
    return dict(zip(FIXED,entries,strict=True),raw_uniform=sum(entries)/10)


def inputs(profile):
    rows={}
    for row in frozen(RUNS/("transfer_"+profile))[1]:
        m=row["meta"]
        if m["mode"]!="one" or m["view"] not in ("raw","masked"):
            continue
        key=(m["uid"],m["start"],m["producer"],m["n"])
        check(key not in rows,"duplicate offer")
        rows[key]=row["prompt"]
    check(rows.keys()==set(product(corpus(),(0,1),(0,1),(None,1,4,5,6,9))),"offers")
    return rows


def switch(item,producer,service):
    s=item["start"]
    if service=="ideal":
        return 1-s
    offer=assignments(item,producer,service)
    return s if offer is None else offer["joint"]


def tally(cards):
    n=cards["assignments"]
    check(cards["working"]==cards["faulty"]==5*n and n in (8,32,40,160,200),"masses")
    p=cards["preserved"]/(5*n)
    r=cards["repaired"]/(5*n)
    return dict(preservation=p,repair=r,success=(p+r)/2,**cards)


def compare(target):
    with AUDIT.open() as f:
        by_key={(v["scope"],v["reader"],v["service"]):v for v in csv.DictReader(f)}
    check(len(by_key)==252,"audit table length")
    for (scope,k,service),v in by_key.items():
        result=target[scope][service][k]
        for field,label in (("preserved","preservation"),("repaired","repair")):
            check(result[label]==F(int(v[field]),int(v["each_denominator"])),"audit discrepancy")
        check(100*result["success"]==F(v["success_pct"]),"success disagreement")


def table():
    controls=take_controls()
    offers=inputs("g")
    check(offers==inputs("t"),"different plans")
    ledger=defaultdict(Counter)
    for (u,s,z,n),prompt in offers.items():
        item=controls[u,s]
        installed=corpus()[u][0]["examples"][0]["outputs"][s]
        proposals=actions(prompt,installed)
        # Only now consult assignment labels for scoring.
        expect=(5 if n is None else n if z!=s else 10-n)
        if n is not None:
            check(proposals["raw_uniform"]==F(expect,10),"card probability")
        else:
            check(proposals["masked_follow"]==(s!=z),"producer")
        for method in SERVICES:
            y=switch(item,z,method)
            for reader,rate in proposals.items():
                for scope in ("all","option" if item["option"] is not None else "release"):
                    ledger[scope,method,reader].update(
                        assignments=1,working=10-expect,faulty=expect,orders=rate,
                        preserved=(10-expect)*(1-rate*(y!=s)),repaired=expect*rate*(y==1-s))
    check(len(ledger)==252,"incomplete service grid")
    out={}
    for scope in SCOPES:
        out[scope]={}
        for service in SERVICES:
            cells={k:tally(ledger[scope,service,k]) for k in (*FIXED,*MASKED,"raw_uniform")}
            raw=cells["raw_uniform"]
            for key in ("orders","preservation","repair","success"):
                check(sum(cells[k][key] for k in FIXED)/10==raw[key],"averaging order")
            deltas={}
            for arm in MASKED:
                base=cells[arm]
                dp,dr=(raw[k]-base[k] for k in ("preservation","repair"))
                deltas[arm]=dict(dp=dp,dr=dr,meets={str(m):dp>=GAIN and dr> -m for m in MARGINS})
            cells["contrasts"]=deltas
            out[scope][service]=cells
        check(out[scope]["ideal"]["raw_uniform"]["success"]==HIT,"ideal one card")
    compare(out)
    return out
