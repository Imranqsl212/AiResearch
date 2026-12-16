"""Minimum conditional information for a binary order given a paired empirical table."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F

from ..record import check


def entropy(p):
    check(isinstance(p,F) and 0<=p<=1,"probability")
    if not p or p==1:
        return D(0)
    x = D(p.numerator)/D(p.denominator)
    return -(x*x.ln()+(1-x)*(1-x).ln())/D(2).ln()


def conditional(a,b,n,j):
    """Bits per call for retention sensitivity a and change sensitivity b on j tied pairs."""
    with localcontext() as ctx:
        ctx.prec = 55
        check(0<=a<=1 and 0<=b<=1 and n>=j>=0 and n>0,"binary channel")
        if not j or a+b==1:
            return D(0)
        cost = entropy((1-a+b)/2)-(entropy(a)+entropy(b))/2
        return cost*D(j)/D(n)


def rates(n,u,j,p,r):
    """n contexts, u switchable, j equal replies among those u. Targets are absolute counts."""
    check(all(type(x) is int for x in (n,u,j,p,r)) and n>0 and
          0<=j<=u<=n and 0<=p<=n and 0<=r<=u,"impossible target or table")
    advantage = max(0,p+r-(n+u-j))
    if advantage:
        a = F(p-n+j,j)
        b = F(r-u+j,j)
        c = F(j+advantage,2*j)
        check(min(a,b)>0 and max(a,b)<=1 and a+b==2*c,"nonzero thresholds")
    else:
        a = max(F(0),F(p-n+j,j)) if j else F(1)
        b = 1-a
        c = F(1,2)
    check((n-j)+j*a>=p and (u-j)+j*b>=r and n+u-2*j+2*j*c>=p+r,
          "target witness")
    pair = conditional(a,b,n,j)
    total = conditional(c,c,n,j)
    check(pair>=total>=0,"cost ordering")
    def witness(x,y,amount):
        return dict(preserve=str(x),repair=str(y),bits=format(amount,".10f"))
    return dict(contexts=n,switchable=u,identical_switchable=j,unassisted=n+u-j,
                perfect=n+u,extra=advantage,echo=str(F(advantage,j) if j else F(0)),
                by_endpoint=witness(a,b,pair),by_total=witness(c,c,total))
