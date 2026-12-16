"""Reconcile exact pair risks, attainable counts and extrema from two readers."""
from fractions import Fraction as F
import json

from ..parameter_check.check import verify
from ..record import check
from .study import DEST, SEEN, study


def compare(full, independent, bounds):
    check(full["equal"]==independent,"unequal parameter costs or counts")
    for k in "tg":
        expected = bounds[k]
        z = full["mixture"][k]
        check(independent[k]["model"]==expected["model"],"model mismatch")
        check(set(z["families"])==set(expected["families"]),"missing contrasts")
        for family,a in {"pooled":z["pooled"],**z["families"]}.items():
            b = expected["pooled"] if family=="pooled" else expected["families"][family]
            check(set(a)==set(b)==set(SEEN),"missing signals")
            for s in SEEN:
                v = a[s]
                lo,mid,hi = (F(v[u]) for u in ("minimum","half","maximum"))
                check(0<=lo<=mid<=hi<=1 and b[s]==dict(min=str(lo),max=str(hi)),
                      "fractional sensitivity "+k+" "+family+" "+s)


def main():
    recorded = json.loads(DEST.read_bytes())
    check(recorded==study(),"changed saving")
    compare(recorded,{k:verify(k,False) for k in "tg"},{k:verify(k,True) for k in "tg"})
    for k in "tg":
        m = recorded["mixture"][k]
        best = max(F(v[s]["maximum"]) for v in m["families"].values() for s in SEEN)
        print(k,"verified, maximum within a family",best)


if __name__=="__main__":
    main()
