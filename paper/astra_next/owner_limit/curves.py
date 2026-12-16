"""Scalars for the seven-value experiment and smooth interpolation checks."""
from kernels import N,S,NOISE
from enclose import I, sqrt, expneg, phi, Q, max0, interval, ok, up, lower, convert

Z=[I(z) for z in (0,.36,.60,.80,.96,1)]
W=[I(w) for w in (.0135,.37330,.6097436,.80545585,.96110,1)]
T=[I(1.960230),I(1.958513)]
MU=[I(0),I(-.05)]
THETA=[I(.05),I(0)]
DVAL=[1-w*w for w in W]
RATIO=[(w-z)/d for w,z,d in zip(W[:-1],Z,DVAL)]
B=(RATIO[3]-RATIO[2])/(W[3]-W[2])
A=RATIO[2]-B*W[2]
SHORT=[(A+B*w-a)*d for w,a,d in zip(W,RATIO,DVAL)]

class Jet:
    """Value, first derivative and second derivative on an interval."""
    def __init__(self,val,d=0,dd=0):
        self.v,self.d,self.dd=convert(val),convert(d),convert(dd)
    def __add__(self,x):
        y=jet(x)
        return Jet(self.v+y.v,self.d+y.d,self.dd+y.dd)
    __radd__=__add__
    def __neg__(self):
        return Jet(-self.v,-self.d,-self.dd)
    def __sub__(self,x):
        return self+(-jet(x))
    def __rsub__(self,x):
        return (-self)+x
    def __mul__(self,x):
        y=jet(x)
        return Jet(self.v*y.v,self.d*y.v+self.v*y.d,
                   self.dd*y.v+2*self.d*y.d+self.v*y.dd)
    __rmul__=__mul__
    def __pow__(self,n):
        if n==0:return Jet(1)
        if n==1:return self
        return self.chain(self.v**n,n*self.v**(n-1),n*(n-1)*self.v**(n-2))
    def chain(self,f,df,ddf):
        return Jet(f,df*self.d,ddf*self.d**2+df*self.dd)
    def rootinv(self):
        y=1/sqrt(self.v)
        return self.chain(y,-y/(2*self.v),3*y/(4*self.v**2))
    def density(self):
        w=phi(self.v)
        return self.chain(w,-self.v*w,(self.v**2-1)*w)
    def tail(self):
        w=phi(self.v)
        # The value component is unused in the curvature checks.
        return self.chain(I(0,1),-w,self.v*w)

def jet(x):
    return x if isinstance(x,Jet) else Jet(x)

def Kmain(b,D,L):
    return -2*b*(1-b**2)+3*b*D-L

def val0(i,D,lam):
    L=lam*D
    shift=A*D+B*L
    b=MU[i]+shift
    v=1-b**2-D+NOISE/N
    x=(T[i]-S*shift)/sqrt(v)
    K=Kmain(b,D,L)
    J=-2+8*b*b+5*D
    Y=(x**2-1)*K/(6*S*v*sqrt(v))+(x**3-3*x)*J/(24*N*v**2)
    return Q(x)+phi(x)*Y

def null_jet(i,D,lam):
    L=lam*D
    shift=D*A+L*B
    b=shift+MU[i]
    v=1-b**2-D+NOISE/N
    x=(shift*(-S)+T[i])*v.rootinv()
    K=Kmain(b,D,L)
    J=-2+8*b**2+5*D
    Y=(x**2-1)*K*(1/(6*S))*v.rootinv()**3+(x**3-3*x)*J*(1/I(24*N))*v**(-2)
    return x,K,x.tail()+x.density()*Y

def null_curvature():
    # Cover all D with strips, and the entire lambda range at once.
    for i in range(2):
        for j in range(200):
            d=I(j,j+1)/1000
            l=I(0,1)
            x,k,F=null_jet(i,Jet(d,1),Jet(l))
            G=null_jet(i,Jet(d),Jet(l,1))[2]
            ok(x.v>I(1.955))
            if j<130:
                ok(x.v<I(1.966) and abs(k.v)<I(.26),(x.v,k.v))
            else:
                ok(x.v<I(1.973) and abs(k.v)<I(.35),(x.v,k.v))
            ok(F.dd>-I(.25) and G.dd>-I(.000001),(j,F.dd,G.dd))

def maxval(seq):
    return max(seq,key=lambda x:x.hi)

def high_D(d):
    return I(.0000071)*expneg(180*d)+I(.0000001)+max0(I(.00175)*d-I(.000095))

def null_grid():
    null_curvature()
    # Ranges overlap at boundaries. Each row is a separate family of bounds.
    vals={}
    err=(I(.25)/10**6+I(.000001)/4)/8
    for i in range(2):
        tab=[[val0(i,I(j)/1000,I(l)/2) for l in range(3)] for j in range(201)]
        for lo,hi,eps in [(0,55,.00000080),(55,130,.0000015)]:
            out=maxval(maxval(tab[j])+high_D(I(j)/1000)+I(.000026)*j/1000+I(eps)
                       for j in range(lo,hi+1))+err
            ok(out<I(.025),(i,lo,out))
            vals[f"{i} D={lo}..{hi} per mille"]=up(out)
        for lo,hi,gap in [(0,125,.005),(125,200,0)]:
            out=maxval(maxval(tab[j])+I(.000070)*j/1000-I(.035)*I(gap)
                       for j in range(lo,hi+1))+err+I(.000003)+I(.00016)
            ok(out<I(.025),(i,lo,out))
            vals[f"{i} wider D={lo}..{hi} per mille"]=up(out)
    return vals

def vertex(k):
    p=I(.05)/(Z[k]+Z[5-k])
    d=p*DVAL[k]
    return [d,S*p*(W[k]-Z[k]),W[k]*d,p*int(k==4),p*int(k==0)]

def alt_jet(i):
    # D is the line coordinate. E'=q, L'=l for a line between any two vertices.
    D=Jet(I(0,.05),1)
    E=Jet(I(0,.044),I(.62,1.04))
    L=Jet(I(0,.015),I(-1,1))
    b=E*(1/S)+THETA[i]
    v=1-b**2-D+NOISE/N
    x=(E+I(.05)*S-T[i])*v.rootinv()
    K=-Kmain(b,D,L)
    density=x.density()
    correction=density*((x**2-1)*K*(1/(6*S))*v.rootinv()**3+
                        (3*x-x**3)*(1/(I(12*N)*I(.915))))
    ok(v.v>I(.947) and v.v<I(1.001))
    ok(x.v>I(1.25) and x.v<I(1.334),x.v)
    ok(correction.dd>-I(.025),correction.dd)
    # Re-express the Q curvature to avoid dependency on x' and x''.
    q=E.d
    w=-v.d
    u=x.v
    V=v.v
    main=u*q**2/V+q*w*(u**2-1)/(V*sqrt(V))+u*(u**2-3)*w*w/(4*V**2)-u*(q/S)**2/V
    ok(density.v*main>I(.025),density.v*main)

def alt_value(i,point):
    D,E,L,p96,p0=point
    b=THETA[i]+E/S
    v=1-b*b-D+NOISE/N
    x=(E+I(.05)*S-T[i])/sqrt(v)
    K=-Kmain(b,D,L)
    low=Q(x)+phi(x)*((x**2-1)*K/(6*S*v*sqrt(v))+
                    (3*x-x**3)/(I(12*N)*I(.915)))
    return low+high_D(D)+I(.00029)*p96+I(.006)*p0+I(.000008)*D+I(.0000013)

def alt_grid():
    points=[vertex(k) for k in range(6)]
    for i,p in enumerate(points):
        for t,cap in zip(p,[.05,.044,.015]):
            ok(t>=0 and t<I(cap))
        for y in points[:i]:
            q=(p[1]-y[1])/(p[0]-y[0])
            l=(p[2]-y[2])/(p[0]-y[0])
            ok(q>I(.62) and q<I(1.04) and abs(l)<1,(q,l))
    for i in range(2): alt_jet(i)
    vals=[alt_value(0,x)+alt_value(1,y) for x,y in zip(points,reversed(points))]
    ok(maxval(vals)<I(.20),maxval(vals))
    return dict(failure_vertices=[up(x) for x in vals],joint_power=lower(1-maxval(vals)))

if __name__=='__main__':
    print('A,B',A,B)
    print('penalties',SHORT)
    print(null_grid())
    print(alt_grid())
