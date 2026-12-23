"""Numerical audit of the project and linked-project bootstrap distributions.

Calculate the exact percentile endpoints under resampling from the observed
empirical distributions. This post hoc check of simulation error leaves the
registered 10,000 ordered draws and their decision unchanged.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from math import lcm
from pathlib import Path
from .panel_checks import read
from .stats import check,save


def distribution(values,groups):
    """Count all ordered bootstrap samples by sufficient integer totals.

    Each draw adds one observed block. The denominator is the number of
    member projects in the entire sample, which varies with block sizes.
    """
    check(len(values)>0 and all(isinstance(v,Fraction) for v in values),'rational contrasts')
    check(all(g for g in groups) and sorted(i for g in groups for i in g)==list(range(len(values))),
          'blocks must partition projects')
    n=len(groups)
    den=lcm(*(v.denominator for v in values))
    score=[int(den*v) for v in values]
    options=Counter((sum(score[i] for i in g),len(g)) for g in groups)
    counts={(0,0):1}
    for _ in range(n):
        nxt=defaultdict(int)
        for (total,projects),ways in counts.items():
            for (value,size),multiplicity in options.items():
                nxt[total+value,projects+size]+=ways*multiplicity
        counts=nxt
    mass=Counter()
    for (amount,projects),ways in counts.items():
        mass[Fraction(amount,den*projects)]+=ways
    check(sum(mass.values())==n**n,'number of ordered samples')
    return mass


def endpoints(mass):
    """Inverse empirical CDF. No interpolation between atoms."""
    total=sum(mass.values())
    check(total>=1 and min(mass.values())>=1,'empty distribution')
    targets=[(k*total+39)//40 for k in (1,39)]
    found=[]
    cumulative=0
    for x in sorted(mass):
        cumulative+=mass[x]
        while len(found)<2 and cumulative>=targets[len(found)]:
            found.append(x)
        if len(found)==2:
            break
    return tuple(found)


def calculate(main,out):
    from .score import PID,BLOCKS
    rows=read(out/'exact_fractions.csv')
    check([r['project'] for r in rows]==list(PID),'primary roster')
    if not all(r['lower']==r['upper'] for r in rows):
        return
    primary,=[r for r in read(main/'contrasts.csv') if r['primary']=='True']
    values=[Fraction(r['lower']) for r in rows]
    summary=[]
    for prefix,label,groups in (('','project',[[i] for i in range(len(PID))]),
                                ('linked_','dependency',BLOCKS)):
        mass=distribution(values,groups)
        lo,hi=endpoints(mass)
        n=len(groups)
        check(n==int(primary[prefix+'blocks']),'resampling units')
        low0,high0=(float(primary[prefix+k+'_pp']) for k in ('low','high'))
        summary.append(dict(unit=label,blocks=n,samples=str(n**n),distinct=len(mass),
                            low=str(lo),high=str(hi),low_pp=float(100*lo),high_pp=float(100*hi),
                            simulated_low_pp=low0,simulated_high_pp=high0,
                            max_absolute_shift_pp=max(abs(low0-float(100*lo)),abs(high0-float(100*hi)))))
    save(out/'bootstrap_audit.csv',summary)
    print('Full empirical resampling intervals',[(r['unit'],r['low'],r['high']) for r in summary])


if __name__=='__main__':
    import sys
    root=Path(sys.argv[1])
    calculate(root/'Prospective',root/'Diagnostics')
