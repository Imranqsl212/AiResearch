"""Small directed interval calculations for the 4,126 proof.

An interval is two integers in units of 10**(-22). Each operation rounds
outwards immediately. Inputs can be decimal strings or decimal literals,
interpreted through their shortest decimal string.
"""
from fractions import Fraction
from math import isqrt

UNIT = 10**22

def ok(cond, msg=None):
    if not cond:
        raise ArithmeticError(msg)

def fmt(n):
    sign='-' if n<0 else ''
    return f"{sign}{abs(n)//UNIT}.{abs(n)%UNIT:022d}"

def bounds(lo,hi):
    x=object.__new__(I)
    x.lo,x.hi=lo,hi
    if lo>hi:
        raise ArithmeticError((lo,hi))
    return x

def convert(x):
    if isinstance(x,I): return x
    if type(x) is int:
        return bounds(x*UNIT,x*UNIT)
    return I(x)

class I:
    __slots__=('lo','hi')
    def __init__(self,a,b=None):
        x=Fraction(str(a))
        y=x if b is None else Fraction(str(b))
        self.lo=x*UNIT//1
        self.hi=-(-y*UNIT//1)
        ok(self.lo<=self.hi)
    def __repr__(self):
        return '['+fmt(self.lo)+', '+fmt(self.hi)+']'
    def __neg__(self):
        return bounds(-self.hi,-self.lo)
    def __abs__(self):
        if self.lo>=0: return self
        if self.hi<=0: return -self
        return bounds(0,max(-self.lo,self.hi))
    def __add__(self,y):
        y=convert(y)
        return bounds(self.lo+y.lo,self.hi+y.hi)
    __radd__=__add__
    def __sub__(self,y):
        y=convert(y)
        return bounds(self.lo-y.hi,self.hi-y.lo)
    def __rsub__(self,y):
        return convert(y)-self
    def __mul__(self,y):
        if type(y) is int:
            return bounds(self.lo*y,self.hi*y) if y>=0 else bounds(self.hi*y,self.lo*y)
        y=convert(y)
        p=(self.lo*y.lo,self.lo*y.hi,self.hi*y.lo,self.hi*y.hi)
        return bounds(min(p)//UNIT,-(-max(p)//UNIT))
    __rmul__=__mul__
    def __truediv__(self,y):
        if type(y) is int and y>0:
            return bounds(self.lo//y,-(-self.hi//y))
        y=convert(y)
        if y.hi<0:
            return (-self)/(-y)
        if y.lo<=0:
            raise ZeroDivisionError(y)
        return bounds(self.lo*UNIT//(y.hi if self.lo>=0 else y.lo),
                      -(-self.hi*UNIT//(y.lo if self.hi>=0 else y.hi)))
    def __rtruediv__(self,y):
        return convert(y)/self
    def __pow__(self,k):
        if type(k) is not int: raise TypeError(k)
        if k<0: return 1/(self**(-k))
        if k==0: return I(1)
        if k==1: return self
        if not k%2:
            a=abs(self)
        else:
            a=self
        u=UNIT**(k-1)
        return bounds(a.lo**k//u,-(-a.hi**k//u))
    def __lt__(self,y):
        return self.hi<convert(y).lo
    def __le__(self,y):
        return self.hi<=convert(y).lo
    def __gt__(self,y):
        return self.lo>convert(y).hi
    def __ge__(self,y):
        return self.lo>=convert(y).hi

def sqrt(x):
    y=convert(x)
    return bounds(isqrt(y.lo*UNIT),isqrt(y.hi*UNIT)+1)

def max0(x):
    return bounds(max(0,x.lo),max(0,x.hi))

def interval(a,b):
    return bounds(convert(a).lo,convert(b).hi)

def midpt(x):
    return bounds((x.lo+x.hi)//2,(x.lo+x.hi)//2)

def up(x, digits=12):
    unit=10**(22-digits)
    return fmt(-(-x.hi//unit)*unit)[:-(22-digits)]

def lower(x,digits=12):
    unit=10**(22-digits)
    return fmt((x.lo//unit)*unit)[:-(22-digits)]

def atan_inv(x):
    """Even truncation of atan(1/x), then one more term."""
    a=1/I(x)
    s=sum((-1)**j*a**(2*j+1)/(2*j+1) for j in range(17))
    return interval(s-a**35/35,s)

PI=16*atan_inv(5)-4*atan_inv(239)
SQ2PI=sqrt(2*PI)
ok(PI>I('3.14159265358979') and PI<I('3.14159265358980'))

def expneg(z):
    """Bounds on exp(-z), nonnegative z, via Taylor and repeated squaring."""
    z=convert(z)
    k=0
    ok(z>=0,z)
    while z.hi>UNIT:
        z=z/2
        k+=1
    p=convert(1)
    for j in range(23,0,-1):
        p=1-z*p/j
    # Remainder 0 <= R <= 1/24! < 10^-22.
    p=bounds(max(0,p.lo),min(UNIT,p.hi+1))
    for _ in range(k): p=p*p
    return p

def sincos(x):
    """Taylor enclosure on [-4,4]. Last powers 39 and 38."""
    x=convert(x)
    ok(abs(x)<=4)
    y=x*x
    sn=cs=convert(1)
    for k in range(19,0,-1):
        sn=1-y*sn/((2*k)*(2*k+1))
        cs=1-y*cs/((2*k)*(2*k-1))
    # |R| <= 4^40/40! for both series, less than 10^-22.
    err=bounds(-1,1)
    return x*sn+err,cs+err

def phi(x):
    return expneg(x**2/2)/SQ2PI

def Q(x):
    """Integrated 37th Taylor partial sum. x in [0,3]."""
    x=convert(x)
    ok(0<=x and x<=3)
    t=x*x/2
    p=1/I(75)
    for j in range(37,0,-1):
        p=1/convert(2*j-1)-t*p/j
    # Integrated error <= 3*(9/2)^38 / (77*38!) < 10^-20.
    return (I(.5)-x*p/SQ2PI)+bounds(-100,0)
