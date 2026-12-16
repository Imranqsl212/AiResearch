"""Tie acceptance rates to exact assigned masses and compare with the independent checker."""
from fractions import Fraction as F
from .rules import GAIN, LEVELS, MARGINS, SIGNALS, hold, pass_chance, repair_limits, threshold
from ..record import check
from ..retention_audit import verify as second


def matched(s,r,p,delivered=None):
    bounds=repair_limits(s,r,p)
    check(bounds==second.bounds(s,r,p),"independent envelope")
    if bounds is None:
        return dict(feasible=False,preservation=p,
                    reason="target above one" if p>1 else "would require extra damage")
    out=dict(feasible=True,preservation=p,repair=bounds)
    if delivered is not None:
        out["excess"]={k:delivered-v for k,v in bounds.items()}
    return out


def controls(installed,alternative,neither):
    n=installed+alternative+neither
    check(n>0 and all(type(v) is int and v>=0 for v in (installed,alternative,neither)),"inventory")
    s,r=F(installed,n),F(alternative,n)
    windows={}
    for margin in MARGINS:
        segment=threshold(s,r,margin)
        check(segment==second.window(s,r,GAIN,margin),"independent window")
        check((segment is not None)==(1-s>=GAIN and (neither>0 if margin==GAIN else neither>alternative)),
              "window shortcut")
        windows[str(margin)]=None if segment is None else dict(lower=segment[0],upper=segment[1],
                                                               upper_included=segment[2])
    grid={}
    for q in LEVELS:
        dp,dr=hold(s,r,q)
        check((dp,dr)==second.expected_change(s,r,q),"independent expected change")
        exact={}
        for margin in MARGINS:
            prob=pass_chance(n,alternative,neither,q,margin)
            check(prob==second.draw_probability(installed,alternative,neither,q,GAIN,margin),
                  "independent probability")
            exact[str(margin)]=dict(expected_meets=dp>=GAIN and -dr<margin,draw_meets=prob)
        grid[str(q)]=dict(preservation=s+dp,repair=r+dr,dp=dp,dr=dr,margins=exact)
    target=matched(s,r,s+GAIN)
    if target["feasible"]:
        target["meets"]={k:{str(margin):v>r-margin for margin in MARGINS}
                         for k,v in target["repair"].items()}
    return dict(total=n,installed=installed,alternative=alternative,neither=neither,
                preservation=s,repair=r,success=(s+r)/2,windows=windows,grid=grid,target=target)


def example():
    a=controls(36,3,1)
    v=a["grid"]["1/2"]
    check((v["dp"],v["dr"])==(F(1,20),-F(3,80)),"example rates")
    check(v["margins"]["1/20"]==dict(expected_meets=True,draw_meets=F(3,16)),"example passage")
    check(v["margins"]["1/40"]==dict(expected_meets=False,draw_meets=0),"example strict margin")
    return dict(label="hypothetical deliveries",signal_weights=SIGNALS,example=a,
                no_repair=controls(20,0,20),no_failure=controls(20,20,0),all_retained=controls(40,0,0))
