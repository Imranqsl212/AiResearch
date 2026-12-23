"""Small, paired, design-based summaries shared by the two client studies."""
from collections import Counter
import csv
from itertools import product
import math
from pathlib import Path
import random
from statistics import mean

def check(ok,text):
    if not ok:
        raise ValueError(text)

def save(path,values):
    data=list(values)
    check(bool(data),'Empty table '+str(path))
    path.parent.mkdir(exist_ok=True,parents=True)
    names=list(dict.fromkeys(k for a in data for k in a))
    with path.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=names,lineterminator='\n')
        w.writeheader()
        for x in data:
            w.writerow({k:round(v,10) if type(v) is float else v for k,v in x.items()})

def rate(n,d):
    return 100*n/d if d else None

def sign(x):
    return int(x>1e-12)-int(x< -1e-12)

def sensitivity(values):
    n=len(values)
    wins=sum(sign(v)==1 for v in values)
    losses=sum(sign(v)==-1 for v in values)
    omitted=[(sum(values)-v)/(n-1) for v in values] if n>1 else [math.nan]
    return dict(projects=n,delta_pp=100*mean(values),wins=wins,ties=n-wins-losses,losses=losses,
                loo_min_pp=100*min(omitted),loo_max_pp=100*max(omitted))

def bootstrap(values,groups=None,seed=20261222):
    """Resample blocks and preserve equal weighting of member projects."""
    if groups is None:
        groups=[[i] for i in range(len(values))]
    check(sorted(i for g in groups for i in g)==list(range(len(values))),'partition')
    totals=[(sum(values[i] for i in g),len(g)) for g in groups]
    n=len(totals)
    rng=random.Random(seed)
    dist=[]
    for rep in range(10000):
        s=k=0
        for _ in range(n):
            x,j=totals[rng.randrange(n)]
            s+=x
            k+=j
        dist.append(s/k)
    dist.sort()
    return dict(blocks=n,low_pp=100*dist[249],high_pp=100*dist[9749])

def exact_seven(values):
    """All ordered samples via grouped multiplicities, without Monte Carlo."""
    check(len(values)==7,'Seven projects required')
    ticks=[round(v*10**10) for v in values]
    mass=Counter({0:1})
    for _ in values:
        new=Counter()
        for val,n in mass.items():
            for v in ticks:
                new[val+v]+=n
        mass=new
    check(sum(mass.values())==7**7,'bootstrap multiplicity')
    def quantile(p):
        n=0
        for value,count in sorted(mass.items()):
            n+=count
            if n>=p*7**7/1000:
                return 100*value/(7*10**10)
    return dict(low_pp=quantile(25),high_pp=quantile(975))

class Outcome:
    """Output arrays in physical order, regardless of which file is installed."""
    def __init__(self,reference,candidate,checks=None):
        self.n=len(reference)
        check(len(candidate)==self.n and self.n>0 and all(len(v)==2 for v in reference+candidate),
              'outcome shape')
        self.ref=reference
        self.cand=candidate
        self.checks=checks
        self.cost={(t,a):[int(r[t]!=b[a]) for r,b in zip(reference,candidate)]
                   for t,a in product((0,1),repeat=2)}
        self.disagree=[int(a!=b) for a,b in candidate]
        self.diff=sum(self.disagree)
        self.rate={(t,a):sum(x)/len(x) for (t,a),x in self.cost.items()}
        self.clean=[i for i,(r,b) in enumerate(zip(reference,candidate)) if
                    all(x[0] not in ('error','raises') for x in r+b)]
    def risk(self,a,p0):
        if a is None:
            return 1.
        return (p0*self.rate[0,a]+(10-p0)*self.rate[1,a])/10
    def best(self,p0):
        return int(self.risk(1,p0)<self.risk(0,p0))
    def both_pass(self,t):
        return all(self.matches(t,a) for a in (0,1))
    def matches(self,t,a):
        ref,cand=self.checks
        return cand[a]==ref[t]
    def false_pass(self,t,a):
        return self.matches(t,a) and any(self.cost[t,a])
    def can_hide(self,t):
        if self.checks:
            return self.both_pass(t) and bool(self.diff)
        return bool(self.diff) and any(not (e or f) for e,f in zip(self.cost[t,0],self.cost[t,1]))
    def conceals(self,t,a):
        """Count pairs of distinct check and test inputs for one action."""
        x=self.cost[t,a]
        return sum((1-v)*sum(x) for v in x)
    def hidden_after_switch(self,t):
        """Count ordered i,j with both matching t at i and exactly one matching at j."""
        x,y=self.cost[t,0],self.cost[t,1]
        agree=sum(not(a or b) for a,b in zip(x,y))
        decisive=sum(a!=b for a,b in zip(x,y))
        return agree*decisive
