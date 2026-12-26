"""Sharp, retrospective frequency bounds on the 8 observed inputs per project.

Hold all model answers, programs and evidence weights fixed. Solve the finite
transport problem by moving mass between calls, then independently check all
integer breakpoints by enumeration and dynamic programming.
"""
from __future__ import annotations

import argparse
import csv
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import comb, lcm
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from design import ARMS, BITS, PROFILES, clients, literal, Task
from records import HERE, PIDS, Source, file_hash, pretty, render, require, tabulate
from streams import read_all, VALID

N = 8
SCOPES = ("each","mean")
CONTRASTS = ("stated","posterior")
SIGNS = (-1,1)


def mean(x):
    data = tuple(x)
    return sum(data,F())/len(data)


def percent(x):
    return round(float(100*x),10) if x is not None else None


def inputs(src,client):
    logs = [src.obj(f"Inputs/Executions/{client.pid}-{j}.json")["calls"][2:] for j in BITS]
    require(len(logs[0])==N and literal(logs[0])==literal(logs[1]),"repeated execution")
    matches = []
    for expected,call in enumerate(logs[0],2):
        chosen,truth = call["selected"],call["explicit"]
        require(call["index"]==expected and len(chosen)==len(truth)==2 and
                literal(chosen)==literal(truth),"file or reference mismatch")
        matches.append(tuple(tuple(int(literal(a)!=literal(t)) for t in truth) for a in chosen))
    return tuple(matches)


def per_input(client,bank,losses,arm):
    """Average the two request losses of each valid action, keeping calls separate."""
    require(arm in ARMS and len(losses)==N,"scope")
    totals = [0]*N
    correctly = reversed_ = same = count = 0
    orders = BITS if arm=="posterior" else (-1,)
    rates = (-1,) if arm=="hidden" else (1,9)
    obs = (2,) if client.ambiguous else BITS
    for profile,flip,menu,o,order in product(PROFILES,BITS,BITS,obs,orders):
        pair = []
        for rate in rates:
            task = Task(client.pid,arm,flip,menu,o,rate,order)
            reply = bank["main",profile].get(task)
            require(reply and reply.task==task and reply.state==VALID and
                    type(reply.choice) is int and reply.choice in BITS,"requires complete valid decisions")
            a = reply.choice
            pair.append(a)
            weights = (5,5) if rate==-1 or o==2 else tuple(rate if t==o else 10-rate for t in BITS)
            for i,table in enumerate(losses):
                totals[i] += weights[0]*table[a][0]+weights[1]*table[a][1]
            count += 1
        if len(pair)==2 and o!=2:
            if pair[0]==pair[1]:
                same += 1
            elif pair[1]==o:
                correctly += 1
            else:
                reversed_ += 1
    pairs = correctly+reversed_+same
    require(pairs==(0 if arm=="hidden" or client.ambiguous else 24*len(orders)),"paired grid")
    coef = F(2*(correctly-reversed_),5*pairs) if pairs else F()
    risks = tuple(F(v,10*count) for v in totals)
    require(risks==tuple((F(1,2)-coef)*changed for changed in client.mask),"signed pair identity")
    return risks,dict(tasks=count,correct=correctly,reverse=reversed_,same=same,coefficient=coef)


def contributions(src,panel,bank):
    with (HERE/"results/projects.csv").open(encoding="utf8",newline="") as f:
        table = list(csv.DictReader(f))
    require(tuple(r["project"] for r in table)==PIDS,"project order")
    out,stats = [],[]
    contrasts = {k:[] for k in CONTRASTS}
    for r in table:
        pid = r["project"]
        client = panel[pid]
        losses = inputs(src,client)
        risks = {}
        for arm in ARMS:
            risks[arm],counts = per_input(client,bank,losses,arm)
            require(percent(mean(risks[arm]))==float(r["panel_"+arm+"_pct"]),"project risk "+pid)
            stats.append(dict(project=pid,arm=arm,shared=int(client.ambiguous),different=sum(client.mask),
                              **counts,mean_loss=mean(risks[arm])))
        for k in CONTRASTS:
            contrasts[k].append(tuple(a-b for a,b in zip(risks["hidden"],risks[k],strict=True)))
        require(mean(contrasts["stated"][-1])==F(r["panel_delta_exact"]),"project contrast "+pid)
        for i,d in enumerate(client.mask):
            out.append(dict(project=pid,execution_index=i+2,different=d,
                            **{k:risks[k][i] for k in ARMS},
                            **{"hidden_minus_"+k:contrasts[k][-1][i] for k in CONTRASTS}))
    return out,stats,contrasts


def space(n):
    """Compositions of n units over n calls. TV in units equals the zero count."""
    for split in combinations(range(2*n-1),n-1):
        marks = (-1,*split,2*n-1)
        w = tuple(y-x-1 for x,y in zip(marks,marks[1:]))
        yield w.count(0),w


@lru_cache(maxsize=32)
def discrete(values):
    """Best total for each exact integer distance, including unused budgets later."""
    n = len(values)
    scale = lcm(*(v.denominator for v in values))
    integers = tuple(int(v*scale) for v in values)
    maxima = [None]*n
    rows = 0
    for k,w in space(n):
        rows += 1
        s = sum(x*y for x,y in zip(integers,w,strict=True))
        if maxima[k] is None or s>maxima[k]:
            maxima[k] = s
    require(rows==comb(2*n-1,n-1) and all(v is not None for v in maxima),"incomplete enumeration")
    return tuple(F(x,n*scale) for x in maxima)


def dynamic(blocks):
    """Maximize the sum for all integer budgets allowing slack, without greedy moves."""
    best = (F(),)
    for options in blocks:
        next_ = [None]*(len(best)+len(options)-1)
        for (a,x),(b,y) in product(enumerate(best),enumerate(options)):
            if next_[a+b] is None or x+y>next_[a+b]:
                next_[a+b] = x+y
        best = next_
    for j in range(1,len(best)):
        best[j] = max(best[j],best[j-1])
    return tuple(v/len(blocks) for v in best)


def moves(values,scope):
    """One unit of transport costs 1/n within one project. Include flat segments."""
    m,n = len(values),len(values[0])
    require(scope in SCOPES and m>0 and n>1 and all(len(v)==n for v in values),"support")
    steps = []
    for j,v in enumerate(values):
        order = sorted(range(n),key=v.__getitem__)
        to = order[-1]
        steps.append(tuple((v[to]-v[i],j,i,to) for i in order[:-1]))
    if scope=="each":
        return tuple(zip(*steps,strict=True))
    ordered = sorted((x for block in steps for x in block),key=lambda x:-x[0])
    return tuple((x,) for x in ordered)


def envelope(values,scope,sign):
    """Return a piecewise linear endpoint and a list of attaining moves."""
    require(sign in SIGNS,"endpoint direction")
    m,n = len(values),len(values[0])
    signed = [tuple(sign*x for x in row) for row in values]
    steps = moves(signed,scope)
    out = [mean(map(mean,values))]
    for group in steps:
        out.append(out[-1]+sign*sum((x[0] for x in group),F())/(n*m))
    brute = [discrete(tuple(sorted(v))) for v in signed]
    check = (tuple(mean(max(b[:i+1]) for b in brute) for i in range(n))
             if scope=="each" else dynamic(brute))
    require(check==tuple(x*sign for x in out),"integer endpoint discrepancy")
    return tuple(out),steps


def zero(points):
    """First fractional step at which a continuous monotone endpoint reaches zero."""
    if points[0]==0:
        return F()
    for i,(left,right) in enumerate(zip(points,points[1:])):
        if left*right<=0:
            return i-F(left,right-left)
    return None


def dual(values,scope,sign,budget):
    """An upper bound on the signed result from the two outcome levels alone.

    If s is the span and p the initial mass below the best level, the increase
    cannot exceed s min(p,TV). A common multiplier prices the pooled budget.
    """
    require(sign in SIGNS and scope in SCOPES and budget>=0,"invalid constraint")
    terms = []
    for row in values:
        signed = tuple(sign*x for x in row)
        require(len(set(signed))<=2,"two outcome levels required for this certificate")
        high = max(signed)
        terms.append((high-min(signed),F(sum(x<high for x in signed),len(signed))))
    origin = sign*mean(map(mean,values))
    prices = {F()} | {s for s,_ in terms}
    if scope=="mean":
        gain = min(price*budget+mean(max(s-price,0)*p for s,p in terms) for price in prices)
    else:
        gain = mean(s*min(p,budget) for s,p in terms)
    return sign*(origin+gain)


def witness(values,steps,t):
    m,n = len(values),len(values[0])
    require(0<=t<=len(steps),"distance")
    weights = [[F(1,n)]*n for _ in values]
    for k,group in enumerate(steps):
        amount = min(F(1),max(F(),t-k))/n
        if not amount:
            break
        for gain,j,a,b in group:
            if gain>0:
                weights[j][a] -= amount
                weights[j][b] += amount
    score = []
    tv = []
    for w,v in zip(weights,values,strict=True):
        require(min(w)>=0 and sum(w)==1,"invalid weights")
        score.append(sum(x*p for x,p in zip(v,w,strict=True)))
        tv.append(sum(abs(x-F(1,n)) for x in w)/2)
    return weights,score,tv


def omit(values,sign):
    """Pick one call to omit separately in each project. All other weights equal."""
    scores = []
    for v in values:
        j = min(range(len(v)),key=lambda k:sign*v[k])
        scores.append(F(sum(v)-v[j],len(v)-1))
    return mean(scores)


def diagnostic(arm,values):
    m,n = len(values),len(values[0])
    sets,certs,cuts = [],[],[]
    for scope in SCOPES:
        per = 1 if scope=="each" else m
        bounds = {s:envelope(values,scope,s) for s in SIGNS}
        for i in range(n):
            a,b = [bounds[s][0][i*per] for s in SIGNS]
            require(a<=b,"inverted endpoints")
            sets.append(dict(arm=arm,scope=scope,budget=F(i,n),min_exact=a,max_exact=b,
                             min_pp=percent(a),max_pp=percent(b)))
        origin = bounds[1][0][0]
        direction = -1 if origin>0 else 1
        cut = zero(bounds[direction][0])
        cuts.append(dict(arm=arm,scope=scope,origin=origin,origin_pp=percent(origin),
                         free_min_pp=sets[-1]["min_pp"],free_max_pp=sets[-1]["max_pp"],
                         zero_possible=int(cut is not None),zero_tv=None if cut is None else cut/(n*per),
                         zero_tv_pct=None if cut is None else percent(cut/(n*per)),
                         omit_min=omit(values,-1),omit_max=omit(values,1),
                         omit_min_pp=percent(omit(values,-1)),omit_max_pp=percent(omit(values,1))))
        for s,(points,steps) in bounds.items():
            checks = [("grid",F(i*per),points[i*per]) for i in range(n)]
            if cut is not None and s==direction:
                checks.append(("zero",cut,F()))
            for label,t,target in checks:
                w,scores,distances = witness(values,steps,t)
                bound = t/(n*per)
                used = max(distances) if scope=="each" else mean(distances)
                require(mean(scores)==target and used<=bound and (label!="zero" or used==bound),
                        "unattained bound or slack at first zero")
                require(dual(values,scope,s,bound)==target,"dual upper bound differs from witness")
                for j in range(m):
                    certs.append(dict(arm=arm,scope=scope,endpoint="low" if s<0 else "high",kind=label,
                                      bound=bound,project=PIDS[j],tv=distances[j],effect=scores[j],
                                      **{f"w{i+2}":x for i,x in enumerate(w[j])}))
    return sets,certs,cuts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    opt = parser.parse_args()
    with Source() as src:
        panel = clients(src)
        bank,_,_ = read_all(src,panel)
        rows,stats,contrasts = contributions(src,panel,bank)
    out = {"mix_calls":rows,"mix_blocks":stats,"mix_bounds":[],"mix_witnesses":[],"mix_zero":[]}
    for arm,data in contrasts.items():
        for k,x in zip(("mix_bounds","mix_witnesses","mix_zero"),diagnostic(arm,data),strict=True):
            out[k].extend(x)
    for k,lines in out.items():
        render(HERE/"results"/(k+".csv"),tabulate(lines),opt.write)
    summary = dict(plan_sha256=file_hash(HERE/"INPUT_MIX_PLAN.md"),projects=len(panel),cases=len(rows),
                   compositions=comb(2*N-1,N-1),arms=list(contrasts),certificates=len(out["mix_witnesses"])//len(panel))
    render(HERE/"results/mix.json",pretty(summary),opt.write)
    print(summary)
    for item in out["mix_zero"]:
        print(item)


if __name__ == "__main__":
    main()
