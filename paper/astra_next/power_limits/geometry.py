"""Enumerate all complete score pairs and certify a mean-preserving vertex sampler."""
from argparse import ArgumentParser
from collections import Counter
from functools import cache
from itertools import product
import json
from pathlib import Path

from ..record import check, create, obj_hash
from ..registration import decision
from .controls import replicate

# Counterclockwise, in percentage points. All triangles share the first vertex.
VERTICES = ((-100,0),(0,-100),(100,-100),(100,0),(96,36),
            (80,60),(60,80),(36,96),(0,100),(-100,100))


def area(a,b,p):
    """Signed double area."""
    return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])


def decompose(point):
    """Return (vertex, positive integer ticket count) pairs, including for edges."""
    check(len(point)==2 and all(type(t) is int for t in point),"scores in integer points")
    a = VERTICES[0]
    for b,c in zip(VERTICES[1:-1],VERTICES[2:],strict=True):
        weights = area(b,c,point),area(c,a,point),area(a,b,point)
        if min(weights)>=0:
            check(sum(weights)==area(a,b,c)>0,"ordered triangle")
            return tuple((p,k) for p,k in zip((a,b,c),weights) if k)
    raise ValueError("point outside score hull")


def enumerate_pairs():
    """Keep multiplicities and the first witness, avoiding any hull assumptions."""
    # F, K, R represent the three possible contributions to the primary scores.
    # Confirmations have no effect. S, P and I have the K contribution under
    # guarded scoring. Under strict scoring I would have the F contribution.
    states = {(0,0): (1,0)}
    sizes = []
    for s,t in product((0,1),repeat=2):
        weights = [q if s==t else 10-q for q in decision.RATES]
        for w in weights+[None]:
            dx,dy = (-25,-25) if w is None else (w,10-w)
            new = {}
            for (x,y),(n,code) in states.items():
                for digit,u in enumerate(((x,y),(x+dx,y),(x,y+dy))):
                    m,first = new.get(u,(0,3*code+digit))
                    new[u] = (m+n,first)
            states = new
        sizes.append(len(states))
    return states,sizes


def record(point,code):
    labels = ""
    for _ in range(24):
        code,digit = divmod(code,3)
        labels = "FKR"[digit]+labels
    check(code==0,"grade code")
    return dict(effects=list(point),raw="".join(labels[i:i+5] for i in range(0,24,6)),
                masked=labels[5::6])


@cache
def attainable():
    return frozenset(enumerate_pairs()[0])


def certificate():
    states,sizes = enumerate_pairs()
    check(sum(row[0] for row in states.values())==3**24,"all grade classes")
    ref = Path(__file__).resolve().parents[1]/"triple"/"certificate.json"
    check(VERTICES==tuple(map(tuple,json.loads(ref.read_bytes())["vertices"])),"second hull")
    for i,a in enumerate(VERTICES):
        b = VERTICES[(i+1)%len(VERTICES)]
        check(a in states and all(area(a,b,p)>0 for p in VERTICES if p not in (a,b)),
              "strict supporting edge")
    sizes_used = Counter()
    for p in states:
        parts = decompose(p)
        check(len(parts)<=3 and all(w>0 for v,w in parts),"positive probabilities")
        for i in (0,1):
            check(sum(w*(v[i]-p[i]) for v,w in parts)==0,"conditional mean")
        sizes_used[len(parts)] += 1
    witnesses = [record(p,states[p][1]) for p in VERTICES]
    replicate(witnesses+witnesses[:2])
    return dict(scores=len(states),classes=3**24,counts_by_context=sizes,
                counts_sha256=obj_hash([[*p,states[p][0]] for p in sorted(states)]),
                supports={str(k):v for k,v in sorted(sizes_used.items())},vertices=witnesses)


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    summary = certificate()
    path = Path(__file__).with_name("geometry.json")
    data = json.dumps(summary,sort_keys=True,indent=2)+"\n"
    if parser.parse_args().write:
        create(path,data)
    check(data==path.read_text(),"score hull changed")
    print(summary["classes"],summary["scores"],summary["supports"])
