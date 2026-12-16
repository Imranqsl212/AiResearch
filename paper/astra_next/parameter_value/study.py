"""Post hoc limits on using a response in place of one decision parameter."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

from ..interfaces import parse
from ..priors.design import FIELDS, plan, predict
from ..record import RUNS, ROOT, check, create, finished

BITS = (0,1)
SIGNALS = ("none","letter","response","byte")
SEEN = ("letter","response")
DEST = Path(__file__).with_name("results.json")


@dataclass(frozen=True)
class Observation:
    base: F
    gap: F
    target: int
    letter: str
    raw: str
    actual: F


def collect(k):
    h, rows = finished(RUNS/("priors_"+k))
    groups = defaultdict(dict)
    for template,(row,end) in zip(plan(k),rows,strict=True):
        check(all(row[key]==v for key,v in template.items()),"changed design")
        m = row["meta"]
        group = (m["family"],m["uid"],m["start"],m["producer"])
        cell = m["arm"],m["swap"]
        letter = parse(end)
        check(letter in ("A","B") and cell not in groups[group],"invalid or repeated observation")
        a,b = predict(m).losses
        groups[group][cell] = Observation(min(a,b),abs(a-b),int(b<a),letter,end["response"],
                                           (a,b)[m["labels"].index(letter)])
    check(len(groups)==120 and all(len(q)==4 for q in groups.values()),"missing data")
    return h["model"],groups


@dataclass(frozen=True)
class Contrast:
    base: F
    first: F
    second: F
    letter: bool
    response: bool

    def difference(self,signal):
        return {"none":False, "byte":True, "response":self.response, "letter":self.letter}[signal]

    def regret(self,t):
        return min((1-t)*self.first,t*self.second)

    def knot(self):
        return self.first/(self.first+self.second)


def edges(group):
    check(set(group)==set(product(BITS, repeat=2)),"incomplete group")
    for i in BITS:
        a,b = (group[i,j] for j in BITS)
        check((a.base,a.gap,a.target)==(b.base,b.gap,b.target),"relabeling changed the problem")
    for j in BITS:
        a,b = (group[i,j] for i in BITS)
        check(a.target!=b.target and min(a.gap,b.gap)>0,"no strict reversal")
        yield Contrast(a.base+b.base,a.gap,b.gap,a.letter!=b.letter,a.raw!=b.raw)


def limits(groups):
    pairs = [list(edges(g)) for g in groups]
    values = [p for q in pairs for p in q]
    n = len(values)
    regime = {}
    for s in SIGNALS:
        c = sum(p.difference(s) for p in values)
        loss = sum(p.base+(0 if p.difference(s) else min(p.first,p.second)) for p in values)
        regime[s] = dict(distinct_pairs=c,max_optimal=n+c,sum_loss=str(loss))
    both = {s:sum(all(p.difference(s) for p in q) for q in pairs) for s in SEEN}
    rename = Counter(g[i,0].letter+g[i,1].letter for g in groups for i in BITS)
    return dict(rows=2*n,pairs=n,quartets=len(groups),regimes=regime,both=both,
                rename={k:rename[k] for k in ("AA","BB")})


def ratio(values,t,s):
    """Fraction of the full information gain attainable with signal s at 0<t<1."""
    check(0<t<1 and bool(values),"empty denominator")
    numerator = denominator = F(0)
    for p in values:
        w = p.regret(t)
        denominator += w
        if p.difference(s):
            numerator += w
    return numerator/denominator


def span(groups):
    data = [p for g in groups for p in edges(g)]
    points = sorted({p.knot() for p in data})
    out = {}
    for s in SEEN:
        r = {x:ratio(data,x,s) for x in points}
        out[s] = dict(minimum=str(min(r.values())),maximum=str(max(r.values())),
                      half=str(ratio(data,F(1,2),s)),knots={str(x):str(y) for x,y in r.items()})
    return out


def profile(k,reference):
    model, groups = collect(k)
    by = {f:[g for (family,*_),g in groups.items() if family==f] for f in FIELDS}
    check(all(len(v)==20 for v in by.values()),"contrast balance")
    pooled = limits(groups.values())
    total = sum(a.actual for g in groups.values() for a in g.values())
    base = F(pooled["regimes"]["byte"]["sum_loss"])
    c = reference[k]["pooled"]["choices"]
    check(float(total/480)==c["mean_loss_bounds"][0] and float(base/480)==c["minimum_mean_loss"],
          "different primary loss")
    frequencies = dict(pooled=span(groups.values()),families={f:span(q) for f,q in by.items()})
    summary = {f:limits(v) for f,v in by.items()}
    for section,record in {"pooled":pooled,**summary}.items():
        part = frequencies["pooled"] if section=="pooled" else frequencies["families"][section]
        laws = {s:F(y["sum_loss"]) for s,y in record["regimes"].items()}
        for s in SEEN:
            check(F(part[s]["half"])==(laws["none"]-laws[s])/(laws["none"]-laws["byte"]),
                  "cost normalizations disagree")
    return dict(model=model,pooled=pooled,families=summary),frequencies


def study():
    reference = json.loads((ROOT/"priors/results.json").read_bytes())
    equal, mixture = {}, {}
    for k in "tg":
        equal[k],mixture[k] = profile(k,reference)
    return dict(equal=equal,mixture=mixture)


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    report = study()
    buf = (json.dumps(report,indent=2,sort_keys=True)+"\n").encode()
    if args.write:
        create(DEST,buf)
    check(DEST.read_bytes()==buf,"parameter result mismatch")
    for k in "tg":
        print(k,report["equal"][k]["pooled"])
        print("pooled extrema",k,{s:(float(F(a["minimum"])),float(F(a["maximum"])))
                                    for s,a in report["mixture"][k]["pooled"].items()})
