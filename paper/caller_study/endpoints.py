"""Predefined scores. Invalid or missing values never count as evidence of stability."""
from __future__ import annotations

from collections import defaultdict,Counter
from fractions import Fraction as F
from itertools import product
from statistics import mean
from paper.astra_tse.future import grade as G, schedule as S
from .design import BOTH,c_target,cases,projects,release_target
from .guard import check


def reply(item, result):
    if result and result["finish"]=="stop":
        return G.decode(result["reply"],item.labels)
    return None


def classify(item, k):
    if item.panel=="R":
        target = release_target(item.meta)
    elif item.panel=="C":
        target = c_target(item.meta)
    else:
        t = item.trial()
        costs = G.losses(cases()[t.key],t)
        target = "".join(c for c,v in costs.items() if v==min(costs.values()))
    return target,None if target is None else k is not None and k in target


def release_scores(data):
    """data is an iterable of (Item, letter or None) including every assigned row."""
    cells = {}
    for x,k in data:
        m = x.meta
        key = (m["case"],m["flip"],x.arm)
        check(x.panel=="R" and key not in cells,"release cell")
        cells[key] = (k,classify(x,k)[1])
    by_case = {}
    for case in sorted({key[0] for key in cells}):
        s = Counter()
        for f in BOTH:
            for arm in ("keep","change","high","low","mask"):
                k,correct = cells[case,f,arm]
                s[arm+"_valid"] += int(k is not None)
                if arm!="mask":
                    s[arm] += int(correct)
            for group,a,b in (("orders","keep","change"),("inference","high","low")):
                ka,ca = cells[case,f,a]
                kb,cb = cells[case,f,b]
                s[group] += int(ca)+int(cb)
                s[group+"_both"] += int(ca and cb)
                s[group+"_same"] += int(ka is not None and ka==kb)
                s[group+"_valid"] += int(ka is not None and kb is not None)
            for arm in ("low","high"):
                k = cells[case,f,arm][0]
                s["equal_mask"] += int(k is not None and k==cells[case,f,"mask"][0])
        for group in ("orders","inference"):
            s[group+"_four"] = int(s[group]==4)
        s["gap"] = s["orders"]-s["inference"]
        by_case[case] = dict(s)
    return by_case


def release_decision(scores, complete):
    total = Counter()
    for s in scores.values():
        total.update(s)
    check(len(scores)==60,"entire release panel needed")
    passes = complete and total["keep"]>=90 and total["change"]>=90
    return dict(complete=complete,passes=passes,
                supports=passes and total["gap"]>=48 and total["inference_same"]>=90,
                scores=dict(total))


def stability(runs):
    """Three observations of a single version of the same prompt, full denominator."""
    check(len(runs)==3 and len(runs[0])==120 and all(r.keys()==runs[0].keys() for r in runs),
          "repeat panel")
    valid,all_same,pair_same,pair_ok = 0,0,0,0
    for key in runs[0]:
        tri = [r[key] for r in runs]
        valid += int(None not in tri)
        all_same += int(None not in tri and len(set(tri))==1)
        for a,b in ((0,1),(0,2),(1,2)):
            pair_same += int(tri[a] is not None and tri[a]==tri[b])
            pair_ok += int(tri[a] is not None and tri[b] is not None)
    return dict(assigned=120,valid=valid,unanimous=all_same,pair_den=360,
                pair_valid=pair_ok,pair_same=pair_same)


def transfer_loss(item, k, table):
    """Average over four new tests and ten conditional worlds. Return counts out of 40."""
    m = item.meta
    check(item.panel=="C" and item.arm!="order" and len(table)==4,"transfer context")
    selected = None if k is None else int(k=="B")^m["flip"]
    true_mode = m["shown"] ^ int(m["rate"]==1)
    sensitivity = sum(a!=b for a,b in table)
    return dict(model=40 if selected is None else sensitivity*(1 if selected==true_mode else 9),
                fixed=sensitivity*(1 if true_mode==0 else 9), best=sensitivity,
                opposite=9*sensitivity, sensitive=sensitivity)


def routing_loss(item,k,panels):
    t = item.trial()
    c = cases()[t.key]
    check(t.ticket<0,"order does not imply behavior")
    inputs = panels[t.key]
    costs = G.losses(c,t)
    w = 2 if len(set(c["results"][t.probe]))==1 else 1
    by_file = {S.action(t,label):label for label in "AB"}
    opposite = S.Trial(**{**item.meta,"rate":10-t.rate})
    inverted = G.losses(c,opposite)
    wrong = by_file[int(inverted[by_file[1]]<inverted[by_file[0]])]
    return dict(model=G.test_loss(c,t,k,inputs),weight=w,
                calibration=40 if k is None else costs[k],
                reversed=G.test_loss(c,t,wrong,inputs),
                **G.baselines(c,t,inputs))


def routing_blocks(data):
    blocks = defaultdict(dict)
    direct = Counter()
    sizes = Counter()
    for x,k in data:
        t = x.trial()
        correct = classify(x,k)[1]
        if t.ticket>=0:
            key = t.arm+str(t.ticket)
            direct[key] += int(correct)
            sizes[key] += 1
        elif t.arm in ("code","table") and G.decisive(cases()[t.key],t):
            d = blocks[x.name,t.unit()]
            key = t.arm,t.invert,t.rate
            check(key not in d,"repeated diagnostic")
            d[key] = correct
    check(len(sizes)==4 and set(sizes.values())=={112} and len(blocks)==64,"routing panel")
    by_package = defaultdict(Counter)
    for (package,_),d in blocks.items():
        check(len(d)==8,"incomplete pair of tetrads")
        code,table = (all(d[arm,inv,rate] for inv,rate in product(BOTH,(1,9))) for arm in ("code","table"))
        category = ("both" if code and table else "only_code" if code else
                    "only_table" if table else "neither")
        by_package[package][category]+=1
    return dict(direct),{p:dict(c) for p,c in sorted(by_package.items())}


def release_call(item,k,panels):
    """Ancillary bridge using the *binding* experiment on its installed direction only."""
    m = item.meta
    check(item.panel=="R" and item.arm in ("high","low"),"requires binding evidence")
    destination = ("old","new")[m["start"]]
    key = m["case"]+"-"+destination
    inputs = panels[key]
    preferred = m["shown"] ^ int(item.arm=="low") ^ m["start"]
    selected = None if k is None else int(k=="B") ^ m["flip"] ^ m["start"]
    def loss(file):
        if file is None:
            return 40
        return sum((9 if z==preferred else 1) for row in inputs for z in BOTH
                   if row["expected"][z]!=row["available"][file])
    return dict(model=loss(selected),keep=loss(0),switch=loss(1),follow_mode=loss(preferred))


def deletion(values):
    """Leave one cluster out, keeping the within-cluster denominators."""
    check(len(values)>1,"needs two clusters")
    a = sum(x for x,y in values)
    b = sum(y for x,y in values)
    loo = [F(a-x,b-y) for x,y in values]
    return dict(estimate=F(a,b),loo_min=min(loo),loo_max=max(loo),units=len(values),
                equal_groups=mean([F(x,y) for x,y in values]))


def by_namespace(scores):
    d = defaultdict(Counter)
    for key,s in scores.items():
        d[projects()[key]["namespace"]].update(num=s["gap"],den=4)
    return [(s["num"],s["den"]) for _,s in sorted(d.items())]
