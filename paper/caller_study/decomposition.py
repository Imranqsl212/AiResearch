"""Exploratory finite identities for the direction of each response under two rates.

This module supplements the locked endpoints. It has no collection role.
"""
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
from statistics import mean
from .guard import check
from .design import cases
from .impact import worlds


def cost_matrix(rows):
    return [[F(sum(r["available"][a]!=r["expected"][z] for r in rows),len(rows))
             for a in (0,1)] for z in (0,1)]


def coefficients(M, high, low, display):
    """Mean conditional loss equals midpoint minus (2*reliability-1)*slope.

    A display of physical setting 'display' stays fixed. For shared results
    the rate has no information and the slope is zero.
    """
    average = sum(M[z][k] for z in (0,1) for k in (high,low))/4
    if display is None:
        return average,F(0)
    i,j = display,1-display
    slope = (M[i][low]+M[j][high]-M[i][high]-M[j][low])/4
    return average,slope


def explicit(M,high,low,display,rate):
    total = F(0)
    for z,selection in product((0,1),(0,1)):
        p = F(1,2) if display is None else rate if z==display else 1-rate
        total += (p if selection else 1-p)*M[z][high if selection else low]/2
    return total


def identity(M,high,low,display):
    a,b = coefficients(M,high,low,display)
    for r in (F(1,10),F(1,2),F(9,10),F(1)):
        check(a-(2*r-1)*b==explicit(M,high,low,display,r),"response identity")
    return a,b


def r_summary(choices,panel):
    groups = defaultdict(dict)
    for x,k in choices:
        m = x.meta
        key = m["case"]+"-"+("old","new")[m["start"]]
        if key in panel and x.arm in ("high","low"):
            display = m["start"]^m["shown"]
            groups[key,m["flip"],display][x.arm] = None if k is None else (
                m["start"]^m["flip"]^int(k=="B"))
    table = []
    for (key,flip,display),answers in sorted(groups.items()):
        check(set(answers)=={"high","low"},"rate pair")
        h,l = answers["high"],answers["low"]
        if h is None or l is None:
            continue
        baseline,slope = identity(cost_matrix(panel[key]),h,l,display)
        table.append(dict(direction=key,flip=flip,display=display,high=h,low=l,midpoint=baseline,
                          slope=slope,loss=baseline-F(4,5)*slope))
    signs = Counter("positive" if r["slope"]>0 else "negative" if r["slope"]<0 else "zero" for r in table)
    return dict(assigned=len(groups),usable=len(table),slope_signs=dict(signs),
                midpoint=mean(r["midpoint"] for r in table) if table else None,
                gain_from_law=mean(F(4,5)*r["slope"] for r in table) if table else None),table


def selection_grid(panels):
    """Effect of changing the *true* symmetric rate on fixed policies, no new prompts.

    Average over both available calibration probes, original first diagnostic,
    first row irrespective of the outcome and second row irrespective of the outcome.
    """
    grid = []
    for key,c in sorted(cases().items()):
        tests = panels[key]
        M = cost_matrix(tests)
        chosen = next((i for i,r in enumerate(c["results"]) if r[0]!=r[1]),0)
        for j in (0,1):
            rows = tuple(worlds(c,j))
            agree = c["results"][j][0]==c["results"][j][1]
            d = {"fixed":[], "informed":[]}
            for display in ((None,) if agree else (0,1)):
                # At z=display and card 0 the shown setting equals z under both rates.
                z = 0 if display is None else display
                lo = rows[z*10][1]
                hi = rows[20+z*10][1]
                for label in d:
                    d[label].append(identity(M,hi[label],lo[label],display))
            for r in (F(1,10),F(1,2),F(3,5),F(7,10),F(4,5),F(9,10),F(1)):
                costs = {tag:mean(a-(2*r-1)*b for a,b in values) for tag,values in d.items()}
                grid.append(dict(package=c["package"],direction=key,probe=j,selected=j==chosen,
                                 rate=r,**costs,gain=costs["fixed"]-costs["informed"]))
    result = []
    for r in sorted({row["rate"] for row in grid}):
        for label in ("selected","both","first","second"):
            subset = [row for row in grid if row["rate"]==r and
                      (label=="both" or label=="selected" and row["selected"] or
                       label=="first" and row["probe"]==0 or label=="second" and row["probe"]==1)]
            result.append(dict(rate=r,panel=label,**{
                k:mean(row[k] for row in subset) for k in ("fixed","informed","gain")}))
    return result
