"""Enumerate the 441 sensitivity points directly on calibration and test calls."""
from collections import defaultdict
import csv
from fractions import Fraction
from itertools import product
import json

from . import behavior, fresh, holdout


def panel():
    records = list(fresh.evidence(holdout.RUN/"calls.jsonl.gz"))
    table = behavior.indexed("holdout_calls","position")
    prior,new,_,_ = holdout.observations(records,table)
    blocks = []
    for p in sorted(prior):
        for ref in holdout.SIDES:
            dst = "new" if ref=="old" else "old"
            base = holdout.SIDES.index(dst)
            cal = prior[p]
            y = next((t for t in (0,1) if cal[ref,t,0]!=cal[ref,t,1]),0)
            before = [holdout.mismatch(cal,ref,dst,t) for t in range(2)]
            after = [holdout.mismatch(new[p],ref,dst,t) for t in range(4)]

            def loss(data,z,act):
                return sum(test[z,act] for test in data)

            def choose(obs,shown):
                # Apply the original equal-prior rule to the *reported* regime.
                def risk(action):
                    return sum(loss(before,z,action)*(shown if z==mode else 10-shown)
                               for mode,z in product(range(2),repeat=2) if cal[ref,y,mode]==obs)
                return min((risk(k),k) for k in range(2))[1]

            no_signal = min((sum(loss(before,z,k) for z in (0,1)),k) for k in (0,1))[1]
            groups = defaultdict(lambda: [0,0])
            for z,wrong,rate,draw in product(range(2),range(2),(1,9),range(10)):
                produced = z if draw<rate else 1-z
                display = cal[ref,y,produced]
                shown = 10-rate if wrong else rate
                action = choose(display,shown)
                key = (z!=base,wrong,shown,display,no_signal,action)
                for act in (0,1):
                    groups[key][act] += loss(after,z,act)
            blocks.append(groups)
    assert len(blocks)==14
    return blocks


def evaluate(blocks, share, error):
    """Share and error are in twentieths. Choose a single file for four inputs."""
    fixed = informed = best = contingent = 0
    for rows in blocks:
        unconditional = [0,0]
        conditional = defaultdict(lambda: [0,0])
        for (other,wrong,report,out,control,signal),loss in rows.items():
            mass = (share if other else 20-share)*(error if wrong else 20-error)
            fixed += mass*loss[control]
            informed += mass*loss[signal]
            for action in (0,1):
                unconditional[action] += mass*loss[action]
                conditional[report,out][action] += mass*loss[action]
        best += min(unconditional)
        contingent += sum(min(pair) for pair in conditional.values())
    den = 20*20*2*10*4*len(blocks)
    assert best<=fixed and contingent<=min(best,informed)
    return dict(fixed=Fraction(fixed,den),informed=Fraction(informed,den),
                gain=Fraction(fixed-informed,den),best_fixed=Fraction(best,den),
                best_informed=Fraction(contingent,den),best_gain=Fraction(best-contingent,den))


def verify():
    blocks = panel()
    with (holdout.OUT/"reliability.csv").open(encoding="utf-8", newline="") as handle:
        grid = list(csv.DictReader(handle))
    summary = json.loads((holdout.OUT/"reliability.json").read_bytes())
    for row,(a,d) in zip(grid,product(range(21),repeat=2),strict=True):
        assert (Fraction(row["alternate"]),Fraction(row["mislabel"]))==(Fraction(a,20),Fraction(d,20))
        expected = evaluate(blocks,a,d)
        assert all(row[k]==str(value) for k,value in expected.items()), (a,d,row,expected)
    for r in summary["cases"].values():
        assert grid.count(r)==1
    print("Rebuilt 441 demand and error scenarios by enumeration from caller receipts.")


if __name__=="__main__":
    verify()
