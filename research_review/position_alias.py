"""SYNTHETIC DATA only. Offline stress test of the schedule in the A-KG draft.

No case, seed, input or study selector. No simulated result enters the OSF kit.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json
from math import comb
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE/"v2"), str(HERE.parent/"author_review/github/no_experts")]
import independent
import synthetic as fake

TAG = "SYNTHETIC DATA"
# Each tuple gives early/late answers when the first letter is A, then B.
# +1 picks the first displayed file, -1 the second, 0 an invalid answer.
ALTERNATING = (1, -1, 1, -1)
STATIONARY = (1, 1, 1, 1)
EXAMPLES = ((1,0,0),(5,0,0),(10,0,0),(5,0,5),(15,0,15),(30,0,0),(15,15,0))


def require(condition, why):
    if not condition:
        raise ValueError(why)


def assignment_counts(plus, minus, equal):
    """Count balanced allocations of polarity 0 to distinct synthetic repositories.

    Keys are signed sums in repository units for the alternating response rule.
    Plus means only the merged file passes. Minus means only the previous passes.
    """
    sizes = plus, minus, equal
    require(all(type(x) is int and x >= 0 for x in sizes) and sum(sizes) <= 30, "counts")
    n = sum(sizes)
    if not n:
        return {}  # No estimand.
    m = (n+1)//2
    counts = Counter()
    for x,y in product(range(plus+1),range(minus+1)):
        z = m-x-y
        if 0 <= z <= equal:
            signed = 2*(x-y) - plus + minus
            counts[signed] += comb(plus,x)*comb(minus,y)*comb(equal,z)
    require(sum(counts.values())==comb(n,m), "partition")
    return dict(sorted(counts.items()))


def summary(sizes):
    counts = assignment_counts(*sizes)
    if not counts:
        return None
    total,n = sum(counts.values()),sum(sizes)
    cells = [(F(100*k,n),v) for k,v in counts.items()]
    mean = sum(x*v for x,v in cells)/total
    variance = sum((x-mean)**2*v for x,v in cells)/total
    return dict(merged_only=sizes[0], previous_only=sizes[1], tied=sizes[2],
                allocations=total, minimum_pp=str(cells[0][0]), maximum_pp=str(cells[-1][0]),
                mean_pp=str(mean), variance_pp2=str(variance),
                zero=counts.get(0,0), magnitude_ge_10pp=sum(v for x,v in cells if abs(x)>=10))


def sensitivity(rule):
    require(type(rule) is tuple and len(rule)==4 and
            all(type(x) is int and x in (-1,0,1) for x in rule), "four actions")
    return F(rule[0]-rule[1]+rule[2]-rule[3],4)


def answer(rule, first_letter, early):
    """No access to the arm, code, issue, physical file or verdict."""
    require(first_letter in ("A","B") and type(early) is bool, "position")
    x = rule[2*int(first_letter=="B")+int(not early)]
    if x==0:
        return "invalid"
    return json.dumps(first_letter if x==1 else {"A":"B","B":"A"}[first_letter])


def fixture(rule):
    """Use only the existing fabricated 30-task fixtures and the draft's own two reducers."""
    require(fake.TAG==TAG and fake.l.SYNTH==TAG, "synthetic domain")
    sensitivity(rule)
    inputs = fake.catalog(30,"mixed")
    locks,cases,bind,tests = inputs
    rows = fake.fixture("mixed",full_size=True)
    require(len(bind)==len(tests)==240 and len(rows)==480, "fixture roster")
    for i,uid in enumerate(bind):
        code,arm,bits = uid.split(".")
        require(rows[i]["uid"]==uid and rows[i]["kind"]=="answer"
                and rows[i]["state"]=="completed", "synthetic request order")
        first = fake.p.positions(bits)[0][0]
        rows[i]["content"] = answer(rule,first,i%2==0)
    scenario = "position-audit-" + "".join({1:"F",-1:"S",0:"I"}[x] for x in rule)
    study = fake.l.binding(TAG,scenario,*inputs)
    data,root = fake.l.pack(TAG,study,scenario,rows)
    seal = fake.frame.digest([TAG,study,scenario,len(rows),root])
    result = fake.l.replay(data,*inputs,domain=TAG,study=study,scenario=scenario,seal=seal)
    other = independent.reconstruct(locks,cases,rows,bind=bind)
    require(other["panel"]==result["panel"]["gain"], "independent panel")
    for code,limits in other["tasks"].items():
        require(limits==result["tasks"][code]["gain"], "independent task")
    return result


def fixture_row(rule):
    result = fixture(rule)
    totals = result["primary"]["counts"]["matched"]
    lo,hi = result["panel"]["gain"]
    require(lo==hi, "complete fixture")
    return dict(rule=rule, coefficient=str(sensitivity(rule)), gain_pp=str(100*lo),
                constant_in_both=result["patterns"]["constant"]["constant"],
                distinct_repositories=len(result["tasks"]),
                old_check_missed=result["diagnostics"]["switches"]["help"]+
                                 result["diagnostics"]["switches"]["harm"],
                **{k:totals[k] for k in ("planned","switch","switch_help","switch_harm",
                                         "invalid_involved","unknown_decision")})


if __name__ == "__main__":
    print(json.dumps(dict(domain=TAG, scope="offline design sensitivity only",
                          schedules=[fixture_row(r) for r in (STATIONARY,ALTERNATING)],
                          hypothetical=[summary(s) for s in EXAMPLES]),indent=2))
