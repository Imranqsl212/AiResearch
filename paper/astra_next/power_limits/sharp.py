"""An integer obstruction at 4,125. The only truncation is an explicit count window."""
from fractions import Fraction as F
from math import comb, gcd, lcm

from ..record import check, digest
from .controls import replicate

N = 4125
WITNESSES = (
    dict(raw="K"*20,masked="R"*4,effects=[100,-100]),
    dict(raw="R"*20,masked="K"*4,effects=[-100,100]),
    dict(raw="RRKKK"+"KKKRR"*2+"RRKKK",masked="F"*4,effects=[80,60]))
# Write each law as integer weights so the means can be verified independently.
LAWS = ((69,66,5), (469103,496567,34330), (518082,447328,34590))
MULT = (304,298)


def verify():
    replicate(list(WITNESSES)*4)
    check(all(min(row)>0 for row in LAWS),"positive mass")
    def expected(row, col):
        return F(sum(r*v["effects"][col] for r,v in zip(row,WITNESSES)),100*sum(row))
    means = [[expected(row,i) for i in range(2)] for row in LAWS]
    check(means[0]==[F(1,20),0] and means[1][0]==0 and means[2][1]==F(-1,20),
          "one alternative and both null boundaries")
    return [list(map(str,pair)) for pair in means]


def masses(n, law, unit, xlim, zlim):
    """All masses as exact integers over unit**n, traversed in increasing c and a."""
    start, stop = xlim
    first,last = zlim
    check(0 <= start <= stop and 0 <= first <= last and stop+last <= n,"rectangle")
    check(unit % sum(law)==0,"common denominator")
    x,y,z = [v*(unit//sum(law)) for v in law]
    lead = comb(n,first)*comb(n-first,start)*x**start*z**first*y**(n-first-start)
    def exact(value, top, bottom):
        # Cancel before the large division. The exact combinatorial count stays integral.
        d = gcd(top,bottom)
        q,rem = divmod(value,bottom//d)
        check(not rem,"lost count mass")
        return q*(top//d)
    for c in range(first,last+1):
        m = lead
        yield m
        for a in range(start+1,stop+1):
            m = exact(m,(n-c-a+1)*x,a*y)
            yield m
        if c < last:
            lead = exact(lead,(n-c-start)*z,(c+1)*y)


def render(x,den,up=False):
    scale = 10**18
    v = (x*scale+(den-1 if up else 0))//den
    return f"{v//scale}.{v%scale:018d}"


def certificate():
    means = verify()
    unit = lcm(*map(sum,LAWS))
    xr,zr = (1700,2380),(34,275)
    total = unit**N
    overlap = covered = cells = 0
    for p,q,r in zip(*(masses(N,row,unit,xr,zr) for row in LAWS),strict=True):
        overlap += min(100*p,MULT[0]*q+MULT[1]*r)
        covered += p
        cells += 1
    check(cells==(xr[1]-xr[0]+1)*(zr[1]-zr[0]+1),"missing count")
    den = total*4000
    hi = den+sum(MULT)*total-40*overlap
    lo = hi-(total-covered)*4000
    check(0<lo<=hi and 5*hi<4*den,"strict upper limit")
    return dict(n=N, laws=LAWS, means=means, grades=WITNESSES, factors_in_hundredths=MULT,
                rectangle=[xr,zr], cells=cells, common_denominator_base=unit,
                upper_expression=[render(lo,den),render(hi,den,True)],
                tail_upper=render(total-covered,total,True),
                numerator_sha256=digest(hi.to_bytes((hi.bit_length()+7)//8,"big")))


if __name__=="__main__":
    from argparse import ArgumentParser
    import json
    from pathlib import Path
    from ..record import create
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    record = certificate()
    path = Path(__file__).with_name("integer.json")
    data = json.dumps(record,sort_keys=True,indent=2)+"\n"
    if args.write:
        create(path,data)
    check(data == path.read_text(),"exact obstruction")
    print(record["n"],record["cells"],record["upper_expression"],record["numerator_sha256"])
