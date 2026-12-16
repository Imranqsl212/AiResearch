"""Exact decision rules for a mandatory KEEP on silence. Units are one failed delivery."""
from fractions import Fraction as F

KEEP = (F(1),F(0),F(0))
SWITCH = (F(0),F(1),F(0))
ASK = (F(0),F(0),F(1))
TICKETS = {"repair":(1,1), "retain":(0,0), "fail":(0,1)}


def inputs(b,a,c,p=1,d=1):
    if not (0<=b<=1 and 0<=a<=1 and c>=0 and 0<=p<=d<=1):
        raise ValueError("Impossible operating point")
    return tuple(map(F,(b,a,c,p,d)))


def decision(b,a,c,p=1,d=1):
    """Perfect ticket by default. Match the original threshold tie convention."""
    b,a,c,p,d = inputs(b,a,c,p,d)
    direct = b*p-(1-b)*d
    query = a*b*p-c
    if query >= max(0,direct):
        return ASK
    return SWITCH if direct>0 else KEEP


def interval(a,c,p,d):
    """Open interval of faulty-start probabilities with strictly beneficial ASK."""
    _,a,c,p,d = inputs(0,a,c,p,d)
    if a*p==0 or c>=a*p*d/(d+p):
        return None
    low = c/(a*p)
    high = (d-c)/(d+(1-a)*p)
    if not low < high:
        raise AssertionError("Interval proof")
    return low,high


def regret(plan,b,a,c):
    b,a,c,_,_ = inputs(b,a,c)
    k,x,y = map(F,plan)
    if min(k,x,y)<0 or k+x+y!=1:
        raise ValueError("Invalid decision mixture")
    s,q = 2*b-1,a*b-c
    return max(max(0,s,q)-s*x-q*y, (1-b)*x+c*y)


def minimax(b,a,c):
    """One optimal lottery. Prefer fewer questions if the costs per unit tie."""
    b,a,c,_,_ = inputs(b,a,c)
    v = max(F(0),2*b-1,a*b-c)
    if not v:
        return KEEP
    h = v/b
    if c>=a*(1-b):
        return 1-h,h,F(0)
    if h<=a:
        return 1-h/a,F(0),h/a
    return F(0),(h-a)/(1-a),(1-h)/(1-a)


def behavior(plan,b,a,c,kind):
    """Expected mass per decision. No actual draws or counterfactual model calls."""
    b,a,c,p,d = inputs(b,a,c,*TICKETS[kind])
    k,x,y = map(F,plan)
    if min(k,x,y)<0 or k+x+y!=1:
        raise ValueError("Invalid decision mixture")
    kept, repaired = (1-b)*(1-x*d), (x+a*y)*b*p
    return dict(questions=y, informative=y*a, orders=x+y*a*b, working=1-b, faulty=b,
                kept=kept, repaired=repaired, fee=c*y, loss=1-kept-repaired+c*y)


def ticket_policy(b,a,c,kind):
    return decision(b,a,c,*TICKETS[kind])


def fit(tickets,owners,held):
    """Leave all projects of the test owner out. Weight remaining owners equally."""
    if held not in owners.values() or len(set(owners.values()))<2:
        raise ValueError("Need at least two owners")
    out = []
    for owner in sorted(set(owners.values())-{held}):
        keys = [(uid,s) for uid,o in owners.items() if o==owner for s in (0,1)]
        out.append(tuple(F(sum(TICKETS[tickets[k]][j] for k in keys),len(keys)) for j in range(2)))
    return tuple(sum(r)/len(r) for r in zip(*out))


def shared(offers,weights=None):
    """Minimax *average* regret for an unseen ticket reused across known decisions.

    Each lower hull starts at KEEP, can contain ASK, and ends at SWITCH.
    Segments are sorted by cost per unit of repair exposure.
    """
    offers = [inputs(*xyz)[:3] for xyz in offers]
    weights = [F(1)]*len(offers) if weights is None else list(map(F,weights))
    if not offers or len(weights)!=len(offers) or min(weights)<=0:
        raise ValueError("Expected positive weights for each decision")
    total = sum(weights)
    target = F(0)
    edges = []
    mixtures = [KEEP]*len(offers)
    for i,((b,a,c),mass) in enumerate(zip(offers,weights,strict=True)):
        target += mass*max(0,2*b-1,a*b-c)
        if b==0:
            continue
        if c>=a*(1-b):
            edges.append(((1-b)/b,i,0,b*mass,SWITCH))
        else:
            edges.append((c/(a*b),i,0,a*b*mass,ASK))
            if a<1:
                edges.append(((1-b-c)/((1-a)*b),i,1,(1-a)*b*mass,SWITCH))
    remaining,cost,t = target,F(0),F(0)
    for slope,i,_,volume,act in sorted(edges):
        if remaining==0:
            break
        take = min(remaining,volume)
        t = slope
        cost += slope*take
        remaining -= take
        mixtures[i] = tuple(u+(v-u)*take/volume for u,v in zip(mixtures[i],act))
    if remaining or not 0<=t<=1:
        raise AssertionError("Active marginal cost is not a ticket probability")
    # A distribution t on R and 1-t on F must certify the same lower bound.
    lower = t*target
    for (b,a,c),mass in zip(offers,weights):
        lower += mass*min(0,1-b-t*b,c-t*a*b)
    if lower!=cost:
        raise AssertionError("Primal and dual regrets disagree")
    for kind in TICKETS:
        incurred = F(0)
        for (b,a,c),mass,plan in zip(offers,weights,mixtures):
            best = ticket_policy(b,a,c,kind)
            incurred += mass*(behavior(plan,b,a,c,kind)["loss"]-behavior(best,b,a,c,kind)["loss"])
        if incurred>cost or (kind!="retain" and incurred!=cost):
            raise AssertionError("Uncertified ticket bound")
    return cost/total,t,mixtures
