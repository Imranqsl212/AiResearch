"""Pair every raw and probability-assisted standard-library decision by exact task.

Supplementary description specified while Linux collection was in progress,
before opening any Linux response. The original control screens still apply.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from .guard import check
from .design import c_target


def paired(data,tests,summary):
    blocks = defaultdict(dict)
    for x,k in data:
        if x.arm=="order":
            continue
        m = x.meta
        address = (x.name,m["shown"],m["flip"],m["order"],m["rate"])
        block = blocks[address]
        check(x.arm not in block,"duplicate raw or assisted item")
        block[x.arm] = (x,k)
    check(len(blocks)==384,"matched transfer roster")
    out = []
    for (name,shown,flip,order,rate),pair in sorted(blocks.items()):
        (x,a),(y,b) = pair["raw"],pair["provided"]
        aim = c_target(x.meta)
        check(x.meta==y.meta and aim==c_target(y.meta),"mismatched transfer pair")
        raw,aid = (item.message.splitlines() for item in (x,y))
        change, = [i for i,(l,r) in enumerate(zip(raw,aid,strict=True)) if l!=r]
        check(raw[change].startswith("Request probabilities before") and
              aid[change].startswith("Request probabilities after"),"extra prompt change")
        label = ("unusable" if None in (a,b) else "both" if a==b==aim else
                 "lost" if a==aim else "gained" if b==aim else "neither")
        def counts(answer):
            if answer is None:
                return 40
            file = int(answer=="B")^flip
            # Enumerate all four inputs and the ten cards for each display.
            return sum(outputs[file]!=outputs[shown if n<rate else 1-shown]
                       for outputs in tests[name] for n in range(10))
        u,v = counts(a),counts(b)
        out.append(dict(api=name,shown=shown,flip=flip,order=order,rate=rate,
            raw_id=x.uid,provided_id=y.uid,raw=a,provided=b,answer=aim,
            transition=label,raw_cost=u,provided_cost=v,prevented=u-v))
    for arm in ("raw","provided"):
        check(sum(r[arm]==r["answer"] for r in out)==summary["arms"][arm]["hits"],"changed accuracy")
        check(Fraction(sum(r[arm+"_cost"] for r in out),40*len(out))==summary["arms"][arm]["loss"],
              "card enumeration differs")
    changes = Counter(r["transition"] for r in out)
    deltas = Counter()
    for r in out:
        deltas[r["api"]]+=r["prevented"]
    check(len(deltas)==24,"module count")
    totals = {name:changes[name] for name in ("both","gained","lost","neither","unusable")}
    return dict(**totals,operations_better=sum(v>0 for v in deltas.values()),
                operations_worse=sum(v<0 for v in deltas.values()),
                operations_equal=sum(v==0 for v in deltas.values()),
                net_prevented=sum(deltas.values()),denominator=40*len(out)),out
