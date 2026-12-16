"""A three-law obstruction on attainable grades. Standard library and integer floors."""
import json
from functools import cache
from itertools import product

if not __debug__:
    raise ValueError("Re-enable assertions to check the certificates.")
from fractions import Fraction as F
from math import comb, lcm

def grade(rows):
    X,Y=0,0
    for row,equal in zip(rows,(True,False,False,True),strict=True):
        assert len(row)==8 and set(row)<=set('KRF') and row[-2:]=='KR'
        for w,letter in zip((1,4,5,6,9),row[:5],strict=True):
            if not equal: w=10-w
            X+=w*(letter=='K')
            Y+=(10-w)*(letter=='R')
        X-=25*(row[5]=='K')
        Y-=25*(row[5]=='R')
    return F(X,100),F(Y,100)

GRADES=(('KKKKKRKR',)*4,('RRRRRKKR',)*4,('RRKKKFKR','KKKRRFKR','KKKRRFKR','RRKKKFKR'))
POINTS=tuple(map(grade,GRADES))
assert POINTS==((1,-1),(-1,1),(F(4,5),F(3,5)))

def means(law):
    assert min(law)>0 and sum(law)==1
    return tuple(sum(p*point[i] for p,point in zip(law,POINTS,strict=True)) for i in (0,1))

def laws(u,v):
    p=(F(69,140),F(66,140),F(1,28))
    q=(F(1,2)-F(9,10)*u,F(1,2)-F(1,10)*u,u)
    r=(F(21,40)-F(1,5)*v,F(19,40)-F(4,5)*v,v)
    assert means(p)==(F(1,20),0) and means(q)[0]==0 and means(r)[1]==-F(1,20)
    return p,q,r

def lower_masses(n,law,scale):
    """Yield common count cells in a fixed rectangle. Floor at every step."""
    den=lcm(*(t.denominator for t in law))
    x,y,z=(int(t*den) for t in law)
    a0,c0=2030,148
    b0=n-a0-c0
    seed=scale*comb(n,c0)*comb(n-c0,a0)*x**a0*y**b0*z**c0//den**n
    def line(total,k,left,right,weight,mass):
        assert 0<=left<k<right<=total
        yield k,mass
        t=mass
        for i in range(k+1,right+1):
            t=t*(total-i+1)*weight//(i*y)
            yield i,t
        t=mass
        for i in range(k-1,left-1,-1):
            t=t*(i+1)*y//((total-i)*weight)
            yield i,t
    for c,anchor in line(n-a0,c0,40,270,z,seed):
        for a,mass in line(n-c,a0,1690,2380,x,anchor):
            yield mass

def obstruction():
    n=4125
    u,v=F(3433,100000),F(3459,100000)
    Lam,Mu=F(304,100),F(298,100)
    assert min(Lam,Mu)>0
    ps=laws(u,v)
    s=10**38
    d=lcm(Lam.denominator,Mu.denominator)
    l,m=int(Lam*d),int(Mu*d)
    ov=0; ncell=0
    deficits=[s]*3
    for p,q,r in zip(*(lower_masses(n,prob,s) for prob in ps),strict=True):
        ov+=min(d*p,l*q+m*r)
        deficits[0]-=p; deficits[1]-=q; deficits[2]-=r; ncell+=1
    assert min(deficits)>=0
    upper=1+(Lam+Mu)/40-F(ov,d*s)
    lower=upper-F(deficits[0]*d+l*deficits[1]+m*deficits[2],d*s)
    def dec(t): return f'{t//10**15}.{t%10**15:015d}'
    assert upper < F(4,5)
    return dict(n=n,grades=GRADES,laws=[list(map(str,p)) for p in ps],
                means=[list(map(str,means(p))) for p in ps],weights=[str(Lam),str(Mu)],
                scale=s*d,overlap_lower_units=ov,cells=ncell,
                dual_interval=[dec(lower*10**15//1),dec(-(-upper*10**15//1))],
                upper=str(upper),below_target=upper<F(4,5))


# A test for this particular iid alternative against all iid nulls.
N=4126
S=10**35
A0=2050
CL,CH=94,201
T0,T1=F(15,1000),F(75,1000)

def band(c):
    # Inclusive lower and upper limits on the number of A records.
    cut=21258-(c>=113)-(c>=134)-(c>=175)
    left=(cut-9*c+9)//10
    right=(10519-c)//5+(c in (150,155,160))-(c in (127,164))
    assert 0<=left<=A0<=right<=N-c
    return left,right

def null(side,t):
    if side=='X':
        a=F(1,2)-F(9,10)*t
    else:
        assert side=='Y'
        a=F(21,40)-F(1,5)*t
    return a,1-a-t,t

def mass(law,upper):
    """Directed lower or upper bound via adjacent multinomial mass ratios."""
    def div(x,y): return (x+y-1)//y if upper else x//y
    D=lcm(*(p.denominator for p in law))
    x,y,z=(int(p*D) for p in law)
    assert x+y+z==D and min(x,y,z)>0
    c0=max(CL,min(CH,N*z//D))
    b0=N-A0-c0
    seed=div(S*comb(N,c0)*comb(N-c0,A0)*x**A0*y**b0*z**c0,D**N)
    def row(c,anchor):
        L,H=band(c)
        total=anchor
        t=anchor
        for a in range(A0+1,H+1):
            t=div(t*(N-c-a+1)*x,a*y)
            total+=t
        t=anchor
        for a in range(A0-1,L-1,-1):
            t=div(t*(a+1)*y,(N-c-a)*x)
            total+=t
        return total
    total=row(c0,seed)
    t=seed
    for c in range(c0+1,CH+1):
        t=div(t*(N-A0-c+1)*z,c*y)
        total+=row(c,t)
    t=seed
    for c in range(c0-1,CL-1,-1):
        t=div(t*(c+1)*y,(N-A0-c)*z)
        total+=row(c,t)
    return F(total,S)

def maximum_bound(side):
    # For point probabilities m(t) and t in [l,r], slope magnitudes for a,b
    # are <=1, each probability >=2/5, and the c count <=CH.
    # Then (log m)'' >= -K. Interpolation between endpoints followed by
    # AM-GM bounds the sum by max(S_l,S_r)*exp(K*(r-l)^2/8).
    # Use exp(h) <= 1/(1-h) on 0<=h<1.
    @cache
    def evaluate(t):
        m=mass(null(side,t),True)
        assert m<F(1,40)
        return m
    def visit(l,r,d):
        assert d<=20
        K=F(25,4)*N+CH/(l*l)
        h=K*(r-l)**2/8
        if h<1:
            cap=max(evaluate(l),evaluate(r))/(1-h)
            if cap<F(1,40): return cap
        mid=(l+r)/2
        return max(visit(l,mid,d+1),visit(mid,r,d+1))
    for t in (T0,T1):
        assert min(null(side,t)[:2])>=F(2,5)
    cap=visit(T0,T1,0)
    return cap,evaluate.cache_info().currsize

def show(prob,upper):
    base=10**12
    v=-((-prob*base)//1) if upper else prob*base//1
    return f'{v//base}.{v%base:012d}'

def matching_test():
    # At t outside [T0,T1] the binomial count of C misses the band
    # with high probability by Markov applied to (3/2)^C or (2/3)^C.
    left=(1+T0/2)**N/F(3,2)**CL
    right=(1-T1/3)**N/F(2,3)**CH
    assert max(left,right)<F(1,40)
    # Given count c of C, A has a binomial law with n-c trials and
    # p=a/(1-t). For X-null p<=p_X(t)<=p_X(T0), for Y-null p>=p_Y(t)>=p_Y(T0).
    # All chosen conditional point probabilities are monotone up to the boundary.
    for c in range(CL,CH+1):
        lo,hi=band(c)
        assert null('X',T0)[0]/(1-T0)<=F(lo,N-c)
        assert null('Y',T0)[0]/(1-T0)>=F(hi,N-c)
    alt=(F(69,140),F(66,140),F(5,140))
    power=mass(alt,False)
    assert power>F(4,5)
    result={'J':N,'alternative':list(map(str,alt)),'power_lower':show(power,False),
            'tail_caps':[show(t,True) for t in (left,right)]}
    for side in ('X','Y'):
        cap,count=maximum_bound(side)
        assert cap<F(1,40)
        result[side]={'grid_nodes':count,'iid_null_upper':show(max(cap,left,right),True)}
    return result

# Independent geometric calculation from the scoring weights.


def det(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def chain(xs):
    out=[]
    for p in xs:
        while len(out)>=2 and det(out[-2],out[-1],p)<=0:
            out.pop()
        out.append(p)
    return out[:-1]

def add(poly,choices):
    sums=sorted({(a+x,b+y) for (a,b),(x,y) in product(poly,choices)})
    return chain(sums)+chain(reversed(sums))

h=[(0,0)]
for _ in range(4):
    for m in (1,4,5,6,9):
        h=add(h,((0,0),(m,0),(0,10-m)))
    h=add(h,((0,0),(-25,0),(0,-25)))
assert h==[(-100,0),(0,-100),(100,-100),(100,0),(96,36),(80,60),(60,80),(36,96),(0,100),(-100,100)]



def certificate():
    return dict(vertices=h, necessity=obstruction(), iid=matching_test())


if __name__=="__main__":
    print(json.dumps(certificate(),indent=2))
