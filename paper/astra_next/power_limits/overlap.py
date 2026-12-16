"""A lower bound on owner count from three feasible grades, using integer lower sums."""
from fractions import Fraction as F
from math import comb, lcm
from ..record import check

# Each entry gives (preservation change, repair change) in hundredths.
STATES = ((100,-100),(-100,100),(70,70))
P = (F(277,560),F(263,560),F(20,560))
C = F(1,28)-F(12,10000)
D = F(1,28)-F(13,10000)
Q = ((10-17*C)/20,(10-3*C)/20,C)
R = ((F(21,2)-3*D)/20,(F(19,2)-17*D)/20,D)
LAWS = (P,Q,R)


def means(v):
    check(all(x>0 for x in v) and sum(v)==1,"law")
    return tuple(sum(p*x for p,x in zip(v,column))/100 for column in zip(*STATES))


def witness():
    """One fixed observation per state, in canonical start, producer, rate order."""
    cells = [(s,z,m,m if s==z else 10-m)
             for s in (0,1) for z in (0,1) for m in (1,4,5,6,9)]
    records = {}
    for label,raw,masked,want in [
        ("a","K"*20,"R"*4,STATES[0]),
        ("b","R"*20,"K"*4,STATES[1]),
        ("c","".join("K" if w>5 or (w==5 and s==0) else "R"
                     for s,z,m,w in cells),"F"*4,STATES[2])]:
        x = sum(w*(g=="K") for g,(*_,w) in zip(raw,cells))-25*masked.count("K")
        y = sum((10-w)*(g=="R") for g,(*_,w) in zip(raw,cells))-25*masked.count("R")
        check((x,y)==want,"grade vectors")
        records[label]=dict(raw=raw,masked=masked,effects=[x,y])
    return records


def weights(v):
    den = lcm(*(p.denominator for p in v))
    return tuple(int(p*den) for p in v)


def exact_at(law,n,a,c):
    x,y,z = weights(law)
    count = comb(n,c)*comb(n-c,a)
    return F(count*x**a*y**(n-a-c)*z**c,(x+y+z)**n)


def rect(n,ax,cz,scale):
    """Yield lower masses in scale units over a rectangle of count cells."""
    a0 = (ax[0]+ax[1])//2
    c0 = (cz[0]+cz[1])//2
    check(0<=ax[0]<=ax[1] and 0<=cz[0]<=cz[1] and ax[1]+cz[1]<=n,"bounds")
    triples = [weights(law) for law in LAWS]
    start = [int(scale*exact_at(law,n,a0,c0)) for law in LAWS]
    # Increasing coordinate x (a or c) exchanges one b for one x.
    def step(cell,pos,b,d,index):
        if d>0:
            return [s*b*t[index]//((pos+1)*t[1]) for s,t in zip(cell,triples)]
        return [s*pos*t[1]//((b+1)*t[index]) for s,t in zip(cell,triples)]
    for dc in (1,-1):
        anchor = start
        for c in range(c0,cz[1]+1 if dc==1 else cz[0]-1,dc):
            if c!=c0 or dc>0:
                for da in (1,-1):
                    row = anchor
                    for a in range(a0,ax[1]+1 if da==1 else ax[0]-1,da):
                        if a!=a0 or da>0:
                            yield a,c,row
                        row = step(row,a,n-a-c,da,0)
            anchor = step(anchor,c,n-a0-c,dc,2)


def certificate():
    check([means(law) for law in LAWS]==[(F(1,20),0),(0,F(151,3125)),
                                         (F(4909,50000),F(-1,20))],"means")
    a,c = [1850,2230],[70,230]
    n = 4122
    scale = 10**45
    overlap = count = 0
    for _,_,(p,q,r) in rect(n,a,c,scale):
        overlap += min(p,3*q+3*r)
        count += 1
    upper = 1+F(6,40)-F(overlap,scale)
    check(upper<F(4,5),"insufficient overlap")
    return dict(n=n,a=a,c=c,cells=count,floor_scale=scale,overlap_units=overlap,
                power_upper=str(upper),power_rounded_up=(upper.numerator*10**10+
                    upper.denominator-1)//upper.denominator/10**10)
