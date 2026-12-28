"""Retrospective sharp bounds on releases after imperfect review of XQ6EU choices.

No reviewer observations. Enumerate the original posterior worlds, audit automatic
acceptances, and vary an upper bound on weighted final error among referrals where
both files pass. All comparisons are joint per start unless divided by passed.
"""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import product
import json
from pathlib import Path
import sys


PAPER = Path(__file__).resolve().parents[1] / "paper" / "xq6eu_tse"
PROJECTS = tuple(f"P{i:02}" for i in range(1,31))
PROFILES = ("olmo","rnj","gemma")
CAPS = ("matched","1/4")
ES = tuple(map(Q, ("0","1/10","1/4","1/2","1")))
ENDPOINTS = ("mismatch","silent")
B = (0,1)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def paths(pid, outputs, lane):
    """Every start has equal weight within a stratum. Keys are for initial passes."""
    need(len(outputs) == 10 and all(len(x) == 2 for x in outputs), "two files on ten inputs")
    mass = Counter()
    for true, rate, ticket, flip, menu, order in product(B,(1,9),range(10),B,B,B):
        setting = true if ticket < rate else 1-true
        obs = 2 if outputs[0][0] == outputs[0][1] else setting
        both = outputs[1][0] == outputs[1][1]
        choices = tuple(lane[pid,"posterior",flip,menu,obs,rate,k,-1][0] for k in B)
        need(all(type(x) is int and x in B for x in choices),"posterior answer")
        pick = choices[order]
        if pick != true and not both:
            continue
        disagreement = int(choices[0] != choices[1])
        shown = 5 if obs == 2 else rate if pick == setting else 10-rate
        # A score is a routing input. Truth and the remaining calls are not.
        mass[disagreement, 10-shown, pick != true] += 1
    return mass


@dataclass(frozen=True)
class Cell:
    mass: Q
    both: bool
    wrong: bool
    distance: Q
    d: Q
    p: Q

    def __post_init__(self):
        need(type(self.mass) is Q and 0 < self.mass <= 1, "mass")
        need(type(self.both) is type(self.wrong) is bool and (self.both or not self.wrong),
             "pass is inconsistent")
        need(all(type(x) is Q and 0 <= x <= 1 for x in (self.distance,self.d,self.p)),
             "distance or routing")

    def price(self, endpoint):
        need(endpoint in ENDPOINTS, "endpoint")
        return self.distance if endpoint == "mismatch" else Q(self.distance != 0)


def route(mass, distance, both, cap):
    """Allocate a fixed-in-expectation number of passes within each stratum."""
    need(cap in CAPS and 0 < sum(mass.values()) <= 320 and
         all(type(n) is int and n > 0 and k[0] in B and k[1] in (1,5,9)
             for k,n in mass.items()), "initial passes")
    target = (Q(sum(n for k,n in mass.items() if k[0])) if cap == "matched"
              else sum(mass.values()) * Q(cap))

    def lottery(axis, key):
        ahead = sum(n for k,n in mass.items() if k[axis] > key[axis])
        equal = sum(n for k,n in mass.items() if k[axis] == key[axis])
        return min(Q(1), max(Q(0), (target-ahead)/equal))

    cells = [Cell(Q(n,320), both, k[2], distance, lottery(0,k), lottery(1,k))
             for k,n in mass.items()]
    need(all(sum(x.mass * getattr(x,r) for x in cells) == target/320 for r in ("d","p")),
         "unmatched work")
    return cells


def archive():
    sys.path.insert(0,str(PAPER))
    try:
        from check_display import evidence
    finally:
        sys.path.pop(0)
    outputs, lanes = evidence()
    need(set(outputs) == set(PROJECTS), "roster")
    blocks = {}
    for pid, model in product(PROJECTS, PROFILES):
        cases = outputs[pid]
        distance = Q(sum(a != b for a,b in cases[2:]),8)
        both = cases[1][0] == cases[1][1]
        need(not both or cases[0][0] != cases[0][1],
             "constant 0.9 confidence is specific to this unresolved subset")
        mass = paths(pid,cases,lanes["main",model])
        for cap in CAPS:
            blocks[cap,model,pid] = route(mass, distance, both, cap)
    return blocks


def pool(blocks, cap, projects=PROJECTS, models=PROFILES):
    combined = Counter()
    for model,pid in product(models,projects):
        for x in blocks[cap,model,pid]:
            combined[x.both,x.wrong,x.distance,x.d,x.p] += x.mass/(len(projects)*len(models))
    return tuple(Cell(m,*k) for k,m in combined.items())


def fixed(cells, endpoint):
    """The base retained loss equals all passed errors except the referred ones."""
    result = Counter(passed=Q(), baseline=Q(), d=Q(), p=Q(), referred=Q(), unresolved=Q())
    for x in cells:
        initial = x.mass * x.price(endpoint) * x.wrong
        result["passed"] += x.mass
        result["baseline"] += initial
        result["referred"] += x.mass*x.d
        result["unresolved"] += x.mass*x.d*x.both
        result["d"] += initial * (1-x.d)
        result["p"] += initial * (1-x.p)
    need(0 < result["passed"] <= 1 and
         all(sum(x.mass*x.p for x in cells if x.both or key=="referred") == result[key]
             for key in ("referred","unresolved")), "referral totals")
    return dict(result)


@dataclass(frozen=True)
class Segment:
    price: Q
    capacity: Q
    other: Q


def frontier(cells, endpoint, direction, common):
    """Maximize an error increment. Shared review cancels the common routing weight.

    Only positive coefficients can help. Where route a refers more often
    than b, saturating any such cell spends no more of b's budget than a's.
    """
    need(direction in ("d","p") and type(common) is bool, "frontier")
    groups = defaultdict(lambda: [Q(),Q()])
    for x in cells:
        if not x.both:
            continue
        a, b = (x.d,x.p) if direction=="d" else (x.p,x.d)
        if not common:
            b = Q()
        if a > b and x.price(endpoint):
            slope = (a-b)/a * x.price(endpoint)
            groups[slope][0] += x.mass*a
            groups[slope][1] += x.mass*b
    return tuple(Segment(price,*groups[price]) for price in sorted(groups,reverse=True))


def maximize(parts, budget):
    """Return attained loss increment, both budget uses, and shadow price.

    Check the primal construction against an independently minimized dual
    envelope for every requested bound. Fractions of tied groups are uniform.
    """
    need(type(budget) is Q and budget >= 0, "negative or approximate budget")
    remaining = budget
    gain = other = Q()
    for part in parts:
        need(0 <= part.other <= part.capacity and part.capacity > 0 and
             0 < part.price <= 1, "segment")
        take = min(remaining,part.capacity)
        gain += part.price*take
        other += part.other * take/part.capacity
        remaining -= take
    used = budget-remaining
    dual, price = min((l*budget+sum((max(Q(),p.price-l)*p.capacity for p in parts),Q()),l)
                      for l in (Q(),*(part.price for part in parts)))
    need(other <= used <= budget and gain == dual, "completion or dual mismatch")
    return gain, used, other, price


def crossover(parts, volume, margin):
    """Smallest error cap permitting equality. A tie need not allow reversal."""
    need(margin >= 0 and volume >= 0, "nonnegative initial margin")
    cap = Q()
    left = margin
    for seg in parts:
        amount = min(seg.capacity,left/seg.price)
        cap += amount
        left -= seg.price*amount
    extreme = maximize(parts,volume)[0]
    if left:
        need(extreme < margin, "missing crossover")
        return None,False
    need(cap <= volume and maximize(parts,cap)[0]==margin, "bad crossover")
    return cap/volume if volume else Q(), extreme>margin


def compare(cells, endpoint, reference, common):
    """Reference minus probability-first. Include separate D vs check comparisons."""
    f = fixed(cells,endpoint)
    need(reference in ("d-p","base-p","base-d") and
         (not common or reference=="d-p"), "comparison")
    a = reference[-1]
    margin = (f["d"] if reference=="d-p" else f["baseline"]) - f[a]
    down = frontier(cells,endpoint,a,common)
    up = frontier(cells,endpoint,"d",common) if reference=="d-p" else ()
    vol = f["unresolved"]
    tipping, reverses = crossover(down,vol,margin)
    rows = {}
    for e in ES:
        lower = margin-maximize(down,e*vol)[0]
        upper = margin+maximize(up,e*vol)[0]
        need(-f["passed"] <= lower <= upper <= f["passed"], "risk interval")
        rows[str(e)] = {"joint":[lower,upper],
                        "conditional":[lower/f["passed"],upper/f["passed"]]}
    return dict(initial=margin,tie=tipping,reverses=reverses,bounds=rows,
                subtract=[vars(seg) for seg in down],add=[vars(seg) for seg in up])


def score_rules(cells, endpoint, totals):
    """Extra diagnostic. Unresolved selections have displayed weight 0.1 or 0.9.

    Summing the joint losses of keeping and switching yields the cost
    of getting every exposed decision wrong. A modal substitution at
    review has 0.1 error, independently of which choice was referred.
    These are separate deterministic or fair strategies, without a cap.
    """
    mass = sum((x.mass*x.d*x.price(endpoint) for x in cells if x.both),Q())
    need(mass == sum(x.mass*x.p*x.price(endpoint) for x in cells if x.both),
         "different exposed mass")
    baseline = totals["baseline"]
    rows = {}
    for rule in ("keep","modal","fair","flip"):
        row = {}
        for arm in ("d","p"):
            initial = baseline-totals[arm]
            wrong = {"keep":initial, "modal":mass/10, "fair":mass/2, "flip":mass-initial}[rule]
            need(0 <= wrong <= mass,"wrong reviewed exposure")
            row[arm] = (totals[arm]+wrong)/totals["passed"]
        rows[rule] = row
    return rows


def summary(cells, endpoint):
    data = fixed(cells,endpoint)
    result = {**data,"risks":{}, "comparison":{}}
    result["score_rules_conditional"] = score_rules(cells,endpoint,data)
    comparison = result["comparison"]
    for arm in ("d","p"):
        comparison["base-"+arm] = compare(cells,endpoint,"base-"+arm,False)
        lo = data[arm]
        result["risks"][arm] = {}
        for e in ES:
            # Overall error conditional on the same original pass denominator.
            hi = data["baseline"]-comparison["base-"+arm]["bounds"][str(e)]["joint"][0]
            result["risks"][arm][str(e)] = dict(joint=[lo,hi],
                 conditional=[lo/data["passed"],hi/data["passed"]])
    for label,shared in (("specific",False),("common",True)):
        comparison[label] = compare(cells,endpoint,"d-p",shared)
    for e in ES:
        low,high = comparison["specific"]["bounds"][str(e)]["joint"]
        lo,hi = comparison["common"]["bounds"][str(e)]["joint"]
        need(low<=lo<=hi<=high,"shared rule cannot widen range")
    return result


def match_paper(blocks, panel):
    with (PAPER/"results/review_strata.csv").open(encoding="utf8",newline="") as f:
        rows = list(csv.DictReader(f))
    need(len(rows)==120 and {(r["profile"],r["project"]) for r in rows} ==
         set(product((*PROFILES,"panel"),PROJECTS)), "strata count")
    for r in rows:
        models = PROFILES if r["profile"]=="panel" else (r["profile"],)
        cells = pool(blocks,"matched",(r["project"],),models)
        for endpoint in ENDPOINTS:
            s = fixed(cells,endpoint)
            for k in ("passed","referred"):
                need(Q(r[k]) == s[k], "stratum volume")
            for stem,col in (("base","baseline"),("probability","p"),("disagree","d")):
                need(Q(r[stem+"_"+endpoint]) == s[col], "stratum loss")
    with (PAPER/"results/review_budget.csv").open(encoding="utf8",newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["profile"] == "panel"]
    records = {(r["capacity"],r["rule"]):r for r in rows}
    need(len(records) == len(rows), "duplicate summary")
    for cap,endpoint in product(CAPS,ENDPOINTS):
        s = panel[cap][endpoint]
        for k in ("passed","referred"):
            need(all(s[k] == Q(records[cap,rule][k]) for rule in ("disagree","probability")),
                 "panel volume")
        need(s["baseline"] == Q(records["0","uniform"][endpoint]) and
             s["d"] == Q(records[cap,"disagree"][endpoint]) and
             s["p"] == Q(records[cap,"probability"][endpoint]),"panel loss")


def compute():
    blocks = archive()
    results = {cap:{ep:summary(pool(blocks,cap),ep) for ep in ENDPOINTS} for cap in CAPS}
    match_paper(blocks,results)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json",action="store_true",help="exact bounds and linear segments")
    args = parser.parse_args()
    results = compute()
    if args.json:
        print(json.dumps({"scope":"post hoc bounds, no reviews observed","panel":results},
                         sort_keys=True,default=str))
        return
    for cap,endpoint in product(CAPS,ENDPOINTS):
        row = results[cap][endpoint]
        print(cap,endpoint,"initial pass",row["passed"],"reviews",row["referred"],
              "both-pass reviews",row["unresolved"])
        for rule,risks in row["score_rules_conditional"].items():
            print(" ",rule,"post-pass risk % (D, P)",
                  *(f"{100*float(risks[k]):.5f}" for k in ("d","p")))
        for label,item in row["comparison"].items():
            print(" ",label,"first tie",item["tie"],"reversal possible",item["reverses"])
            for e,out in item["bounds"].items():
                print("   error cap",e,"conditional difference in pp",
                      *(f"{100*float(y):.5f}" for y in out["conditional"]))


if __name__ == "__main__":
    main()
