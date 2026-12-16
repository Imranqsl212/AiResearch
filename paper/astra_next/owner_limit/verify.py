"""Verify the numerical bounds for the independent-owner sufficiency proof."""
from json import dumps
from math import factorial
from pathlib import Path
import sys

# Isolated Python and path-based replay both need the sibling modules.
sys.path.insert(0, str(Path(__file__).resolve().parent))
from enclose import I, UNIT, sqrt, expneg, phi, Q, PI, ok, up
from kernels import N,S,NOISE,kernels
from curves import MU,THETA,T,W,DVAL,RATIO,A,B,SHORT,null_grid,alt_grid

def basics():
    ok(UNIT < factorial(24))
    ok(4**40*UNIT < factorial(40))
    ok(3*9**38*UNIT < 100*2**38*77*factorial(38))
    ok(6*S>385)
    ok(B>0 and A+B<I(.01556))
    ok(all(x>0 and x<I(.01556) for x in RATIO))
    ok(SHORT[0]>0 and SHORT[1]>0 and SHORT[4]>0)
    ok(DVAL[4]>I(.076) and DVAL[4]<I(.077))
    ok(DVAL[0]>I(.99) and min(d.lo for d in DVAL[:4])>I(.35).hi)
    ok(I(.05)+I(.01556)*I(.20)<I(.054))
    ok(2*expneg(I(1.5))/sqrt(2*PI)<I(.18))
    ok(I(.05)*S-T[0]>I(1.25))
    ok(I(1.958)<T[1]<T[0]<I(1.961))
    ok(1+NOISE/N<I(1.001))
    ok(I(.1)+I(4.04)*I(.2)<=I(.908))
    for z in [I(.34),I(.49),I(.70)]:
        ok(1-I(.05)**2-z>1-z-I(.005))
    # Bounded-score Bernstein with the cosine noise's one-sided tail.
    a=I(1.958)-S*I(.01556)-6/S
    tail=4*(I(121)/120)**2/(3*PI**2*11**3)
    v=expneg(a*a/(2*(I(.09)+2*a/(3*S))))+tail
    ok(v<I(.025) and Q(I(1.334))>I(.025),v)
    return up(v)

def near_size():
    # g=(x^2-1)phi, l=(x^3-3x)phi on 1.955..1.993.
    x=I(1.955,1.993)
    ok(phi(I(1.955))*(I(1.955)**2-1)<I(.17))
    ok(abs(x*(3-x*x)*phi(x))<I(.13))
    ok(abs(x*(x**2-3)*phi(x))<I(.13))
    # l'=[6-(x^2-3)^2]phi
    ok(abs((6-(x**2-3)**2)*phi(x))<I(.4))
    ok((x**2-5)**2<10)
    ok(S/sqrt(I(1.001))-I(.054)*I(1.961)/(I(.795)*sqrt(I(.795)))>64)
    ok(I(1.955)/(2*I(1.001))>I(.96))
    for raw in [(.865,.26,1.986,.022,.000026),(.795,.35,1.993,.035,.000070)]:
        v,k,xmax,hbudget,dcoef=map(I,raw)
        c3=I(.17)/(385*v*sqrt(v))
        c4=I(.13)/(24*N*v*v)
        cv=I(1.5)*k*c3/v+4*c4/v
        cx=I(.13)*k/(385*v*sqrt(v))+I(.4)*2/(24*N*v*v)
        cp=2*c3+I(.864)*c4+I(.108)*cv
        ch=I(2.26)*c3+8*c4+cv
        gain=phi(xmax)-cx
        hoff=I(.96)*gain-ch-hbudget
        ok(hoff>0 and (3*c3)**2/(4*hoff)<dcoef)
        ok((64*gain-cp)*SHORT[0]>I(.006))
        ok((64*gain-cp)*SHORT[4]>I(.00029))
    ok(I(.055)+I(.02)/I(.96)<I(.08))
    bound=Q(I(1.975))+I(.17)*I(.908)/(385*I(.795)*sqrt(I(.795)))+I(.000163)
    ok(bound<I(.025))
    return up(bound)

def far_size():
    a=S*I(.01556)
    b=I(.998)
    out=[]
    for i,t in enumerate(T):
        w=1-MU[i]**2+NOISE/N
        ok(b*t/2-a*w+a*b*I(.2)/2>0)
        ok(a/sqrt(w)>I(.95))
        for r,y in [(.20,1.9674),(.34,1.993),(.49,2.056),(.70,2.28)]:
            ok((t-a*I(r))/sqrt(w-b*I(r))>I(y))
    x=I(1.9674)
    ok(phi(x+I(.95)*I(.03))>I(.053))
    v=I(.655)
    c=I(.17)/(385*v*sqrt(v))
    hcost=I(.053)*I(.95)-I(2.3)*c
    ok(hcost>0 and 3*sqrt(I(.34))<I(1.75))
    out.append(Q(x)+I(.1)*c+(I(1.75)*c)**2/(4*hcost)+I(.000285))
    for y,v,e in [(1.9959,.655,.000285),(1.993,.505,.00034),
                   (2.056,.295,.00051),(2.28,.09,.00145)]:
        out.append(Q(I(y))+I(.18)/(3*sqrt(N*I(v)))+I(e))
    ok(all(x<I(.025) for x in out),out)
    return [up(x) for x in out]

def power_errors():
    ok(I(1.25)/(2*I(1.001))>I(.6))
    ok(I(.05)*S-T[0]>I(1.75)*sqrt(I(.505)+NOISE/N))
    ok(I(.6)*(I(.08)-I(.05))>=I(.018))
    ok(Q(I(1.75))+I(.18)/(3*sqrt(N*I(.09)))+I(.00145)<Q(I(1.334)))
    ok(I(.15)*I(.018)>I(.18)/(3*sqrt(N*I(.505)))+I(.00034))
    ok(I(.00029)/DVAL[4]<I(.0061) and I(.006)/DVAL[0]<I(.0061))
    ok(I(.0061)+I(.00175)<I(.022))
    v=I(.915)
    y=I(1.25)
    h5=(y**5-10*y**3+15*y)*phi(y)
    m=(I(.1)+I(4.04)*I(.08))/v
    ok(h5*m*m/(72*N*v)+I(.00000080)<I(.0000013))
    x=I(1.25,1.382)
    ok(phi(I(1.382))>I(.15))
    ok((I(1.382)**2-1)*phi(I(1.382))<I(.15))
    ok(x*(3-x**2)*phi(I(1.25))<I(.4))
    ok(I(.108)*I(.01556)+1<I(1.002))
    ok(2*I(.01556)+1<I(2.26))
    ok(I(.108)+I(.015)<=I(.123))
    c=I(.15)/(385*v*sqrt(v))
    cost=4*c+c*I(.123)*I(1.5)*I(1.002)/v+I(.4)*I(.6)*I(.123)/(385*v*sqrt(v))
    gain=I(.6)*I(.15)-I(.022)-cost
    ok(gain>0 and (3*c)**2/(4*gain)<I(.000008))
    return alt_grid()

def verify():
    return dict(n=N, low_variance=basics(), kernel_errors=kernels(),
                null_clipped=near_size(),null_grid=null_grid(),
                null_far=far_size(),**power_errors())

if __name__=='__main__':
    print(dumps(verify(),indent=2))
