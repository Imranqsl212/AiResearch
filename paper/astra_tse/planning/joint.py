"""Exact directional power under independent projects and unknown between-model dependence."""
from argparse import ArgumentParser
import csv
from fractions import Fraction as F
from functools import lru_cache
from io import StringIO
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIMIT = 400
TARGET = F(4,5)
WIN = (50,65,75,85)
TIE = (0,25,50)
FAIL = (0,5,10)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def advance(row, first, second):
    """Coefficients of the next power of (first + second*x)."""
    return [row[0]*first] + [first*b+second*a for a,b in zip(row,row[1:])] + [row[-1]*second]


@lru_cache(None)
def cutoffs(limit):
    # A two-sided level of 1/40 allows 1/80 in each of two disjoint tails.
    bounds = []
    half = [1]
    for m in range(limit+1):
        mass = 0
        for k,coefficient in enumerate(half):
            mass += coefficient
            if 80*mass > (1<<m):
                bounds.append(k-1)
                break
        else:
            raise ArithmeticError("invalid tail")
        half = advance(half,1,1)
    return tuple(bounds)


@lru_cache(None)
def conditional(win, limit):
    """Integer weights for positive and negative rejection at each number of non-ties."""
    require(isinstance(win,F) and 0<=win<=1 and 0<=limit<=LIMIT,"win or project count")
    row = [1]
    pos, neg = [], []
    a,b = win.numerator,win.denominator
    for m,k in enumerate(cutoffs(limit)):
        neg.append(sum(row[:k+1]))
        pos.append(sum(row[m-k:]))
        require(pos[m]+neg[m]<=b**m,"overlapping tails")
        row = advance(row,b-a,a)
    return pos,neg


@lru_cache(None)
def tails(win, ties, limit=LIMIT):
    """Two unconditioned probabilities at every size, as exact rational numbers."""
    require(isinstance(ties,F) and 0<=ties<=1,"tie probability")
    pos,neg = conditional(win,limit)
    b = win.denominator
    c,d = ties.numerator,ties.denominator
    row = [1]
    values = []
    den = 1
    for n in range(limit+1):
        # Coefficient m is C(n,m)*(c*b)^(n-m)*(d-c)^m. Multiplying by the
        # m-trial integer tail gives every summand the same denominator (b*d)^n.
        if c==0:
            a,z = pos[n],neg[n]
        else:
            a = sum(t*u for t,u in zip(row,pos))
            z = sum(t*u for t,u in zip(row,neg))
            row = advance(row,c*b,d-c)
        values.append((F(a,den),F(z,den)))
        den *= b*d
    return tuple(values)


def bounds(a,b,failure):
    require(all(isinstance(x,F) and 0<=x<=1 for x in (a,b,failure)),"scenario probability")
    return max(F(0),a+b-1-failure), min(a,b)


def crossings(lower, target=TARGET):
    require(0<target<=1 and len(lower)>1 and lower[0]==0,"threshold or sequence")
    first = next((n for n,p in enumerate(lower) if p>=target),None)
    final_miss = max(n for n,p in enumerate(lower) if p<target)
    return first,final_miss+1 if final_miss+1<len(lower) else None


def volume(displays, directions=2, diagnostics=True):
    """Two profiles, two presentations and all four label/order permutations."""
    require(directions in (1,2) and 1<=displays<=directions*4,"panel size")
    main = 2*2*2*2*2   # reversal rates, deployments, labelings, menu orders, presentations
    diagnostic = (2+18+4+4) if diagnostics else 0
    orders = directions*2*2*4*2
    return 2*(displays*(main+diagnostic)+orders)


def budgets(projects):
    # Each eligible project has four probes and five to eight distinct displays.
    return dict(full_min=projects*volume(5), full_max=projects*volume(8),
                reduced=projects*volume(2,directions=1,diagnostics=False))


def decimal(x):
    return f"{float(x):.8f}"


def report():
    prior = json.loads((HERE.parent/"future"/"design.json").read_bytes())
    require(prior["model_dispatches"]==0 and prior["planned_attempts"]==
            2*(42*60+7*64)==5936,"pilot design")
    lookup = {(s["win_given_difference_pct"],s["tie_pct"]):s["rejection_probabilities"]
              for s in prior["power"]["scenarios"] if s["two_sided_alpha"]==0.025}
    require(len(lookup)==8,"pilot planning grid")
    summary,points = [], []
    for w in WIN:
        for t in TIE:
            series = tails(F(w,100),F(t,100))
            if (w,t) in lookup:
                for n,expected in lookup[w,t].items():
                    require(round(float(sum(series[int(n)])),6)==expected,"pilot disagreement")
            if w==50:
                require(all(a==z and a+z<=F(1,40) for a,z in series),"null calibration")
            for n,(a,z) in enumerate(series):
                if n in (3,7,15,30,60,100,150,200,300,400):
                    points.append(dict(win_pct=w,tie_pct=t,projects=n,
                        upper_tail=decimal(a),lower_tail=decimal(z),two_sided=decimal(a+z),
                        both_positive_lower=decimal(bounds(a,a,F(0))[0]),
                        both_positive_upper=decimal(a)))
            if w==50:
                continue
            for f in FAIL:
                lower = [bounds(a,a,F(f,100))[0] for a,_ in series]
                first,stable = crossings(lower)
                row = dict(win_pct=w,tie_pct=t,either_control_failure_cap_pct=f,
                           first_crossing=first,through_400=stable,
                           lower_at_first=decimal(lower[first]) if first else "",
                           lower_at_previous=decimal(lower[first-1]) if first else "")
                row.update(budgets(stable) if stable else dict(full_min="",full_max="",reduced=""))
                summary.append(row)
    return summary,points


def encoded(rows):
    out = StringIO()
    writer = csv.DictWriter(out,fieldnames=rows[0].keys(),lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode("ascii")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    summary,points = report()
    for path,rows in ((HERE/"projects.csv",summary),(HERE/"probabilities.csv",points)):
        value = encoded(rows)
        if args.write:
            path.write_bytes(value)
        require(path.read_bytes()==value,"rebuild "+path.name)
    print(len(summary),"project-count scenarios and",len(points),"probabilities. No model observations.")


if __name__=="__main__":
    main()
