"""Conditional countermodels for the 160 Python confirmation answers per profile."""
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import argparse
import json

from .law import binomial, grouped
from ..mailbox_control.prices import records
from ..record import ROOT, check, create


HERE = Path(__file__).parent


def make_case(row):
    uid,s,p = row["context"]
    collision,damage,miss = row["outcomes"]
    floor = int(not row["offered"])
    hits = 2-damage-miss
    check(0<=floor<=hits<=2 and (not floor or hits==1),"tool availability")
    return dict(uid=uid,start=s,producer=p,hit=hits,same=collision,floor=floor,
                weight=hits+collision-floor)


def witness(rows,total,excess):
    """Vary only supported pairs with both correct One decisions and a tied Edit."""
    names = [f"{r['uid']}/{r['start']}/{r['producer']}" for r in rows if r["weight"]==3]
    lose = F(excess,3*len(names))
    check(0<lose<1,"invalid alternative mixture")
    tool = total-2*len(names)*lose
    best = total-excess+len(names)*lose
    check(tool==best,"different mean performance")
    return dict(contexts=names,alternative=str(lose),mass=str((1-lose)**len(names)),
                each_mean=str(tool))


def summarize(rows,owners):
    totals = {key:sum(r[key] for r in rows) for key in ("hit","same","floor","weight")}
    n = 2*len(rows)
    ceiling = n-totals["same"]
    gap = totals["hit"]-ceiling
    room = n-totals["floor"]
    check(n==80 and room==70 and gap==totals["weight"]-room>0,"confirmed totals")
    groups = {}
    for label in ("joint","owner","project","context"):
        buckets = Counter()
        for i,r in enumerate(rows):
            u = r["uid"]
            name = dict(joint=0,owner=owners[u],project=u,context=i)[label]
            buckets[name] += r["weight"]
        groups[label] = grouped(list(buckets.values()),room)
    groups["separate"] = grouped([1]*totals["weight"],room)
    example = witness(rows,totals["hit"],gap)
    check(example["mass"]==groups["context"]["mass"],"witness misses optimum")
    eligible = n-2*totals["floor"]
    a = F(ceiling-totals["floor"],eligible)
    tail = binomial(eligible,a,totals["hit"]-totals["floor"])
    check(a*eligible+totals["floor"]==ceiling and tail>F(1,20),"independent decisions")
    return dict(summary=dict(**totals,orders=n,decoder=ceiling,gap=gap),partitions=groups,
                context_witness=example,independent_actions=dict(
                    trials=eligible,success=str(a),target=totals["hit"]-totals["floor"],tail=str(tail)))


def analyze():
    from .law import joint
    source = json.loads((ROOT/"mechanical/controls.json").read_bytes())
    controls = {(x["uid"],x["start"]):x for x in source["rows"]}
    earlier = json.loads((ROOT/"mailbox_control/results.json").read_bytes())
    reports,records_by = {},{}
    for k in "tg":
        z = earlier[k]["confirmed"]
        owners = {u:x["owner"] for u,x in z["projects"].items()}
        rows = [make_case(r) for r in records(k,controls)]
        a = reports[k] = summarize(rows,owners)
        records_by[k] = {(r["uid"],r["start"],r["producer"]):r["weight"] for r in rows}
        reference = z["sensitivity"]["all"]
        y = reference["one"]["unique"]
        check(a["summary"]["hit"]==y["preserve"]+y["repair"] and
              a["summary"]["decoder"]==reference["successes_at_most"],"different confirmed sample")
    t,g = records_by["t"],records_by["g"]
    check(t.keys()==g.keys() and len(t)==40,"shared contexts")
    weights = [(t[c],g[c]) for c in t]
    atom = F(reports["t"]["context_witness"]["mass"])*F(reports["g"]["context_witness"]["mass"])
    # Independent contributions from supported contexts, each +1 or -2.
    # Both recorded gaps are attained or exceeded with at most eight -2 outcomes.
    cutoffs = [(30-reports[k]["summary"]["gap"])//3 for k in "tg"]
    check(cutoffs==[8,8],"wrong joint gap cutoff")
    tail = binomial(30,F(2,3),22)
    return dict(profiles=reports,shared=joint(weights,70),
                joint_weights={str(a)+str(b):n for (a,b),n in sorted(Counter(weights).items())},
                both_independent=dict(repeat=str(atom),nondecreasing=str(tail**2)))


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write",action="store_true")
    path = HERE/"results.json"
    v = analyze()
    doc = json.dumps(v,indent=2,sort_keys=True)+"\n"
    if p.parse_args().write:
        create(path,doc)
    check(path.read_text()==doc,"reply law report changed")
    print({k:z["context_witness"]["mass"] for k,z in v["profiles"].items()},v["shared"])
