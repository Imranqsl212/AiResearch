"""Release scores and stability. Historical observations remain separate from new evidence."""
from __future__ import annotations

from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import combinations,product
import random

from paper.astra_next.record import finished
from . import endpoints as E
from .design import (MARGINS, PLAN, REPEATS, STOCHASTIC, releases, projects,
                     repeat_cases)
from .guard import check
from .transport import sha


def anchor(name):
    check(name in ("pickrelease_t","pickrelease_m"),"historical name")
    h,entries = finished(PLAN.parents[1]/name)
    items = {sha(x.message.encode()):x for x in releases()}
    source = []
    for row,end in entries:
        x = items.pop(row["prompt_sha256"])
        check(x.meta==row["meta"] and x.message==row["prompt"],"message change in anchor")
        k = E.reply(x,dict(reply=end["response"],finish=end["finish"]))
        source.append((x,k))
    check(not items,"missing historical items")
    return h["model"],source


def sensitivity(groups):
    """Percentiles of pooled ratios, resampling groups with all their members."""
    draws = 10000
    rng = random.Random(20261220)
    estimates = []
    for _ in range(draws):
        sample = rng.choices(groups,k=len(groups))
        a,b = zip(*sample,strict=True)
        estimates.append(F(sum(a),sum(b)))
    estimates.sort()
    return dict(**E.deletion(groups),q025=estimates[249],q975=estimates[9749],draws=draws)


def order_profile(data):
    by_case = E.release_scores(data)
    c = Counter()
    for row in by_case.values():
        c.update(row)
    return dict(c)


def summarize(data,received):
    check(len(data)==600,"use the complete roster with missing markers")
    observed = {x.uid for x,k in data if x.uid in received}
    scores = E.release_scores(data)
    result = E.release_decision(scores,len(observed)==600)
    diff = result["scores"]["gap"]
    missing = Counter(x.arm for x,k in data if x.uid not in observed)
    low = diff-missing["high"]-missing["low"]
    high = diff+missing["keep"]+missing["change"]
    informed = defaultdict(dict)
    for x,k in data:
        if x.arm in ("high","low"):
            informed[x.meta["case"],x.meta["flip"]][x.arm] = (
                x.uid in observed,k,E.classify(x,k)[1])
    possible_same = same_at_max_gap = 0
    for cells in informed.values():
        a,b = cells.values()
        if (not a[0] or a[1] is not None) and (not b[0] or b[1] is not None):
            repeated = a[0] and b[0] and a[1]==b[1]
            possible_same+=int(not (a[0] and b[0]) or repeated)
            same_at_max_gap+=int(repeated or (not a[0] and b[2]) or (not b[0] and a[2]))
    bounds = dict(gap_min=F(low,240),gap_max=F(high,240),max_same=possible_same,
                  maxima={a:result["scores"][a]+missing[a] for a in MARGINS})
    # A further same-letter pair beyond this count costs exactly one evidence hit.
    potential = (high-max(0,90-same_at_max_gap)>=48 and possible_same>=90 and
                 all(result["scores"][a]+missing[a]>=90 for a in ("keep","change")))
    result.update(received=len(observed),usable=sum(k is not None for x,k in data),
                  bounds=bounds,possible=potential)
    if result["complete"]:
        result["sensitivity"] = sensitivity(E.by_namespace(scores))
    else:
        result["sensitivity"] = None
    result["answers"] = {a:dict(Counter(k or "invalid" for x,k in data if x.arm==a and x.uid in observed))
                         for a in (*MARGINS,"mask")}
    rows = [dict(case=cid,project=projects()[cid]["project"],namespace=projects()[cid]["namespace"],
                 received=sum(x.meta["case"]==cid and x.uid in observed for x,k in data),**cell)
            for cid,cell in scores.items()]
    return result,rows


def agreement_bounds(valid,seen):
    """Jointly assign missing replies within each triple when maximizing pair matches."""
    unanimous = pairs = 0
    for uid in valid[0]:
        options = [(panel[uid],) if uid in received else ("A","B")
                   for panel,received in zip(valid,seen,strict=True)]
        choices = list(product(*options))
        unanimous+=any(None not in trio and len(set(trio))==1 for trio in choices)
        pairs+=max(sum(a is not None and a==b for a,b in combinations(t,2)) for t in choices)
    return dict(max_unanimous=unanimous,max_pair_same=pairs)


def repeat_summary(stages,received):
    def subset(s):
        return [(x,k) for x,k in stages[s] if x.meta["case"] in repeat_cases()]
    result = {}
    for regime,parts in (("greedy",("release",*REPEATS[:2])),("sampled",STOCHASTIC)):
        panels = [subset(s) for s in parts]
        valid = [{x.uid:k for x,k in rows} for rows in panels]
        counts = [sum(x.uid in received[s] for x,k in rows) for s,rows in zip(parts,panels,strict=True)]
        result[regime] = dict(complete=counts==[120]*3,received=counts,
                              by_pass=[order_profile(rows) for rows in panels],
                              agreement={**E.stability(valid),
                                         **agreement_bounds(valid,[received[s] for s in parts])})
        arms = defaultdict(list)
        for x,k in panels[0]:
            tri = [p[x.uid] for p in valid]
            group = "orders" if x.arm in ("change","keep") else "evidence" if x.arm!="mask" else "mask"
            arms[group].append(tri)
        result[regime]["by_arm"] = {
            name:dict(n=len(triples),valid=sum(None not in t for t in triples),
                      all_same=sum(None not in t and len(set(t))==1 for t in triples))
            for name,triples in arms.items()}
    return result


def conclusion(releases):
    actual = sum(r["supports"] for r in releases)
    ceiling = sum(r["possible"] for r in releases)
    return dict(supporting=actual,could_support=ceiling,complete=sum(r["complete"] for r in releases),
                decision="met" if actual>=2 else "not met" if ceiling<2 else "inconclusive")
