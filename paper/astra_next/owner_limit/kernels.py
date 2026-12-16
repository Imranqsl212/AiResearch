"""Outward numerical bounds for the smoothed sum, as derived in the note."""
from enclose import I, PI, UNIT, ok, sqrt, sincos, expneg, up, interval

N=4126
S=sqrt(N)
C=I(11)/5
NOISE=I(1)/3+1/C**2

def window(t):
    """Characteristic function of the rescaled cosine kernel, t >= 0."""
    sn,cs=sincos(t/C)
    return (1-t/(C*PI))*cs+sn/PI

def low(v, r=None):
    """Integral error below .25 and comparison-tail error above .25."""
    v=I(v)
    M=N*v
    p=I(.48)
    J=[sqrt(PI/p)/2, 1/(2*p)]
    for j in range(2,9):
        J.append((j-1)*J[j-2]/(2*p))
    k=2 if v>=I(2)/3 else 4
    u=M/32
    if r is None:
        m=2
        e=(k*J[3]/24+(J[4]/4+J[2]*I(.016))/sqrt(M)+I(m*m)/9)/(PI*M)
        extra=I(0)
    else:
        r=I(r)
        ok(1-r-I(.054)**2>v)
        ok(5-4*v-3*v*v<0)
        k3=I(.1)+I(4.04)*r
        m=k3/v
        m5=(I(.216)+4*(1-v)+32*r+10*(k3+2*(1-v)))/v
        e=((J[4]*m5/120+J[2]*I(.016)+J[6]*m*k/144+
            J[8]*m**3/1296)/sqrt(M)+(I(.22)*J[5]+J[7]*k*k/1152)/M)/(PI*M)
        extra=k*(1+u)/12+m*m*(u*u+2*u+2)/18
    return e+expneg(u)*(16+8*(1+u)/3+extra)/(M*PI)

def high_grid():
    """Bound |sin t| C(t/2.2)/(pi t^2) on three nested ranges.
    C is positive decreasing and |sin| is 1-Lipschitz.
    """
    for a,b,lim in [(PI-I(.25),PI-I(.20),I(.00445)),
                    (PI-I(.20),2*PI-I(.25),I(.0034)),
                    (2*PI-I(.25),C*PI,I(.000018))]:
        for j in range(1000):
            t=a+I(j)/200
            if t>b: break
            w=abs(sincos(t-PI)[0]) if t<2*PI else abs(sincos(t-2*PI)[0])
            bound=(w+I(.005))*window(t)/(PI*t*t)
            ok(bound<lim,(t,bound,lim))
        else: raise ArithmeticError("grid did not finish")

def high(v, radius):
    """Jensen over pair distances, using two peak neighborhoods."""
    M=N*I(v)
    r=I(radius)
    sn=sincos(r)[0]
    cap=I(.0034) if r<=I(.20) else I(.00445)
    area=sqrt(2*PI/M)*r/sn
    return (cap+I(.000018))*area+I(1.1)*expneg(M*sn*sn/2)

def near_high():
    """High-frequency constants for V>=.865 with all seven score values."""
    m=N*I(.865)
    R=I(.09)
    sn=sincos(R)[0]
    a=m*(sn/R)**2
    e=I(1.1)*expneg(m*sn*sn/2)
    area=sqrt(2*PI/a)
    d=(1+I(.96110))/2
    def peak(j,x):
        tau=j*PI/x
        z=tau-R
        return window(z)/(PI*z*z)*(abs(tau-j*PI)*area+2/a)
    ok(peak(1,1)+peak(2,1)+e<I(.000009))
    ok(peak(1,d)+peak(2,d)+e<I(.000044))
    ok(I(.0034)*area+e<I(.000145))
    ok(2*PI/I(.903)-R>C*PI or
       (I(.0034)+I(.000018))*area+e<I(.000145))
    ok(PI/I(.507)-R>2*PI-I(.25))
    ok(I(.000018)*area+e<I(.000009))

    # Jensen bound on the full characteristic function if P>.31 or h>.003.
    for d,dk,t1,t2 in [(I(1.806),I(.000145),I(.000271),I(.00026)),
                        (I(1.962),I(.000044),I(.000083),I(.00008))]:
        scale=(dk-I(.000009))*d*d/(2*I(.865))
        ok(scale<t2 and scale*I(1.054)<t1,(scale,scale*I(1.054)))
    j=I(.00026)**2+I(.00008)**2
    ok(j/(4*I(.022))<I(.000001))
    # With P>=.31 use the full h budget in Young's inequality.
    slope=I(.000478)/(I(.35)-I(.076))
    off=I(.000010)-I(.000207)*I(.31)-slope*I(.076)*I(.31)
    ok(slope<I(.00175) and off<-I(.000095),(slope,off))
    # If h>=.003, keep .018 h and use only .004 h.
    z=I(.000095)/I(.00175)
    ok(I(.000009)+j*I(.31)/(4*I(.004))+I(.000271)*z/I(.35)<I(.018)*I(.003))
    ok(I(.000271)/I(.35)<I(.00175))

    # Direct peak bounds when h<=.003 and P<=.31.
    ok((1-I(.054)**2)/2>I(.498))
    ok(I(1.054)+I(.045)<I(1.1))
    ok(I(.5)+1/(4*I(.045))<7)
    ok(I(.498)-I(1.1)*I(.31)-7*I(.003)>I(.135))
    for z in map(I,[.37330,.6097436,.80545585]):
        angle=(1-z)*PI/2-(1+z)*R/2
        ok(2*sincos(angle)[0]**2>I(.28)*(1-z*z))
    ok((I(.3733)-I(.054))/(1+I(.3733))>I(.23))
    ok(1/(1+I(.3733))<I(.73))
    ok((I(.3733)-I(.0135))/(1+I(.3733))<I(.27))
    ok(I(.28)*I(.27)<I(.076))
    ok((I(.28)*I(.73))**2/(4*(I(.28)*I(.23)-I(.047)))<I(.61))
    for j,r,lim in [(1,R,.00000345),(1,I(.25),.0000043),(2,I(.25),.0000000145)]:
        t=j*PI-r
        ok(window(t)/(PI*t*t*N)*(r/sincos(r)[0])**2<I(lim))
    b=I(.135)
    p=I(.246)
    foot=I(.498)
    L=I(1.1)/I(.35)
    ok(foot-L*I(.08)>p)
    cmain=I(.00000345)
    cwide=I(.0000043)
    c2=I(.0000000145)
    q=N*(sincos(I(.25))[0]/I(.25))**2*R**2
    def wide(x):
        return (cwide*expneg(q*x)+c2)/x
    other=I(1.1)*expneg(N*b*sincos(I(.25))[0]**2)
    ok(wide(p)+other<I(.0000001))
    ok(cmain/b+wide(b)+other<I(.00175)*I(.08)-I(.000095))
    ok(cmain/foot<I(.0000071) and N*I(.047)-L/p>180)
    coeff_B=cmain/(b*p)+(cwide*expneg(q*b)*(1+q*b)+c2)/b**2
    coeff_E=I(.033)
    ok(cmain*N/(foot-L*I(.02))<coeff_E)
    ok(cmain/(p*I(.047)*I(.02))<coeff_E)
    ok(coeff_B*7+coeff_E*I(.61)<I(.022))
    ok(coeff_B*I(1.1)+coeff_E*I(.076)+I(.0000071)*180<I(.006))
    ok(coeff_B*I(1.1)+I(.0000071)*180*I(.077)<I(.00029))

def kernels():
    ok(I(1)/15+I(1)/6+I(1)/93<I(.25))
    ok(I(16)/720+I(4)/24*(1+I(1)/12)/2+I(4)/72+I(1)/I(23)<I(.22))
    ok(I(1)/288+1/(3*PI*C**3)+1/(32*C**4)<I(.016))
    ok((sincos(I(.25))[0]/I(.25))**2>I(.96))
    ok(expneg(I(1.1)*PI)<1/(4*C*PI))
    high_grid()
    near_high()
    out={}
    for v,radius,lim in [(.795,.125,.00016),(.655,.15,.000175),(.505,.16,.00020),
            (.295,.20,.00027),(.09,.25,.00065)]:
        e=high(v,radius)
        ok(e<I(lim),(v,e,lim))
        out['high at '+str(v)]=up(e)
    for v,r,lim in [(.915,.08,.00000080),(.865,.13,.0000015),(.795,.20,.000003),
        (.655,None,.000110),(.505,None,.00014),(.295,None,.00024),(.09,None,.00080)]:
        e=low(v,r)
        ok(e<I(lim),(v,e,lim))
        out['low at '+str(v)]=up(e)
    return out

if __name__=='__main__':
    print(kernels())
