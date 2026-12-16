"""When can the selection mechanism matter for choosing a real destination file?"""
from argparse import ArgumentParser
from collections import defaultdict
import csv
from fractions import Fraction

from .archive import EDITION, check
from .produce import csv_bytes

OUT = EDITION / "results"


def reduction(old, new, distinguishes, q):
    """Best fixed loss minus best conditional loss on the same set of inputs."""
    check(0<=q<=1 and max(abs(old),abs(new))<=1, "invalid probabilities")
    center = Fraction(old+new,2)
    half_range = abs(Fraction(new-old,2))
    strength = abs(2*q-1) if distinguishes else 0
    return max(Fraction(), strength*half_range-abs(center))/2


def summarize(key, rows):
    check(len(rows)==4 and sorted(int(r["probe"]) for r in rows)==list(range(4)),"new input coverage")
    kind,package,src,base = key
    n = len(rows)
    distinct, = {int(r["informative"]) for r in rows}
    check(distinct in (0,1),"probe")
    def average(column):
        return Fraction(sum(int(r[column]) for r in rows),n)
    def advantage(z):
        return average(z+"_keep")-average(z+"_switch")
    def loss(policy):
        return average(policy)/40
    old,new = advantage("old"),advantage("new")
    prior = (old+new)/2
    slope = (new-old)/2
    best = reduction(old,new,distinct,Fraction(9,10))
    check(best==loss("best_fixed")-loss("best_signal"),"decision value")
    check(loss("best_fixed")==min(loss("keep"),loss("switch")),"best fixed")
    check(reduction(old,new,distinct,Fraction(1,10))==best,"symmetric regimes")
    check(reduction(old,new,distinct,Fraction(1,2))==0,"neutral experiment")
    fixed_extra = loss("fixed")-loss("best_fixed")
    signal_extra = loss("signal")-loss("best_signal")
    observed = loss("fixed")-loss("signal")
    check(min(fixed_extra,signal_extra)>=0 and observed==best+fixed_extra-signal_extra,
          "calibration accounting")
    possible = bool(distinct and abs(slope)>abs(prior))
    threshold = abs(prior/slope) if possible else "never"
    check(possible==bool(reduction(old,new,distinct,1)),"threshold")
    return dict(kind=kind,project=package,source=src,base=base,distinct=distinct,old=old,new=new,
                m=prior,v=slope,strict_strength_threshold=threshold,
                best_gain=best,fixed_excess=fixed_extra,signal_excess=signal_extra,actual_gain=observed)


def table():
    blocks = defaultdict(list)
    with (OUT/"holdout.csv").open(encoding="utf-8",newline="") as f:
        for row in csv.DictReader(f):
            key = tuple(row[x] for x in ("kind","project","source","base"))
            blocks[key].append(row)
    check(len(blocks)==28,"all migration and local directions")
    return [summarize(key,rows) for key,rows in sorted(blocks.items())]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    seq = table()
    path = OUT/"behavior_value.csv"
    expected = csv_bytes(seq)
    if parser.parse_args().write:
        path.write_bytes(expected)
    check(expected==path.read_bytes(),"decision value drift")
    for scope in ("migration","local"):
        subset = [r for r in seq if r["kind"]==scope]
        print(scope, {key:str(sum(r[key] for r in subset)/len(subset))
               for key in ("best_gain","fixed_excess","signal_excess","actual_gain")})


if __name__=="__main__":
    main()
