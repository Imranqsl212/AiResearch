"""Exact finite design checks with no planning imports, randomness or model data."""
import argparse
from dataclasses import dataclass
from fractions import Fraction as Q
from functools import lru_cache
from math import comb
from pathlib import Path


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def pi_bounds():
    """Machin's formula with alternating enclosures."""
    def atan(q):
        upper = sum(Q((-1)**j, (2*j+1)*q**(2*j+1)) for j in range(13))
        return upper-Q(1,27*q**27), upper
    a,b = atan(5)
    c,d = atan(239)
    return 16*a-4*d,16*b-4*c


PI_LO, PI_HI = pi_bounds()


@lru_cache(None)
def student(n,k,h,s):
    """Strict one-sided .025 t decision. Values h and h-s occur n-k and k times."""
    require(n>=24 and n%2==0 and 0<=k<=n and 0<=h<=s and s>0, "unsupported design")
    d = n*h-k*s
    if k in (0,n) or d<=0:
        return False
    # r = T^2/(n-1+T^2). At T>3 it is enough to certify T=3.
    r = min(Q(d*d,d*d+k*(n-k)*s*s),Q(9,n+8))
    # Pr(|t|<=T) equals 2 sqrt(r) times integral_0^1 (1-r x^2)^((n-3)/2) dx,
    # divided by B(1/2,(n-1)/2). Enclose the integral using rational arithmetic.
    term = total = Q(1)
    for i in range(1,33):
        term *= -r*Q(n-1-2*i,2*i)*Q(2*i-1,2*i+1)
        total += term
    ratio = r*max(1,Q(n-3,66))
    require(ratio<1,"series tail")
    error = abs(term)*ratio/(1-ratio)
    require(total>error,"positive integral")
    factor = Q(19,20)*Q(comb(n-2,(n-2)//2),2**(n-2))
    if 4*r*(total-error)**2 > (factor*PI_HI)**2:
        return True
    if 4*r*(total+error)**2 < (factor*PI_LO)**2:
        return False
    raise ArithmeticError("increase enclosure precision")


def last(n,predicate):
    """Largest passing count with both outcomes observed, or zero."""
    lo,hi = 0,n
    while lo+1<hi:
        mid = (lo+hi)//2
        if predicate(mid):
            lo = mid
        else:
            hi = mid
    return lo


@lru_cache(None)
def t_limit(n,h,s):
    # Use an approximate critical value to propose a cut. Only exact
    # certificates at the two adjacent counts determine the final result.
    guess = 1.96+2.4/n
    def rough(k):
        d = n*h-k*s
        return d>0 and (n-1)*d*d>guess**2*s*s*k*(n-k)
    k = last(n,rough)
    while k>0 and not student(n,k,h,s):
        k -= 1
    while k+1<n and student(n,k+1,h,s):
        k += 1
    return k


@lru_cache(None)
def limit(n,h,s,guard):
    """Units 1/200 throughout. Products are strict integer comparisons."""
    t = t_limit(n,h,s)
    if not guard:
        return t
    threshold = 40*400**n
    product = last(n,lambda k: (400+h)**(n-k)*(400+h-s)**k>threshold)
    return min(t,product)


@lru_cache(maxsize=128)
def coefficients(n,h,a):
    """S_j = sum over k=1..h of [z^k](a+z)^(n-j)(1-z)^j."""
    require(0<=h<n and a>=1,"event")
    sums = [sum(comb(n,k)*a**(n-k) for k in range(1,h+1))]
    m = n-1
    before,now = 0,comb(m,h)*a**(m-h)
    power = a**m
    for j in range(m+1):
        sums.append(now-power)
        if j<m:
            num = (m-j+a*j-(a+1)*h)*now-j*before
            value, rem = divmod(num,(m-j)*a)
            require(rem==0,"coefficient division")
            before,now = now,value
            power //= a
    return tuple(sums)


@dataclass(frozen=True)
class Law:
    """One pair of high or low shocks. Loss is the low outcome."""
    name: str
    a: int      # marginal odds of high:low
    r: int
    s: int      # polynomial correction r/s
    top: int    # centered high shock, in 1/200
    span: int

    @lru_cache(maxsize=256)
    def probability(self,n,k,l):
        left,right = coefficients(n,k,self.a),coefficients(n,l,self.a)
        num = sum(comb(n,j)*self.s**(n-j)*self.r**j*x*y
                  for j,(x,y) in enumerate(zip(left,right,strict=True)))
        den = (self.s*(1+self.a)**2)**n
        require(0<=num<=den,"invalid rectangle")
        return Q(num,den)

    def cuts(self,n,p=10,r=0,margin=10,superiority=0,guard=True,point=False):
        """p and r denote true shifts. superiority is the preservation null."""
        k = limit(n,self.top+p-superiority,self.span,guard)
        l = limit(n,self.top+r+margin,self.span,guard)
        if point:
            k = max(0,min(k,n*(self.top+p-10)//self.span))
        return k,l

    def power(self,n,**kwargs):
        return self.probability(n,*self.cuts(n,**kwargs))


CENTRAL = Law("Central",1,-1,2,30,60)
WIDE = Law("High spread",1,-3,4,50,100)
RARE = Law("Rare losses",9,-1,1,10,100)



def direct_rare(n,k,l):
    """Alternative multinomial check, excluding constant samples."""
    return Q(sum(comb(n,i)*comb(n-i,j)*8**(n-i-j)
                 for i in range(1,k+1) for j in range(1,min(n-i,l)+1)),10**n)


@lru_cache(None)
def attainable_raw():
    """Integer kept and repaired masses for one complete 20-call raw grid."""
    supports = {(0,0)}
    for w in (1,4,5,6,9)*4:
        supports |= {(a+w,b) for a,b in supports} | {(a,b+10-w) for a,b in supports}
    return frozenset(supports)


def validate_mass(raw,masked):
    """Optional extra check of one project's raw and masked endpoint mass pairs."""
    require(all(type(x) is int for x in (*raw,*masked)),"integer mass")
    require(tuple(raw) in attainable_raw(),"unattainable raw masses")
    require(len(masked)==2 and sum(masked)<=20 and all(x>=0 and x%5==0 for x in masked),
            "unattainable masked masses")


def lattice_examples():
    require(len(attainable_raw())==6989,"raw support")
    # A point at the planned effect and two equally likely rare shocks.
    for a,b in ((55,25),(50,20),(60,30)):
        validate_mass((a,b),(10,5))
    # Duplicate-cluster example.
    for mass in (15,35):
        validate_mass((mass,mass),(5,5))
    # Very little repair despite favorable contrasts.
    for pair in ((84,1),(86,0)):
        validate_mass(pair,(15,0))
    # At 240 copies of each, the preservation gain above five points is
    # at least .04, repair gain above -.05 at least .05. Both samples
    # have positive SD. A t statistic at least three suffices here.
    for low,high in ((8,12),(10,12)):
        require((low+high)**2*479>9*(high-low)**2,"t statistic")
        require((400+low)**480>40*400**480,"product")
    require(student(480,1,20,40),"certify t critical value below three")
    return Q(240,480*100)


def duplicate_rate(groups,repeat):
    """Type I error for perfect copies in equal sized clusters."""
    n = groups*repeat
    cut = min(limit(n,h,40,True) for h in (20,30))
    return cut//repeat,Q(sum(comb(groups,j) for j in range(1,cut//repeat+1)),2**groups)


def moments(weights):
    """Two-column covariance of susceptible-project contrasts, in squared points."""
    p,r = zip(*weights)
    # Probability .5 of susceptibility times the .25 second moment scale.
    return tuple(Q(sum(x)*sum(y)+sum(u*v for u,v in zip(x,y)),8)
                 for x,y in ((p,p),(r,r),(p,r)))


def verify_moments():
    separate = moments([(q,q-10) for q in (1,4,5,6,9)*2])
    nested = moments([(25,-25),(25,-25)])
    require(separate==(Q(1409,4),Q(1409,4),Q(-1341,4)),"separate moments")
    require(nested==(Q(1875,4),Q(1875,4),Q(-1875,4)),"nested moments")
    return separate,nested


def entries():
    """Compute all reported probabilities as exact rational numbers."""
    for n in (288,480):
        for m in (10,5):
            for p,r in ((0,0),(10,-m),(0,-m)):
                for guard in (False,True):
                    k,l = RARE.cuts(n,p,r,m,guard=guard)
                    v = RARE.probability(n,k,l)
                    require(v==direct_rare(n,k,l),"rare polynomial vs multinomial")
                    yield ("boundary",n,m,p,r,guard,k,l),v
    # At p=+5 the t test targets >0. An observed gain or a lower bound
    # exceeding a practical threshold is an additional criterion.
    for law in (CENTRAL,WIDE,RARE):
        for n in (96,288,384,480,768,960):
            for label,options in (
                ("t",dict(guard=False)),
                ("guarded",{}),
                ("point",dict(point=True)),
                ("higher-point",dict(p=16,point=True)),
                ("higher-null",dict(p=16,superiority=10)),
                ("strict",dict(margin=5)),
            ):
                yield ("planning",law.name,n,label),law.power(n,**options)
    for m in (1,4,10):
        groups = 480//m
        for repeat in sorted(set((1,m))):
            k,v = duplicate_rate(groups,repeat)
            yield ("duplicates",groups,repeat,k),v
    for n in (480,960):
        yield ("rare-variation-upper",n),1-Q(999,1000)**n



def compare_reference(data):
    """Compare the rounded fixed simulations using their units and conventions."""
    ref = (Path(__file__).resolve().parents[1]/"planning"/"synthetic.md").read_text()
    seen = 0
    for line in ref.splitlines():
        row = [x.strip() for x in line.strip("|").split("|")]
        if len(row)!=8 or row[0] not in (CENTRAL.name,WIDE.name,RARE.name) or "/" not in row[6]:
            continue
        n = int(row[1])
        if n not in (96,288,384,480):
            continue
        for metric,index in (("t",2),("guarded",5)):
            p = data["planning",row[0],n,metric]
            discrepancy = abs(Q(row[index])-p)
            excess = max(discrepancy-Q(1,2000),0)
            require(excess**2*20000 <= 25*p*(1-p),"synthetic discrepancy")
            seen += 1
    require(seen==24,"synthetic table structure")
    return seen


def markdown(data):
    result = [
        "# Independent finite planning calculations",
        "",
        "The [method](README.md) specifies the synthetic laws. Probabilities below are exact "
        "sums displayed after rounding. Use --fractions for the integer numerator and "
        "denominator of every entry. P and R are changes in percentage points. J counts "
        "independent groups except in the deliberate duplication example.",
        "",
        "## Rare losses at the null boundary",
        "",
        "The repair margin is positive. Both acceptance counts start at one. Each cell "
        "lists the largest counts of preservation and repair losses followed by joint "
        "rejection probability. The guard requires the two t tests and the two products.",
        "",
        "| J | Margin | P | R | t cuts | t probability | Guarded cuts | Guarded probability |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    def row(*cells):
        result.append("| "+" | ".join(str(x) for x in cells)+" |")
    def dec(x):
        shown = f"{float(x):.10g}"
        return ">0.9999999999" if shown=="1" and x<1 else shown
    for n in (288,480):
        for m in (10,5):
            for p,r in ((0,0),(10,-m),(0,-m)):
                cells = []
                for guard in (False,True):
                    k,l = RARE.cuts(n,p,r,m,guard=guard)
                    cells.extend((f"{k}, {l}",dec(data["boundary",n,m,p,r,guard,k,l])))
                row(n,f"{m/2:g}",f"{p/2:g}",f"{r/2:g}",*cells)
    result.extend([
        "",
        "## Detecting a benefit and meeting a practical criterion",
        "",
        "True repair change is zero. The first three probability columns use a "
        "true preservation change of +5. The first uses the two t tests. The "
        "second adds both product checks. The third also requires observed P at least "
        "five. The next two columns assume a true change of +8. They respectively "
        "add the same estimate check and move the preservation null for both its "
        "t test and its product up to five. The last column returns to +5 and "
        "only tightens the guarded repair margin from five to 2.5.",
        "",
        "| Law | J | t | Guarded | Guarded + point | +8, guarded + point | +8, null at five | Strict |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for law in (CENTRAL,WIDE,RARE):
        for n in (96,288,384,480,768,960):
            row(law.name,n,*(dec(data["planning",law.name,n,k]) for k in
                ("t","guarded","point","higher-point","higher-null","strict")))
    result.extend([
        "",
        "## Perfect copies in a shared group",
        "",
        "The event is guarded joint rejection under zero expected change on both endpoints. "
        "One fair sign per group applies to both ten-point changes. A valid analysis takes "
        "the group mean once. The counterexample falsely counts all copies as independent.",
        "",
        "| Groups | Copies counted per group | Apparent J | Highest passing negative group count | False positive probability |",
        "|---:|---:|---:|---:|---:|",
    ])
    for key,value in sorted((k,v) for k,v in data.items() if k[0]=="duplicates"):
        _,groups,repeat,cut = key
        row(groups,repeat,groups*repeat,cut,dec(value))
    result.extend([
        "",
        "Zero as the highest passing count means no rejection, since a constant "
        "sample is ineligible. All other counts begin at one.",
        "",
        "## Rare variation at the planning point",
        "",
        "Under the concentrated law the probability that at least one group "
        "differs from the common outcome is an upper bound on power.",
        "",
        "| J | Power ceiling |",
        "|---:|---:|",
    ])
    for n in (480,960):
        row(n,dec(data["rare-variation-upper",n]))
    return "\n".join(result)+"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--fractions",action="store_true",help="print reduced exact probabilities")
    mode.add_argument("--check",action="store_true",help="verify saved independent and synthetic tables")
    args = parser.parse_args()
    data = dict(entries())
    require(len(data)==139,"expected cells")
    verify_moments()
    require(lattice_examples()==Q(1,200),"low repair example")
    if args.fractions:
        for key,value in sorted(data.items()):
            print(*key,f"{value.numerator}/{value.denominator}",sep="\t")
    elif args.check:
        require(Path(__file__).with_name("tables.md").read_text()==markdown(data),"table mismatch")
        count = compare_reference(data)
        print(f"Verified {len(data)} finite probabilities or bounds and {count} Monte Carlo cells.")
    else:
        print(markdown(data),end="")


if __name__=="__main__":
    main()
