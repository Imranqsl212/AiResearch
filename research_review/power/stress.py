"""SYNTHETIC DATA only. Exact stress examples for zero enrollment and interval width."""
import csv
from fractions import Fraction as F
from math import prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from figures import Chart, DARK, TEXT, TEAL, BLUE, RUST, GRID
sys.path.pop(0)


def p_zero(n,p,rho):
    """Beta-binomial exchangeability for rho > 0, independent limit for rho=0."""
    if not 0<p<1 or not 0<=rho<1 or n<1:
        raise ValueError("unsupported stress assumptions")
    if not rho:
        return (1-p)**n
    concentration = 1/rho - 1
    return prod(((1-p)*concentration+j)/(concentration+j) for j in range(n))


def data():
    for n in [10,20,30]:
        for rate in (1,3,5,10,20,33,50):
            for corr in (0,5,10,25,50):
                p,r=F(rate,100),F(corr,100)
                z=p_zero(n,p,r)
                yield dict(label="SYNTHETIC DATA",complete_repos=n,mean_eligibility=float(p),
                           eligibility_icc=float(r),expected_n=float(p*n),p_zero=float(z))


def precision(full):
    rows=[r for r in full if r["scenario"]=="reference" and r["delta_pp"]==0]
    c=Chart("More repositories narrow intervals. Shared barriers can erase yield.",
            "Synthetic null panels at left  ·  hypothetical screening of 30 repositories at right",
            "The paired t interval narrows with n. Positive association can increase the risk of zero usable repositories.")
    c.text(37,153,"Mean 95% interval width, pp",18,DARK,"bold")
    c.text(37,178,"Reference process  ·  paired t on repository means",14)
    c.text(592,153,"Probability of an empty panel",18,DARK,"bold")
    c.text(592,178,"Equal marginal eligibility  ·  correlation between repositories",14)
    c.line(560,140,560,485)
    for i,row in enumerate(rows):
        width=row["paired_t_width_pp"]
        y=211+35*i
        c.text(100,y+3,"n = "+str(row["n"]),14,DARK,"bold" if row["n"]==30 else "normal","end")
        c.rect(116,y-11,330,14,"#EDF1F4")
        c.rect(116,y-11,width/60*330,14,TEAL if row["n"]<=30 else BLUE)
        c.text(464,y+2,f"{width:.1f}",15,DARK)
    c.text(116,495,"0",13)
    c.text(446,495,"60",13,TEXT,"normal","end")
    for i,prob in enumerate((.05,.10,.20)):
        y=218+94*i
        c.text(598,y+20,f"{prob:.0%}",16,DARK,"bold")
        for j,(icc,col) in enumerate(((0,TEAL),(.1,RUST))):
            z=float(p_zero(30,prob,icc))
            c.rect(660,y-10+j*28,339,15,"#EDF1F4")
            c.rect(660,y-10+j*28,z*339,15,col)
            c.text(1081,y+3+j*28,f"{z:.2%}",15,col,"bold","end")
    for x,txt,col in ((660,"Independent",TEAL),(841,"Correlation 0.10",RUST)):
        c.rect(x,468,15,12,col)
        c.text(x+23,480,txt,15)
    return c.finish("Left bars span 0–60 pp. Blue exceeds the proposed cap. Right bars span 0–100%. No empirical eligibility rates were used.")
