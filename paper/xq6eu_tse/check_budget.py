"""Verify the capacity comparison by counting latent paths through S8.

Only use the archive reader from the independent display check. Do not
import the scoring, policy, design or triage implementations.
"""
from collections import Counter
import csv
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_display import ALL, NAMES, evidence

FOLDER = Path(__file__).resolve().parent / "results"
VARS = ("passed", "second", "referred", "accepted", "silent", "mismatch")
RULES = ("probability", "uniform", "disagree")
FIXED = ("0", "1/8", "1/4", "1/2", "1", "matched")
SETTINGS = tuple(product(FIXED,RULES)) + (("threshold","below_half"),("replace","modal"))
PATHS = 320


def ensure(valid,why):
    if not valid:
        raise ValueError(why)


def population(pid,out,lane):
    """Each element is an equally likely latent path. The score code sees no file probabilities."""
    valid = []
    seen = Counter()
    selections = {}
    for t,rate,ticket in product((0,1),(1,9),range(10)):
        calibration = out[0][t if ticket < rate else 1-t]
        obs = 2 if out[0][0] == out[0][1] else out[0].index(calibration)
        seen[rate,obs,t] += 1
        for flip,menu,order in product((0,1), repeat=3):
            def lookup(k):
                coordinate = pid,"posterior",flip,menu,obs,rate,k,-1
                ensure(coordinate in lane, "missing archive position")
                file, n = lane[coordinate]
                ensure(type(file) is int and file in (0,1) and type(n) is int and n > 0,
                       "bad recorded file")
                ensure(selections.setdefault(n,coordinate) == coordinate, "repeated posterior position")
                return file
            action, other = lookup(order), lookup(1-order)
            valid.append((rate,obs,t,action,action != other))
    ensure(len(valid) == PATHS and len(selections) == (16 if out[0][0] == out[0][1] else 32),
           "latent path inventory")
    actual, modal = Counter(), Counter()
    for rate,obs,t,a,switch in valid:
        # Infer the visible ranking from conditional world counts, independently
        # of the printed posterior formula and the test's distinguishing power.
        n0,n1 = (seen[rate,obs,i] for i in (0,1))
        tier = int((n0,n1)[a] < (n1,n0)[a]) - int((n0,n1)[a] > (n1,n0)[a])
        for action,bucket in ((a,actual),(int(n1>n0),modal)):
            if out[1][action] == out[1][t]:
                errors = sum(c[action] != c[t] for c in out[2:])
                bucket[tier,switch,errors] += 1
    return actual,modal


def solve(act,alternative,cap,rule):
    counts = alternative if rule == "modal" else act
    passed = sum(counts.values())
    paired = sum(v for (_,s,_),v in counts.items() if s)
    low = sum(v for (q,_,_),v in counts.items() if q > 0)
    if cap == "matched":
        drop = Q(paired)
    elif cap == "threshold":
        drop = Q(low)
    elif cap == "replace":
        drop = Q(0)
    else:
        drop = passed*Q(cap)
    # Compute the fraction retained at a score's rank interval by counting
    # elements above and tied. This does not use the primary tier allocator.
    def key(signature):
        q,s,_ = signature
        return int(s) if rule == "disagree" else q if rule in ("probability","below_half") else 0
    retained, silent, mismatch = Q(),Q(),Q()
    for sig,n in counts.items():
        rank = key(sig)
        ahead = sum(v for other,v in counts.items() if key(other) > rank)
        equal = sum(v for other,v in counts.items() if key(other) == rank)
        remaining = Q(min(equal,max(0,ahead+equal-drop)),equal)
        if cap == "matched" and rule == "disagree":
            ensure(remaining == 1-sig[1],"wrong disagreement flag")
        retained += n*remaining
        silent += n*remaining*(sig[2] != 0)
        mismatch += n*remaining*sig[2]/8
    ensure(retained == passed-drop,"capacity")
    extra = passed if rule == "disagree" and cap not in ("0","1") else 0
    return tuple(Q(v,PATHS) for v in (passed,extra,drop,retained,silent,mismatch))


def rows(name,fields,keys,folder):
    with (folder/(name+".csv")).open(encoding="utf8",newline="") as f:
        raw = csv.DictReader(f)
        ensure(raw.fieldnames == [*keys,*fields],"unexpected schema "+name)
        out = {}
        for r in raw:
            ensure(None not in r and None not in r.values(),"malformed "+name)
            k = tuple(r.pop(col) for col in keys)
            ensure(k not in out,"duplicate "+name)
            out[k] = r
    return out


def average(values):
    values = list(values)
    return tuple(sum(col)/len(values) for col in zip(*values,strict=True))


def percent(x):
    return str(round(float(x*100),10))


def verify(folder=FOLDER):
    calls, lanes = evidence()
    cube = {}
    for j,p in product(ALL,NAMES):
        act,alternative = population(j,calls[j],lanes["main",p])
        for cap,rule in SETTINGS:
            cube[j,p,cap,rule] = solve(act,alternative,cap,rule)
    strata_keys = ["passed","referred","accepted"]+[f"{r}_{k}" for r in
                    ("base","disagree","uniform","probability") for k in ("silent","mismatch")]
    summary_keys = [*VARS, *(k+"_pct" for k in VARS),
                    "silent_given_accept_pct","mismatch_given_accept_pct",
                    "resolved_referred_pct","lower","equal","higher"]
    summary = rows("review_budget",summary_keys,("profile","capacity","rule"),folder)
    strata = rows("review_strata",strata_keys,("profile","project"),folder)
    checked = 0
    for p in (*NAMES,"panel"):
        members = NAMES if p == "panel" else (p,)
        for j in ALL:
            def cell(cap,rule):
                return average(cube[j,member,cap,rule] for member in members)
            contrast = cell("matched","disagree")
            labels = (cell("0","uniform"),cell("matched","disagree"),
                      cell("matched","uniform"),cell("matched","probability"))
            expect = [contrast[0],contrast[2],contrast[3]]+[n for pair in labels for n in pair[4:]]
            ensure((p,j) in strata and list(strata.pop((p,j)).values()) == list(map(str,expect)),
                   "stratum "+p+"/"+j)
            checked += len(expect)
        for cap,rule in SETTINGS:
            vals = average(cube[j,m,cap,rule] for j,m in product(ALL,members))
            rates = [percent(x/vals[3]) if vals[3] else "" for x in vals[4:]]
            resolved = sum(cube[j,m,cap,rule][2] for j,m in product(ALL,members)
                           if calls[j][1][0] != calls[j][1][1])
            counts = ["","",""]
            if cap in FIXED:
                signs = Counter()
                for j in ALL:
                    s = sum(cube[j,m,cap,rule][5]-cube[j,m,cap,"disagree"][5] for m in members)
                    signs[(s>0)-(s<0)] += 1
                counts = [str(signs[d]) for d in (-1,0,1)]
            expect = [*map(str,vals),*map(percent,vals),*rates,
                      percent(Q(resolved,len(ALL)*len(members))),*counts]
            k = p,cap,rule
            ensure(k in summary and list(summary.pop(k).values()) == expect,"summary "+str(k))
            checked += len(expect)
    ensure(not strata and not summary and len(cube) == 1800,"budget inventory")
    return checked


if __name__ == "__main__":
    print("S8 finite enumeration verified",verify(),"report fields over 90 project-profile strata.")
