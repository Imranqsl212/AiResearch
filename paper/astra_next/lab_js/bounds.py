"""Sharp marginal ranges with one unknown outcome per distinct task and file."""
from collections import Counter, defaultdict

from ..js_transfer.score import weights
from ..record import check


OUTCOMES = (0,1,None)
METRICS = ("preserved","repaired","success")
VIEWS = {"raw":{"raw":1},"posterior":{"posterior":1},"confirmed":{"confirmed":1},
         "posterior_minus_raw":{"posterior":1,"raw":-1}}


def contribution(row, label):
    a,b = weights(row)
    x = a if label == row["start"] else 0
    y = b if label == 1-row["start"] else 0
    return x,y,x+y


def components(rows, coefficients, guard):
    known = [0,0,0]
    blocks = defaultdict(lambda: [[0,0,0] for _ in OUTCOMES])
    for row in rows:
        sign = coefficients.get(row["view"],0)
        if not sign:
            continue
        key = row["missing"]
        if key is None:
            value = row["start"] if guard and not row["valid"] else row["joint"]
            targets = [(known,value)]
        else:
            targets = zip(blocks[key], OUTCOMES, strict=True)
        for target,label in targets:
            for j,v in enumerate(contribution(row,label)):
                target[j] += sign*v
    return known,blocks


def cell(rows, coefficients, guard):
    """Each endpoint can select different extremizing labels. Units are tenths."""
    known,blocks = components(rows,coefficients,guard)
    sizes = []
    for v in coefficients:
        part = [r for r in rows if r["view"] == v]
        w = sum(weights(r)[0] for r in part)
        check(w == 5*len(part) > 0, "unbalanced cell")
        sizes.append(len(part))
    check(len(set(sizes))==1,"different treatment counts")
    n = sizes[0]
    out = {}
    for j,m in enumerate(METRICS):
        lo = hi = known[j]
        for block in blocks.values():
            values = [p[j] for p in block]
            lo += min(values)
            hi += max(values)
        out[m] = [lo,hi,n*(10 if j==2 else 5)]
    return out


def report(rows):
    check(len(rows)==len({r["trial_id"] for r in rows})==560,"wrong denominator")
    result = {}
    for mode in ("one","edit"):
        group = [r for r in rows if r["mode"]==mode]
        check(Counter(r["view"] for r in group)==dict(raw=112,posterior=112,confirmed=56),
              "incorrect cells")
        result[mode] = dict(
            counts={view:dict(n=len(part),valid=sum(r["valid"] for r in part),
                              missing=sum(r["missing"] is not None for r in part),
                              length=sum(r["finish"]=="length" for r in part))
                    for view in ("raw","posterior","confirmed")
                    for part in ([r for r in group if r["view"]==view],)},
            **{t:{name:cell(group,coeff,guard) for name,coeff in VIEWS.items()}
               for t,guard in (("guarded",True),("strict",False))})
    return result


def priorities(rows):
    """Largest guaranteed reduction in the display effect width per verified file."""
    unknown = Counter(r["missing"] for r in rows if r["missing"] is not None)
    _,blocks = components(rows,VIEWS["posterior_minus_raw"],True)
    def width(key):
        values = [v[2] for v in blocks[key]]
        return max(values)-min(values)
    return [dict(file=k,calls=unknown[k],width_tenths=width(k))
            for k in sorted(unknown,key=lambda k:(-width(k),k))]
