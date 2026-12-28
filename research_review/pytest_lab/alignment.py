"""SYNTHETIC DATA. Separate the mean change in revision mix from its alignment
with the selected verdicts. Offline toy panels only. No study inputs or calls.
"""
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import information as info
sys.path.pop(0)

TAG = info.TAG
need = info.need
P, M, I = range(3)
ACTIONS = (P, M, I)
METRICS = ("gain", "common", "alignment")


@dataclass(frozen=True)
class Case:
    verdicts: tuple
    w: tuple
    s: tuple

    def __post_init__(self):
        for data, size, states in ((self.verdicts,2,(0,1)), (self.w,4,ACTIONS), (self.s,4,ACTIONS)):
            need(type(data) is tuple and len(data) == size and
                 all(x is None or type(x) is int and x in states for x in data), "bad case")

    def allowed(self):
        return product(*[(0,1) if x is None else (x,) for x in self.verdicts])

    def fill(self, verdicts, scores):
        left = max(ACTIONS,key=scores.__getitem__)
        right = min(ACTIONS,key=scores.__getitem__)
        return Case(tuple(verdicts), tuple(left if a is None else a for a in self.w),
                    tuple(right if a is None else a for a in self.s))

    def best(self, scores):
        return (sum(scores[x] if x is not None else max(scores) for x in self.w)
                -sum(scores[x] if x is not None else min(scores) for x in self.s))


def cases(panel):
    """Start from the synthetic request reader, including schedule and byte checks."""
    body = info.prepare(tuple(panel.tasks.values()),tuple(panel.rows.values()),domain=TAG)
    need(body == panel, "unbound projection")
    def arm(code, label):
        return tuple(I if x == info.INVALID else x for x in body.choices[code,label])
    return tuple(Case(t.verdicts, arm(t.code, info.W), arm(t.code,info.S))
                 for t in body.tasks.values())


def describe(rows):
    """Direct scoring of a completed panel and its symmetric accounting identity."""
    n = len(rows)
    if not n:
        return None
    need(all(None not in r.verdicts+r.w+r.s for r in rows), "incomplete")
    def loss(arm, verdicts):
        return sum((verdicts+(1,))[a] for a in arm)
    w = Q(sum(loss(r.w,r.verdicts) for r in rows),4*n)
    s = Q(sum(loss(r.s,r.verdicts) for r in rows),4*n)
    common = Q(sum(loss(r.w,f.verdicts)-loss(r.s,f.verdicts) for r in rows for f in rows),4*n*n)
    pairs = [(r.verdicts+(1,),a,b) for r in rows for a,b in zip(r.w,r.s,strict=True)]
    changed = [v[a]-v[b] for v,a,b in pairs if I not in (a,b) and a != b]
    # u is positive for a tilt toward merged. z is positive for fewer invalids.
    u = [Q(r.w.count(P)-r.s.count(P)-r.w.count(M)+r.s.count(M),8) for r in rows]
    z = [Q(r.w.count(I)-r.s.count(I),4) for r in rows]
    d = [p-m for p,m in (r.verdicts for r in rows)]
    a = [1-Q(p+m,2) for p,m in (r.verdicts for r in rows)]
    def components(x,y):
        own = sum(l*r for l,r in zip(x,y,strict=True))/n
        cross = sum(x)*sum(y)/(n*n)
        return dict(gain=own,common=cross,alignment=own-cross)
    file = components(u,d)
    invalid = components(z,a)
    total = dict(gain=w-s,common=common,alignment=w-s-common)
    need(all(file[k]+invalid[k] == total[k] for k in METRICS), "accounting")
    return dict(**total, w=w, s=s, relative_file_mix=file, invalid_frequency=invalid,
                switches=[changed.count(t) for t in (1,-1,0)],
                invalid_pairs=sum(I in (a,b) for _,a,b in pairs))


def totals(rows):
    ranges = []
    for i in (P,M):
        known = sum(r.verdicts[i] == 1 for r in rows)
        ranges.append(range(known,known+sum(r.verdicts[i] is None for r in rows)+1))
    return product(*ranges)


def scores(verdicts, n, counts, key, sign):
    # Units are 1/(4*n*n). At fixed counts each choice contributes independently.
    own = tuple(n*v for v in verdicts+(1,))
    cross = counts+(n,)
    if key == "gain":
        return tuple(sign*v for v in own)
    if key == "common":
        return tuple(sign*v for v in cross)
    return tuple(sign*(local-global_) for local,global_ in zip(own,cross,strict=True))


def constrained(rows, counts, sign):
    """Best centered score among panels with given failure counts for both files.

    Each prefix retains the best total for each feasible pair of counts.
    Store two bits per repository to reconstruct an attaining verdict vector.
    """
    n = len(rows)
    a,b = counts
    states = {(0,0):(0,0)}
    for index,row in enumerate(rows):
        remain = n-index-1
        nxt = {}
        for p,m in row.allowed():
            inc = row.best(scores((p,m),n,counts,"alignment",sign))
            for (i,j),(total,path) in states.items():
                x,y = i+p,j+m
                if x <= a <= x+remain and y <= b <= y+remain:
                    prior = nxt.get((x,y))
                    if prior is None or total+inc > prior[0]:
                        nxt[x,y] = total+inc,(path<<2) | (2*p+m)
        states = nxt
    score,code = states[counts]
    vs = tuple(divmod((code>>(2*k)) & 3, 2) for k in reversed(range(n)))
    return score,vs


def first_verdicts(rows, counts):
    """Construct any allowed joint verdict vector with these marginal counts."""
    rest = [counts[i]-sum(r.verdicts[i]==1 for r in rows) for i in (P,M)]
    def assign(i,v):
        if v is not None:
            return v
        k = int(rest[i]>0)
        rest[i] -= k
        return k
    return tuple(tuple(assign(i,v) for i,v in enumerate(r.verdicts)) for r in rows)


def optimize(rows,key,sign):
    n = len(rows)
    need(0 < n <= 30 and key in METRICS and type(sign) is int and sign in (-1,1),
         "invalid problem")
    best = None
    for pair in ([(0,0)] if key == "gain" else totals(rows)):
        def payoff(r,v):
            return r.best(scores(v,n,pair,key,sign))
        if key == "alignment":
            value,vs = constrained(rows,pair,sign)
        elif key == "common":
            vs = first_verdicts(rows,pair)
            value = sum(payoff(r,v) for r,v in zip(rows,vs,strict=True))
        else:
            selected = [max((payoff(r,v),v) for v in r.allowed()) for r in rows]
            value = sum(x for x,_ in selected)
            vs = [v for _,v in selected]
        if best is None or value > best:
            best = value
            assignment = vs,pair
    vs,pair = assignment
    witness = tuple(r.fill(v,scores(v,n,pair,key,sign)) for r,v in zip(rows,vs,strict=True))
    bound = Q(sign*best,4*n*n)
    need(describe(witness)[key]==bound, "unattained endpoint")
    return bound,witness


def report(rows, *, domain, witnesses=False):
    need(domain == TAG and type(rows) is tuple and len(rows) <= 30
         and all(type(r) is Case for r in rows), "synthetic case set required")
    files = sum(r.verdicts.count(None) for r in rows)
    replies = sum(r.w.count(None)+r.s.count(None) for r in rows)
    out = dict(domain=TAG, repositories=len(rows), positions_per_arm=4*len(rows),
               missing_verdicts=files, missing_replies=replies, complete=None, bounds=None)
    if not rows:
        return out
    out["bounds"] = {}
    if not files and not replies:
        out["complete"] = describe(rows)
    for key in METRICS:
        opt = [optimize(rows,key,s) for s in (-1,1)]
        out["bounds"][key] = [v for v,_ in opt]
        if witnesses:
            out.setdefault("witnesses",{})[key] = [[vars(r) for r in w] for _,w in opt]
    return out

def example_panel(neutral):
    """Byte-validated fictional schedules. Every withheld decision is the same by layout."""
    verdicts = [(1,0),(1,0),(0,0),(0,0)]
    shown = ("MPMM","MPMM")+neutral
    titles = ["Synthetic preference "+word for word in ("one","two","three","four")]
    _,schedule = info.example(verdicts,titles)
    answers = {}
    for row in schedule:
        code,arm,bits = row.uid.split(".")
        choices = "PPMM" if arm == info.W else shown[int(code,16)-1]
        choice = int(choices[int(bits,2)] == "M")
        answers[row.uid] = "A" if choice == int(bits[0]) else "B"
    return info.prepare(*info.example(verdicts,titles,answers=answers),domain=TAG)


def examples():
    data = {}
    for label,pair in (("positive",("PPPP","MMMM")),
                       ("zero",("MPPM","MMMM")),
                       ("negative",("MMMM","MMMM"))):
        data[label] = cases(example_panel(pair))
    data["invalid_only"] = (Case((0,0),(I,)*4,(P,)*4),)
    data["interrupted"] = (Case((1,0),(P,)*4,(M,)*4),
                           Case((0,None),(M,)*4,(P,)*4))
    data["unmeasured"] = (Case((None,None),(None,)*4,(None,)*4),)
    data["empty"] = ()
    return data


if __name__ == "__main__":
    need(sys.argv[1:] in ([], ["--witnesses"]), "optional --witnesses only")
    print(json.dumps(dict(domain=TAG, examples={
        k: report(v,domain=TAG,witnesses=len(sys.argv)==2)
        for k,v in examples().items()}), default=str, sort_keys=True, indent=2))
