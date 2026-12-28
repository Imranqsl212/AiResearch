"""Second check of observer bounds without the analysis implementation.

Read raw evidence with the standalone finite enumerator. Generate distinctions
from binary cuts rather than from forced equalities. When every count exists,
sorting marginal contributions gives every sharp endpoint without the dynamic
program. Fail closed if that condition ceases to hold.
"""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import accumulate, product
import json
from pathlib import Path
import sys
from zipfile import ZipFile

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from check_display import (ALL, ARCHIVE, HERE, PROFILES, average, check, digest,
                           direct, expect, normalized, percent, table)

CONTRASTS = (("hidden","stated"),("stated","posterior"),("hidden","posterior"),
             ("low","high"),("stated","low"),("stated","high"))
DOCUMENTS = ("P03","P04","P05","P07","P20")
READERS = ("P11","P19","P21")
PINS = {"consumers":"d1a9e55d1042a1b5c59798bb580d50d969fa8ec47dc155a571e0db2bd3c1a3ca",
        "consumers_repeat":"e9a970460de055cf647785d80e9c4c99721cfebcf96f039f0fe74b830f8db0c8"}
BASE = "left right profile"
KEY = BASE+" reader condition floor"


def mask(flags):
    return int("".join("1" if flag else "0" for flag in flags),2)


def partitions(edges):
    """OR of binary cuts is exactly the set of masks of all partitions.

    Each multivalued label has a binary encoding. Conversely a vector of
    binary labels is one valid output. Fix one bit to eliminate complements.
    """
    points = sorted({x for a,b in edges if a!=b for x in (a,b)})
    tests = [(1<<points.index(a),1<<points.index(b),1<<i)
             for i,(a,b) in enumerate(reversed(edges)) if a!=b]
    cuts = {sum(code for a,b,code in tests if bool(i&a)!=bool(i&b))
            for i in range(1<<max(len(points)-1,0))}
    # Adding each cut independently constructs every finite vector label.
    options = {0}
    for c in sorted(cuts):
        options |= {x|c for x in options}
    return options


def read_direct(calls):
    doc,consumers = {},{}
    with ZipFile(ARCHIVE) as z:
        panel = json.loads(z.read("Statistics/Panel/panel.json"))
        for p in DOCUMENTS:
            rows = json.loads(z.read(f"Statistics/Readback/{p}.json"))["pairs"][2:]
            check(len(rows)==8,"document workload")
            for i,r in enumerate(rows,2):
                a,b = (json.dumps(v,sort_keys=True) for v in r["output"])
                check((a==b)==r["keys_ignored_equal"],"canonical mapping")
                if calls[p][i][0]==calls[p][i][1]:
                    check(a==b and r["native_equal"],"extra recorded distinction")
            doc[p] = tuple(mask(not r[k] for r in rows) for k in ("native_equal","keys_ignored_equal"))
    for file,pin in PINS.items():
        data = (HERE/"evidence"/(file+".jsonl")).read_bytes()
        check(digest(data)==pin,"consumer receipt")
        receipts = list(map(json.loads,data.splitlines()))
        check(tuple(r["pid"] for r in receipts)==READERS,"consumer set")
        for rec in receipts:
            p = rec["pid"]
            a,b = rec["runs"]
            check(a["rows"]==b["rows"][::-1],"execution order")
            rows = [r for r in a["rows"] if r["source"]=="withheld"]
            flags = [[],[]]
            for i,(r,argument) in enumerate(zip(rows,panel[p]["inputs"][2:],strict=True),2):
                check(r["digest"]==digest(json.dumps(argument,separators=(",",":")).encode("ascii")),
                      "receiver input order")
                def outcome(action,t):
                    x,ref = r["pairs"][action]
                    check(x==ref and x["typed"]==json.loads(calls[p][i][action])[-1],
                          "receiver producer")
                    y = x["read"][t]
                    return (y["status"],y["normalized"] if y["status"]=="value" else y["name"])
                for t in range(2):
                    flags[t].append(outcome(0,t)!=outcome(1,t))
            result = tuple(map(mask,flags))
            check(consumers.setdefault(p,result)==result,"changed repeat mask")
    return doc,consumers,panel


def feasibility(calls):
    doc,fixed,panel = read_direct(calls)
    saved = table("observer_masks","project")
    inputs,outputs = {},{}
    for p in ALL:
        edges = calls[p][2:]
        full = mask(a!=b for a,b in edges)
        count = full.bit_count()
        outputs[p] = partitions(edges)
        inputs[p] = {x for x in range(256) if x & ~full == 0}
        check(outputs[p] <= inputs[p],"created distinctions")
        check({m.bit_count() for m in outputs[p]}==set(range(count+1)),
              "gap in output-only count support, cannot use sorted contributions")
        def show(data,index):
            return f"{data[p][index]:08b}" if p in data else None
        expect(saved.pop((p,)),package=panel[p]["package"],typed=f"{full:08b}", distinctions=count,
               vertices=len({v for a,b in edges if a!=b for v in (a,b)}),
               unique_edges=len({tuple(sorted((a,b))) for a,b in edges if a!=b}),
               input_masks=2**count, output_masks=len(outputs[p]),
               retained_counts=" ".join(map(str,range(count+1))),absent_counts=None,
               native=show(doc,0),ignore_order=show(doc,1),fixed0=show(fixed,0),fixed1=show(fixed,1),
               feasible_hex=" ".join(f"{x:02x}" for x in sorted(outputs[p])))
        for m in doc.get(p,())+fixed.get(p,()):
            check(m in outputs[p],"incompatible recorded partitions")
    check(not saved,"extra masks")
    return doc,fixed,inputs,outputs


def check_anchors(saved,key,d,calls,doc,fixed):
    x,y,name = key
    subsets = {"documents":DOCUMENTS,"receivers":READERS,"combined":DOCUMENTS+READERS}
    for label,ids in subsets.items():
        cases = ("typed","fixed") if label=="receivers" else ("typed","ignore_order","native")
        for condition in cases:
            totals = {arm:Q() for arm in (x,y)}
            retained = [0,0]
            rest = []
            grouped = []
            for p in ALL:
                if p not in ids:
                    pair = [Q() for _ in range(2)]
                    for i in range(2):
                        rate = d["main",name,p,x]["wrong"+str(i)]-d["main",name,p,y]["wrong"+str(i)]
                        pair[i] += sum(rate/8 for u,v in calls[p][2:] if u!=v)
                    rest.extend(pair)
                    grouped.append(sum(pair))
                    continue
                for t in range(2):
                    if condition=="typed":
                        seen = mask(u!=v for u,v in calls[p][2:])
                    elif p in doc:
                        seen = doc[p][int(condition=="ignore_order")]
                    else:
                        seen = fixed[p][t]
                    for i in range(8):
                        if seen & (1<<i):
                            retained[t] += 1
                            for arm in (x,y):
                                totals[arm] += d["main",name,p,arm]["wrong"+str(t)]/8
            n = len(ids)
            diff = totals[x]-totals[y]
            cells = {"delta":diff/n, "rest_typed":(diff+sum(rest))/30}
            for opt,tail in ((min,"min"),(max,"max")):
                for var,values in (("common",grouped),("by_request",rest)):
                    cells["rest_"+var+"_"+tail] = (diff+sum(opt(z,0) for z in values))/30
            row = saved.pop((*key,label,condition))
            expect(row,measured=n,unspecified=30-n,distinctions0=retained[0],distinctions1=retained[1],
                   risk_left=totals[x]/n,risk_right=totals[y]/n,**cells)
            percent(row,**{k+"_pp":v for k,v in cells.items()})


def sorted_extrema(contributions,counts,floor):
    """Exchange argument on equal incremental weights, all counts attainable."""
    check(len(contributions)==len(counts) and all(n>=floor for n in counts), "slots")
    ticks = [x for x,n in zip(contributions,counts) for _ in range(n-floor)]
    initial = sum(x*n for x,n in zip(contributions,counts))
    # Minimizing the retained sum removes the most positive terms first.
    def curve(reverse):
        return list(accumulate((-x for x in sorted(ticks,reverse=reverse)),initial=initial))
    return curve(True),curve(False)


def audit_frontier(frame,sites,counts,values,sets,bounds,witnesses,front):
    floor = int(frame[-1])
    lower,upper = sorted_extrema(values,counts,floor)
    check(lower[0]==upper[0], "identity")
    n = len(lower)
    def first(v,condition):
        return next((i for i,x in enumerate(v) if condition(x)),None)
    if lower[0]>0:
        adverse = lower
        touch = first(lower,lambda x:x<=0)
        cross = first(lower,lambda x:x<0)
    elif lower[0]<0:
        adverse = upper
        touch = first(upper,lambda x:x>=0)
        cross = first(upper,lambda x:x>0)
    else:
        adverse = None
        touch = cross = None
    cells = dict(typed=lower[0], minimum=min(lower), maximum=max(upper))
    row = bounds.pop(frame)
    expect(row,projects=30,slots=len(values),distinctions=sum(counts),
           negative=sum(x<0 for x in values),positive=sum(x>0 for x in values),zero=values.count(0),
           possible_costs=n,reach_or_pass_zero=touch,strict_reversal=cross,**cells)
    percent(row,**{k+"_pp":v for k,v in cells.items()})
    if frame[2]=="panel":
        for i,(a,b) in enumerate(zip(lower,upper,strict=True)):
            expect(front.pop((*frame,str(i))),lower=a,upper=b)
    for goal,i,v in (("minimum",lower.index(min(lower)),lower),
                     ("maximum",upper.index(max(upper)),upper),
                     ("reach_or_pass_zero",touch,adverse),("strict_reversal",cross,adverse)):
        if i is None:
            continue
        row = witnesses.pop((*frame,goal))
        labels = bytes.fromhex(row["masks_hex"])
        by_project = defaultdict(int)
        actual = Q()
        for p,m,x in zip(sites,labels,values,strict=True):
            check(m in sets[p] and m.bit_count()>=floor, "impossible witness")
            by_project[p] |= m
            actual += x*m.bit_count()
        removed = sum(counts)-sum(m.bit_count() for m in labels)
        check(removed==i and actual==v[i], "not an attaining reader")
        expect(row,removed=i,contrast=actual,flat_projects=sum(m==0 for m in by_project.values()),
               zero_slots=labels.count(0))
        percent(row,pp=actual)


def main():
    calls,records = direct(with_tables=False)
    d = normalized(records)
    doc,fixed,inputs,outputs = feasibility(calls)
    slopes = table("observer_slopes",BASE+" project")
    bounds = table("observer_bounds",KEY)
    witnesses = table("observer_witnesses",KEY+" goal")
    front = table("observer_frontier",KEY+" removed")
    anchors = table("observer_anchors",BASE+" subset contract")
    sizes = tuple(map(len,(slopes,bounds,witnesses,front,anchors)))
    for (x,y),name in product(CONTRASTS,PROFILES):
        key = (x,y,name)
        check_anchors(anchors,key,d,calls,doc,fixed)
        differences = {}
        for p in ALL:
            a,b = (d["main",name,p,x][m]-d["main",name,p,y][m] for m in ("wrong0","wrong1"))
            n = sum(u!=v for u,v in calls[p][2:])
            total = d["main",name,p,x]["loss"] - d["main",name,p,y]["loss"]
            check(total==n*(a+b)/8, "request decomposition")
            differences[p] = (a,b)
            row = slopes.pop((*key,p))
            expect(row,distinguishing=n,joint0=a,joint1=b,slope=a+b,typed=total)
            percent(row,typed_pp=total,conditional0_pp=n*a/4,conditional1_pp=n*b/4)
        for kind,rule,floor in product(("output","input"),("common","by_request"),("0","1")):
            frame = (*key,kind,rule,floor)
            sites,counts,values = [],[],[]
            for p in ALL:
                delta = differences[p]
                for value in (delta if rule=="by_request" else [sum(delta)]):
                    sites.append(p)
                    counts.append(sum(a!=b for a,b in calls[p][2:]))
                    values.append(value/240)
            audit_frontier(frame,sites,counts,values,outputs if kind=="output" else inputs,
                           bounds,witnesses,front)
    check(not any((slopes,bounds,witnesses,front,anchors)), "unconsumed rows")
    print("Independent binary cuts and ordered contributions agree."
          " Slopes, bounds, witnesses, frontier, anchored comparisons:",sizes)


if __name__=="__main__":
    main()
