"""Post hoc ceiling on strengthening one check using archived argument pairs.

No collection, execution of library code, or new test oracle. A question about
a distinguishing argument would need a separate, reliable answer. The original
request distribution lets us vary that assumption, not observe its validity.
"""
import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import product
import json
from math import comb
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper/xq6eu_tse"
sys.path[:0] = [str(ROOT/"reproduction"), str(PAPER)]
try:
    from xq6eu_release_calls import evidence
    from cap import measurements, pins, verify_batches, project_counts
    from design import PROFILES, ARMS, clients, grid
    from records import PIDS, Source
    from streams import read_all
finally:
    del sys.path[:2]

BUDGETS = (1, 2, 4, 8, None)
RULES = ("none", "first", "ordered", "random1", "random2", "random4", "random8",
         "random_all", "calibration", "setting")
ERRORS = tuple(map(Q,("0","1/10","1/4","1/2","1")))
SCOPES = ("all","import")
STRATEGIES = (*ARMS,"modal")


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def divide(a,b):
    return Q(a,b) if b else None


def chance(n,d,budget):
    """Probability of discovery, expected inspected pairs. Stop at the first difference."""
    need(type(n) is type(d) is int and 0 <= d <= n, "infeasible pool")
    need(budget is None or (type(budget) is int and budget >= 0), "invalid budget")
    k = n if budget is None else min(budget,n)
    # P(no success in j draws) = C(n-d,j) / C(n,j).
    def miss(j):
        return Q(comb(n-d,j),comb(n,j))
    return 1-miss(k),sum((miss(j) for j in range(k)),Q())


@dataclass(frozen=True)
class Pool:
    keys: tuple
    flags: tuple

    def __post_init__(self):
        need(tuple(sorted(set(self.keys))) == self.keys and len(self.keys) == len(self.flags)
             and all(type(x) is bool for x in self.flags), "duplicate, unordered or untyped probes")

    @property
    def n(self):
        return len(self.keys)

    @property
    def d(self):
        return sum(self.flags)

    @property
    def first(self):
        return self.flags.index(True)+1 if self.d else None

    def policies(self, unresolved, calibration):
        # Only search when the original check does not separate the files.
        result = {k:(Q(0),Q(0)) for k in RULES}
        if unresolved:
            result["first"] = (Q(bool(self.d and self.first == 1)),Q(bool(self.n)))
            result["ordered"] = (Q(bool(self.d)),Q(self.first or self.n))
            for k,capacity in zip(RULES[3:8],BUDGETS,strict=True):
                result[k] = chance(self.n,self.d,capacity)
            result["calibration"] = (Q(calibration),Q(0))
            result["setting"] = (Q(1),Q(0))
        return result


def pools(items,scope):
    """One question can be chosen from paired returns alone, before looking at a decision."""
    need(scope in SCOPES,"scope")
    accepted = {pid:{} for pid in PIDS}
    counts = Counter()
    seen = set()
    for row in items:
        pid,h = row["project"],row["input_sha256"]
        need((pid,h) not in seen and pid in accepted and row["measured"] == 1, "unverified input")
        seen.add((pid,h))
        if scope == "import" and not row["imported"]:
            continue
        kind = row["result"]
        counts[kind] += 1
        if kind in ("same_return","distinct_returns"):
            need(row["supported"] and row["different"] == (kind == "distinct_returns"), "types")
            accepted[pid][h] = bool(row["different"])
        else:
            need(kind in ("same_exception","distinct_exceptions","one_exception"), "missing outcome")
    return {p:Pool(tuple(sorted(m)),tuple(m[k] for k in sorted(m))) for p,m in accepted.items()},counts


@dataclass(frozen=True)
class Start:
    pass_mass: Q
    wrong_pass: Q
    distance: Q
    both: bool
    informative_calibration: bool

    def __post_init__(self):
        need(all(type(x) is Q for x in (self.pass_mass,self.wrong_pass,self.distance))
             and 0 <= self.wrong_pass <= self.pass_mass <= 1 and 0 <= self.distance <= 1,
             "invalid mass")
        need(self.pass_mass == 1 if self.both else self.wrong_pass == 0,
             "pass and request relation")


def start(c, decisions, strategy):
    # Use marginal hidden truth weights, conditioning on the observation when visible.
    need(strategy in STRATEGIES, "unknown selection")
    arm = "posterior" if strategy == "modal" else strategy
    tasks = [t for t in grid(c.pid,c.ambiguous) if t.arm == arm]
    passed = wrong = 0
    for t in tasks:
        reply = decisions[t]
        need(reply.state == "valid" and type(reply.choice) is int and reply.choice in (0,1),
             "nonselection or missing response")
        p = t.p0()
        a = int(p < 5) if strategy == "modal" else reply.choice
        miss = 10-p if a == 0 else p
        passed += 10 if c.both else 10-miss
        wrong += miss if c.both else 0
    return Start(Q(passed,10*len(tasks)),Q(wrong,10*len(tasks)),Q(sum(c.mask),8),
                 c.both,not c.ambiguous)


def archive():
    with Source() as data:
        panel = clients(data)
        raw = evidence("upstream")
        _, core = measurements(data,pins(data),panel,raw)
        extra = verify_batches(data,panel,raw,evidence("cap"))
        need([r["project"] for r in project_counts(raw,core,extra)] == list(PIDS), "census")
        bank,_,_ = read_all(data,panel)
    groups = {scope:pools(core+extra,scope) for scope in SCOPES}
    initial = {(pid,m,a):start(panel[pid],bank["main",m],a)
               for pid,m,a in product(PIDS,PROFILES,STRATEGIES)}
    return groups,initial


def account(s, find, work, error):
    """Mass per start, counting every initial rejection and no automatic repair."""
    need(all(0 <= v <= 1 for v in (find,error)) and work >= 0 and
         (s.both or (find == 0 and work == 0)), "inadmissible question")
    w = s.wrong_pass
    base = s.pass_mass
    exposed = find*w
    removed = (1-error)*exposed
    right = error*find*(base-w)
    remaining = w-removed
    reach = s.distance
    any_difference = int(reach > 0)
    keep = base-removed-right
    need(0 <= remaining <= keep <= base and removed+right <= find*base, "flow")
    return dict(work=work, passed=base, wrong=w, before_false=w*any_difference,
                before_call=w*reach, ask=find*base, exposed=exposed, rejected_wrong=removed,
                rejected_right=right, accepted=keep, missed=remaining,
                after_false=remaining*any_difference, after_call=remaining*reach,
                extra_rejections=removed*(1-any_difference), reach=find*base*reach,
                exposed_call=exposed*reach,
                # Separate counterfactual: follow every answer, no extra rejection.
                switched_call=(w-exposed+error*find*base)*reach)


def combine(rows):
    rows = list(rows)
    need(rows and all(row.keys() == rows[0].keys() for row in rows), "empty or incomplete")
    return {k:sum((x[k] for x in rows),Q())/len(rows) for k in rows[0]}


def assess(totals):
    r = totals
    boundary = divide(r["exposed_call"],r["reach"])
    return dict(totals,conditional_false=divide(r["after_false"],r["accepted"]),
                conditional_call=divide(r["after_call"],r["accepted"]),
                removed_false_share=divide(r["before_false"]-r["after_false"],r["before_false"]),
                removed_call_share=divide(r["before_call"]-r["after_call"],r["before_call"]),
                required_accuracy=None if boundary is None else 1-boundary)


def evaluate(initial,group,strategy,rule,error,models=PROFILES,projects=PIDS):
    def one(pid,m):
        s = initial[pid,m,strategy]
        f,w = group[pid].policies(s.both,s.informative_calibration)[rule]
        return account(s,f,w,error)
    return assess(combine(one(p,m) for p,m in product(projects,models)))


def details(group,initial):
    for pid,pool in group.items():
        by_arm = {a: [initial[pid,m,a] for m in PROFILES] for a in STRATEGIES}
        s = by_arm["hidden"][0]
        route = ("resolved" if not s.both else
                 "empty" if not pool.n else "equal" if not pool.d else "question")
        row = dict(project=pid,route=route,usable=pool.n,differing=pool.d,
                   index=pool.first,probe_sha256=pool.keys[pool.first-1] if pool.d else None,
                   calibration=s.informative_calibration,distance=s.distance)
        for arm,cells in by_arm.items():
            row[arm+"_wrong_pass"] = sum(c.wrong_pass for c in cells)/len(cells)
        yield row


def display(doc):
    return json.dumps(doc,ensure_ascii=False,allow_nan=False,
                      sort_keys=True,default=lambda x:str(x) if isinstance(x,Q) else vars(x))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope",choices=SCOPES,default="all")
    parser.add_argument("--arm",choices=STRATEGIES+("all",),default="posterior")
    parser.add_argument("--profile",choices=PROFILES+("panel",),default="panel")
    parser.add_argument("--error",type=Q,choices=ERRORS,default=Q())
    parser.add_argument("--projects",action="store_true",help="pool counts and equal-profile pass errors")
    args = parser.parse_args()
    groups,initial = archive()
    group,counts = groups[args.scope]
    rows = list(details(group,initial))
    summary = dict(scope=args.scope,receipts=counts,projects=Counter(r["route"] for r in rows),
                   basis="Post hoc. No observed user answers. Equal project weights.")
    if args.projects:
        need((args.profile,args.error,args.arm) == ("panel",Q(0),"posterior"),
             "--projects gives all arms by project, without profile or error filters")
        summary["inventory"] = rows
    else:
        models = PROFILES if args.profile == "panel" else (args.profile,)
        arms = STRATEGIES if args.arm == "all" else (args.arm,)
        summary.update(answer_error=args.error,profiles=models)
        summary["policies"] = {
            arm:{rule:evaluate(initial,group,arm,rule,args.error,models)
                 for rule in RULES} for arm in arms}
    print(display(summary))


if __name__ == "__main__":
    main()
