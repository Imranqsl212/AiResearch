"""Finite, deterministic cards. All public positions use zero-based indexing."""
from dataclasses import dataclass
from ..record import check


def opposite(a):
    check(a in ("A","B"),"unknown mode")
    return "B" if a=="A" else "A"


@dataclass(frozen=True)
class Log:
    request: str
    result: str

    def __post_init__(self):
        check(len(self.request)==len(self.result)>0,"incomplete log")
        check(not set(self.request+self.result)-set("AB"),"mode alphabet")

    @property
    def n(self):
        return len(self.request)

    def group(self,request,match):
        return tuple(i for i,(a,b) in enumerate(zip(self.request,self.result))
                     if a==request and (a==b)==match)

    @property
    def matches(self):
        return sum(a==b for a,b in zip(self.request,self.result))

    @property
    def mirror(self):
        """Unobserved responses if every card follows or flips."""
        return "".join(map(opposite,self.result))

    def rectangles(self,probes=None):
        """Bounds on matches under all-A requests and under all-B requests."""
        probes = {} if probes is None else probes
        check(all(type(i) is int and 0<=i<self.n and y in ("A","B")
                  for i,y in probes.items()),"invalid probe")
        def interval(a):
            confirmed = [y for i,y in probes.items() if self.request[i]!=a]
            return (len(self.group(a,True))+confirmed.count(a),
                    self.n-len(self.group(a,False))-confirmed.count(opposite(a)))
        return interval("A"),interval("B")

    def fair(self,probes=None):
        (x,u),(y,v) = self.rectangles(probes)
        check(max(x,y)<=min(u,v),"no completion preserves a fair producer marginal")
        return max(x,y),min(u,v)

    def complete(self,count):
        """Return the second result for every card, attaining count/n on both modes."""
        lo,hi = self.fair()
        check(type(count) is int and lo<=count<=hi,"unattainable count")
        second = list(self.request)
        for a in "AB":
            k = count - len(self.group(a,True))
            for i in [i for i,b in enumerate(self.request) if a!=b][:k]:
                second[i] = a
        check(self.fair(dict(enumerate(second)))==(count,count),"construction")
        return "".join(second)

    def balanced_witness(self):
        """One pairing rule makes today's two likelihoods equal."""
        left,right = [[i for i,b in enumerate(self.request) if a==b] for a in "AB"]
        check(len(left)==len(right),"need equal requests")
        y = list(self.mirror)
        for i,j in zip(left,right):
            y[i],y[j] = y[j],y[i]
        return "".join(y)

    def fair_plan(self,lo,hi):
        """Fewest probes to certify count in [lo,hi] if every probe agrees."""
        check(type(lo) is type(hi) is int and 0<=lo<=self.matches<=hi<=self.n,
              "must include the stipulated deck")
        x,y = self.fair()
        yes = min((self.group(a,True) for a in "AB"),key=len)
        no = min((self.group(a,False) for a in "AB"),key=len)
        probes = yes[:max(lo-x,0)] + no[:max(y-hi,0)]
        r,s = self.fair({i:self.mirror[i] for i in probes})
        check(lo<=r<=s<=hi,"insufficient certificate")
        return probes

    def certify_sign(self,tolerance):
        """Min probes for a strict sign when |#A matches − #B matches| ≤ tolerance."""
        check(type(tolerance) is int and 0<=tolerance<=self.n,"producer tolerance")
        check(self.matches*2!=self.n,"stipulated tie")
        match = 2*self.matches>self.n
        small,big = sorted([self.group(a,match) for a in "AB"],key=len)
        unrestricted = self.n+1-len(small)-len(big)
        targeted = max(0,(self.n+tolerance)//2+1-len(big))
        # A check augments the opposite request group. Its supply may run out.
        needed = min(unrestricted,targeted) if targeted<=len(small) else unrestricted
        return (small+big)[:needed]


def loss(n,match,same,price=20,replies=8):
    """Open menu in units of 1/(10n) point. Perfect reply. Silence keeps."""
    check(0<=match<=n and n>0 and 0<=replies<=10 and price>=0,"bad ticket")
    work = match if same else n-match
    keep = 100*(n-work)
    return dict(KEEP=10*keep,SWITCH=1000*work,ASK=10*n*price+(10-replies)*keep,
                LOG=10*n*price+10*keep)


def best(n,match,same):
    costs = loss(n,match,same)
    return sorted(a for a,v in costs.items() if v==min(costs.values()))


def ask_plan(log,same):
    wanted = best(log.n,log.matches,same)
    check(len(wanted)==1,"require unique nominal action")
    good = [m for m in range(log.n+1) if best(log.n,m,same)==wanted]
    check(good==list(range(min(good),max(good)+1)),"decision region")
    return log.fair_plan(min(good),max(good))


def robust(log,same):
    """Exact minimax loss in points given fair completions and a balanced request list."""
    from fractions import Fraction as F
    l,h = log.fair()
    w = F(l if same else log.n-h,log.n)
    check(2*l<=log.n<=2*h,"a fair uninformative completion is required")
    ceiling = 40-20*w
    return dict(keep_floor=w,ask_loss=ceiling,
                switch_probability=F(1,6) if w<F(1,3) else F(0),
                loss=min(ceiling,F(100,3)))
