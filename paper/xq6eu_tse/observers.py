"""Sharp bounds when a caller can discard distinctions in recorded outcomes.

Post hoc, offline only. Nothing here estimates how often a real consumer uses
a contract. Every contrast keeps exactly the archived actions and intent law.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from design import PROFILES, clients
from estimands import mean, percent
from records import HERE, PIDS, Source, render, require, tabulate

OUT = HERE/"results"
NAMES = ("panel", *PROFILES)
ARMS = ("hidden", "stated", "posterior", "high", "low")
COMPARISONS = (("hidden","stated"), ("stated","posterior"), ("hidden","posterior"),
               ("stated","high"), ("stated","low"), ("low","high"))
DOCS = ("P03","P04","P05","P07","P20")
FIXED = ("P11","P19","P21")
SCALE = 960  # two order draws, 160 noise/layout/intent tickets and three profiles
SLOTS = 8


def rows(name):
    with (OUT/(name+".csv")).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def integer(value):
    exact = value*SCALE
    require(exact == int(exact), "unattainable mass")
    return int(exact)


def bits(flags):
    require(len(flags)==SLOTS and set(flags).issubset({0,1}), "binary call vector")
    return sum(bit << (SLOTS-1-i) for i,bit in enumerate(flags))


def output_possible(edges, keep):
    """One deterministic partition per project, shared by all inputs.

    Dropping a difference forces equality at the two endpoints. Take the
    equivalence closure of all forced equalities before testing kept edges.
    """
    require(type(keep) is int and 0 <= keep < 2**len(edges), "invalid mask")
    parent = {x:x for pair in edges for x in pair}
    def root(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    retained = []
    for k,(a,b) in enumerate(reversed(edges)):
        if keep & (1<<k):
            retained.append((a,b))
        else:
            parent[root(a)] = root(b)
    return all(root(a)!=root(b) for a,b in retained)


@dataclass(frozen=True)
class Support:
    typed: int
    output: tuple[int,...]
    input: tuple[int,...]

    def options(self, reader, floor):
        """One constructive example per attainable count suffices."""
        require(reader in ("output","input") and floor in (0,1), "reader or minimum")
        masks = self.output if reader=="output" else self.input
        result = {}
        for mask in masks:
            k = mask.bit_count()
            if k >= floor:
                result.setdefault(k,mask)
        require(result, "infeasible distinction floor")
        return tuple(sorted(result.items()))


def support(edges):
    full = bits([int(a!=b) for a,b in edges])
    possible = tuple(m for m in range(256) if (m|full)==full)
    output = tuple(m for m in possible if output_possible(edges,m))
    require({0,full}.issubset(output), "constant and identity observers")
    return Support(full,output,possible)


def read_masses(panel):
    d = {}
    for r in rows("sort_cells"):
        if r["scope"]!="main" or r["policy"] not in ARMS:
            continue
        pid = r["project"]
        k = (r["profile"],pid,r["policy"])
        require(k not in d and pid in panel,"duplicate or unknown project")
        mass = (F(r["wrong0"]), F(r["wrong1"]))
        require(all(0<=v<=F(1,2) for v in mass) and
                sum(mass)*sum(panel[pid].mask)/8 == F(r["loss"]), "joint intent mass")
        d[k] = tuple(map(integer,mass))
    require(set(d)==set(product(NAMES,PIDS,ARMS)), "incomplete joint mass")
    for p,a,t in product(PIDS,ARMS,(0,1)):
        require(3*d["panel",p,a][t] == sum(d[m,p,a][t] for m in PROFILES), "profile weight")
    return d


def read_contracts(panel, support_by_pid):
    """Masks are compared at the same fixed reader for both candidate files."""
    data = {}
    for name,ids,kind,index,typed,fields in (
            ("reader_cases", DOCS,"role","input_index","wire_diff",("native_diff","ignore_key_order_diff")),
            ("consumer_inputs", FIXED,"source","execution_index","producer",("fixed0","fixed1"))):
        keyed = {}
        for r in rows(name):
            if r[kind]!="withheld":
                continue
            key = (r["project"],int(r[index]))
            require(key not in keyed, "duplicate recorded reader")
            keyed[key] = r
        require(set(keyed)==set(product(ids,range(2,10))),"incomplete recorded readers")
        for p in ids:
            def mask(field):
                return bits([int(keyed[p,i][field]) for i in range(2,10)])
            require(mask(typed)==support_by_pid[p].typed == bits(panel[p].mask), "reference mask")
            data[p] = tuple(map(mask,fields))
            require(all(m in support_by_pid[p].output for m in data[p]),
                    "recorded differences incompatible with a function of the record")
    return data


def inventories(panel, supports, contracts):
    for p in PIDS:
        s = supports[p]
        counts = [k for k,_ in s.options("output",0)]
        d = s.typed.bit_count()
        edges = [(a,b) for a,b in panel[p].tests if a!=b]
        document = p in DOCS
        fixed = p in FIXED
        def encoded(i):
            return f"{contracts[p][i]:08b}"
        yield dict(project=p,package=panel[p].name,typed=f"{s.typed:08b}",distinctions=d,
                   vertices=len({v for edge in edges for v in edge}),
                   unique_edges=len({frozenset(e) for e in edges}),
                   input_masks=len(s.input),output_masks=len(s.output),
                   retained_counts=" ".join(map(str,counts)),
                   absent_counts=" ".join(str(i) for i in range(d+1) if i not in counts),
                   native=encoded(0) if document else None,ignore_order=encoded(1) if document else None,
                   fixed0=encoded(0) if fixed else None,fixed1=encoded(1) if fixed else None,
                   feasible_hex=" ".join(f"{m:02x}" for m in s.output))


def slopes(masses,profile,left,right):
    return {p:tuple(a-b for a,b in zip(masses[profile,p,left],masses[profile,p,right],strict=True))
            for p in PIDS}


def directional(coefficients, supports, key):
    for p,(a,b) in coefficients.items():
        n = supports[p].typed.bit_count()
        # Each wrong mass is joint with the true request. The conditional
        # contrast doubles that joint mass because each request has prior 1/2.
        risk = F((a+b)*n,8*SCALE)
        yield dict(**key,project=p,distinguishing=n,joint0=F(a,SCALE),joint1=F(b,SCALE),
                   slope=F(a+b,SCALE),conditional0_pp=percent(F(a*n,4*SCALE)),
                   conditional1_pp=percent(F(b*n,4*SCALE)),typed=risk,typed_pp=percent(risk))


@dataclass(frozen=True)
class Item:
    pid: str
    request: str
    slope: int
    typed: int
    options: tuple[tuple[int,int],...]


def items(coefficients,supports,reader,condition,floor):
    require(condition in ("common","by_request"),"contract family")
    for pid,(a,b) in coefficients.items():
        s = supports[pid]
        opt = s.options(reader,floor)
        for t,c in ([("both",a+b)] if condition=="common" else [("0",a),("1",b)]):
            yield Item(pid,t,c,s.typed,opt)


def optimize(problem):
    """Cost is the number of typed distinctions suppressed.

    Store the minimum and maximum signed integer sums at each *exact* cost.
    The two packed integers retain one witness for every extremum. Keeping
    a single representative per possible count is exact under uniform inputs.
    """
    frontier = {0:(0,0,0,0)}
    for unit in problem:
        next_layer = {}
        for kept,mask in unit.options:
            delta = unit.slope*kept
            removed = unit.typed.bit_count()-kept
            for previous,(lo,hi,lo_code,hi_code) in frontier.items():
                cost = removed+previous
                lower,upper = lo+delta,hi+delta
                old = next_layer.get(cost)
                if old is None:
                    next_layer[cost] = (lower,upper,lo_code<<8|mask,hi_code<<8|mask)
                elif lower < old[0] or upper > old[1]:
                    next_layer[cost] = (min(old[0],lower),max(old[1],upper),
                                        lo_code<<8|mask if lower<old[0] else old[2],
                                        hi_code<<8|mask if upper>old[1] else old[3])
        frontier = next_layer
    return dict(sorted(frontier.items()))


def audit_code(problem,code,cost,target):
    require(0<=code<256**len(problem),"witness length")
    masks = code.to_bytes(len(problem),"big")
    value = dropped = 0
    vanished = defaultdict(list)
    for unit,m in zip(problem,masks,strict=True):
        require((m.bit_count(),m) in unit.options,"invalid witness")
        dropped += unit.typed.bit_count()-m.bit_count()
        value += m.bit_count()*unit.slope
        vanished[unit.pid].append(m==0)
    require((cost,target)==(dropped,value),"nonattainment")
    return masks.hex(),sum(all(b) for b in vanished.values()),sum(m==0 for m in masks)


def summarize(problem,frontier,key,n_projects):
    den = 8*n_projects*SCALE
    full = sum(x.typed.bit_count() for x in problem)
    base = sum(x.slope*x.typed.bit_count() for x in problem)
    require(frontier[0][:2]==(base,base),"identity reader omitted")
    direction = (base>0)-(base<0)
    lo,hi = min(v[0] for v in frontier.values()),max(v[1] for v in frontier.values())
    def first(index,predicate):
        return next((k for k,v in frontier.items() if predicate(v[index])),None)
    low = first(0,lambda x:x==lo)
    high = first(1,lambda x:x==hi)
    candidates = [("minimum",low,0),("maximum",high,1)]
    touch = cross = None
    if direction:
        side = int(direction<0)
        touch = first(side,lambda x:x*direction<=0)
        cross = first(side,lambda x:x*direction<0)
        candidates.extend([("reach_or_pass_zero",touch,side),("strict_reversal",cross,side)])
    witnesses = []
    for goal,cost,side in candidates:
        if cost is None:
            continue
        risk,code = frontier[cost][side],frontier[cost][side+2]
        mask,flat,empty = audit_code(problem,code,cost,risk)
        witnesses.append(dict(**key,goal=goal,removed=cost,contrast=F(risk,den),
                              pp=percent(F(risk,den)),flat_projects=flat,zero_slots=empty,
                              masks_hex=mask))
    nz = [u.slope for u in problem if u.typed]
    summary = dict(**key,projects=n_projects,slots=len(problem),distinctions=full,
                   negative=sum(x<0 for x in nz),positive=sum(x>0 for x in nz),
                   zero=nz.count(0),typed=F(base,den),minimum=F(lo,den),maximum=F(hi,den),
                   typed_pp=percent(F(base,den)),minimum_pp=percent(F(lo,den)),
                   maximum_pp=percent(F(hi,den)),possible_costs=len(frontier),
                   reach_or_pass_zero=touch,strict_reversal=cross)
    return summary,witnesses


def known_masks(supports,contracts):
    for ids,label in ((DOCS,"documents"),(FIXED,"receivers"),(DOCS+FIXED,"combined")):
        typed = {p:(supports[p].typed,)*2 for p in ids}
        yield label,"typed",typed
        if label=="receivers":
            yield label,"fixed",{p:contracts[p] for p in ids}
        else:
            for i,name in enumerate(("native","ignore_order")):
                yield label,name,{p:((contracts[p][i],)*2 if p in DOCS else contracts[p]) for p in ids}


def value(mass,mask):
    return sum(x*m.bit_count() for x,m in zip(mass,mask,strict=True))


def anchor_rows(masses,profile,supports,contracts,coeff,key):
    """Keep the measured masks, bound the rest without imputing a caller."""
    for subset,contract,masks in known_masks(supports,contracts):
        n = len(masks)
        remaining = [p for p in PIDS if p not in masks]
        def loss(arm):
            return F(sum(value(masses[profile,p,arm],m) for p,m in masks.items()),n*8*SCALE)
        a,b = loss(key["left"]),loss(key["right"])
        fixed = sum(value(coeff[p],m) for p,m in masks.items())
        require(F(fixed,n*8*SCALE)==a-b,"contract contrast")
        common,by_request = [],[]
        for p in remaining:
            k = supports[p].typed.bit_count()
            common.append(k*sum(coeff[p]))
            by_request.extend(k*x for x in coeff[p])
        def all_projects(x):
            return F(x+fixed,len(PIDS)*8*SCALE)
        typed = all_projects(sum(common))
        lo,hi = (all_projects(sum(op(x,0) for x in common)) for op in (min,max))
        tlo,thi = (all_projects(sum(op(x,0) for x in by_request)) for op in (min,max))
        require(tlo<=lo<=typed<=hi<=thi,"nested anchor regions")
        yield dict(**key,subset=subset,contract=contract,measured=n,unspecified=len(remaining),
                   distinctions0=sum(m[0].bit_count() for m in masks.values()),
                   distinctions1=sum(m[1].bit_count() for m in masks.values()),
                   risk_left=a,risk_right=b,delta=a-b,delta_pp=percent(a-b),
                   rest_typed=typed,rest_typed_pp=percent(typed),
                   rest_common_min=lo,rest_common_max=hi,rest_by_request_min=tlo,rest_by_request_max=thi,
                   rest_common_min_pp=percent(lo),rest_common_max_pp=percent(hi),
                   rest_by_request_min_pp=percent(tlo),rest_by_request_max_pp=percent(thi))


def compute(panel):
    masses = read_masses(panel)
    supports = {p:support(panel[p].tests) for p in PIDS}
    recorded = read_contracts(panel,supports)
    out = dict(observer_masks=list(inventories(panel,supports,recorded)),
               observer_slopes=[],observer_bounds=[],observer_witnesses=[],observer_frontier=[],
               observer_anchors=[])
    for a,b in COMPARISONS:
        for profile in NAMES:
            key = dict(left=a,right=b,profile=profile)
            coeff = slopes(masses,profile,a,b)
            direct = list(directional(coeff,supports,key))
            out["observer_slopes"].extend(direct)
            out["observer_anchors"].extend(anchor_rows(masses,profile,supports,recorded,coeff,key))
            for reader,condition,floor in product(("input","output"),("common","by_request"),range(2)):
                frame = dict(**key,reader=reader,condition=condition,floor=floor)
                options = list(items(coeff,supports,reader,condition,floor))
                curve = optimize(options)
                summary,codes = summarize(options,curve,frame,len(PIDS))
                require(summary["typed"]==mean(row["typed"] for row in direct),"comparison not anchored")
                out["observer_bounds"].append(summary)
                out["observer_witnesses"].extend(codes)
                if profile=="panel":
                    den = 8*len(PIDS)*SCALE
                    for i,(lo,hi,_,_) in curve.items():
                        out["observer_frontier"].append(dict(**frame,removed=i,lower=F(lo,den),
                                                             upper=F(hi,den)))
    return out


def reconcile(out):
    original = {(r["profile"],r["method"]):r for r in rows("endpoints")}
    risks = {(r["arm"],r["endpoint"]):r for r in rows("consumer_risks") if r["source"]=="withheld"}
    saved = {(r["profile"],r["policy"]):F(r["loss"]) for r in rows("sort_risks") if r["scope"]=="main"}
    for r in out["observer_bounds"]:
        a,b,p = (r[k] for k in ("left","right","profile"))
        require(r["typed"]==saved[p,a]-saved[p,b],"typed contrast")
        if (a,b)==("hidden","stated"):
            require(F(original[p,"all_inputs"]["exact"])==r["typed"],"H1 contrast")
    for r in out["observer_anchors"]:
        a,b,p,contract = (r[k] for k in ("left","right","profile","contract"))
        if r["subset"]=="documents" and (a,b)==("hidden","stated"):
            key = {"native":"parsed_native","ignore_order":"parsed_ignore_order",
                   "typed":"same_five_serialized"}[contract]
            require(F(original[p,key]["exact"])==r["delta"],"document endpoints")
        if r["subset"]=="receivers" and p=="panel":
            for side in ("left","right"):
                arm = r[side]
                if arm not in ("hidden","stated","posterior"):
                    continue
                key = "producer" if contract=="typed" else "fixed"
                require(F(risks[arm,key]["loss"])==r["risk_"+side],"fixed receiver endpoint")
        if contract=="typed":
            require(r["rest_typed"]==saved[p,a]-saved[p,b],"full recovery")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    with Source() as source:
        out = compute(clients(source))
    reconcile(out)
    for name,data in out.items():
        render(OUT/(name+".csv"),tabulate(data),args.write)
    print("Verified sharp endpoints and attaining partitions on the existing records.")
    print({key:len(v) for key,v in out.items()})


if __name__=="__main__":
    main()
