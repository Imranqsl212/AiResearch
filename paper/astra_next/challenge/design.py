"""Exact planning calculations for a private audit of history decisions."""
from fractions import Fraction as F
from functools import cache
from math import comb
from pathlib import Path

from ..record import check, dump

ALPHA = F(1,40)
POWER = F(4,5)
ALT = F(19,20)
TABLE = Path(__file__).with_name("bounds.json")
# Maximum calls, tolerated misses, initial slots that must be correct at equality.
RULES = ((11,1,3),(15,1,0),(24,2,3),(57,4,4))


def ceiling(depth):
    """Draw a word uniformly. With d distinct queries each path is exchangeable."""
    check(type(depth) is int and 1<=depth<=8,"read limit")
    return F(sum(comb(depth,j)*max(comb(10-depth,w-j) if 0<=w-j<=10-depth else 0
                                   for w in (4,6)) for j in range(depth+1)),420)


def rule(depth):
    ceiling(depth)
    return RULES[(depth-1)//2]


def decision(n,k,s,index,errors,prefix_miss):
    """Return the verdict when every way of finishing has that verdict."""
    if errors>k or (errors==k and prefix_miss):
        return "inconclusive"
    worst = errors+n-index
    if worst<k or (worst==k and not prefix_miss and index>=s):
        return "reject"
    return "continue"


def path(scores,params):
    n,k,s = params
    status = "continue"
    misses = 0
    protected = False
    for i,x in enumerate(scores,1):
        check(type(x) is bool and i<=n and status=="continue","invalid score or after stopping")
        if not x:
            misses += 1
            protected |= i<=s
        status = decision(n,k,s,i,misses,protected)
    return status


def term(n,j,p):
    return p**(n-j)*(1-p)**j


def exact(params,p):
    n,k,s = params
    return sum(comb(n,j)*term(n,j,p) for j in range(k)) + comb(n-s,k)*term(n,k,p)


@cache
def stop_cost(params,p):
    """Exact distribution at an iid planning point by aggregating live prefixes."""
    n,k,s = params
    live = {(0,False):1}
    yes = no = count = F(0)
    stop = {}
    for i in range(1,n+1):
        next_states = {}
        leave = F(0)
        for (errors,bad),mult in live.items():
            for miss in (0,1):
                j = errors+miss
                flag = bad or bool(miss and i<=s)
                state = decision(n,k,s,i,j,flag)
                if state=="continue":
                    next_states[j,flag] = next_states.get((j,flag),0)+mult
                else:
                    mass = mult*term(i,j,p)
                    leave += mass
                    if state=="reject":
                        yes += mass
                    else:
                        no += mass
        live = next_states
        if leave:
            stop[str(i)] = str(leave)
        count += i*leave
    check(not live and yes+no==1 and yes==exact(params,p),"early stop probability")
    return {"reject":str(yes),"mean_calls":str(count),"stop_mass":stop}


def fractional(n,p):
    """Fill error layers by decreasing likelihood ratio until size 1/40."""
    used = value = F(0)
    for j in range(n+1):
        a,b = term(n,j,p),term(n,j,ALT)
        count = comb(n,j)
        if used + count*a > ALPHA:
            t = (ALPHA-used)/a
            return j,t,value+t*b
        used += count*a
        value += count*b
    raise AssertionError("no boundary")


def deterministic_bound(n,p):
    """Integer upper bound for any binary-string rejection region."""
    j,t,v = fractional(n,p)
    boundary = term(n,j,ALT)/term(n,j,p)
    # Dropping any higher-ratio string loses its excess over the cutoff.
    drop = max((v-term(n,h,ALT)+boundary*term(n,h,p) for h in range(j)),default=F(0))
    # Otherwise fill as many whole boundary strings as possible.
    ratio = term(n,j+1,ALT)/term(n,j+1,p) if j<n else F(0)
    part = t-int(t)
    whole = v-part*(term(n,j,ALT)-ratio*term(n,j,p))
    return {"boundary_misses":j,"boundary_strings":str(t),"randomized":str(v),
            "omit_better":str(drop),"take_all_better":str(whole),
            "upper":str(max(drop,whole))}


def simple_horizons(p):
    """Minimum for a randomized boundary and a complete count threshold."""
    rand = perfect = None
    for n in range(1,100):
        if perfect is None and p**n<=ALPHA:
            perfect = n
        j,t,v = fractional(n,p)
        if rand is None and v>=POWER:
            rand = n
        if v-t*term(n,j,ALT)>=POWER:
            check(j>=1 and rand is not None and perfect is not None,"planning")
            return dict(randomized=rand,all_correct=perfect,threshold=n,threshold_misses=j-1)
    raise AssertionError("no planning result")


@cache
def plan(depth):
    p = ceiling(depth)
    n,k,s = params = rule(depth)
    null = stop_cost(params,p)
    alt = stop_cost(params,ALT)
    previous = deterministic_bound(n-1,p)
    check(F(null["reject"])<=ALPHA and F(alt["reject"])>=POWER,"insufficient design")
    check(F(previous["upper"])<POWER,"failed lower bound")
    return dict(p0=str(p),n=n,k=k,s=s,null=null,alternative=alt,
                predecessor=previous,**simple_horizons(p))


def verify(write=False):
    rows = {}
    for depth in range(2,9,2):
        row = plan(depth)
        check(row==plan(depth-1),"paired depths")
        a,b = row["null"],row["alternative"]
        print(depth-1,depth,row["p0"],row["n"],row["k"],row["s"],
              *(round(float(F(r[key])),7) for key in ("reject","mean_calls") for r in (a,b)),
              "previous power at most",round(float(F(row["predecessor"]["upper"])),7))
        rows[str(depth)] = row
    data = (dump({"size":str(ALPHA),"power":str(POWER),"alternative":str(ALT),
                  "by_even_depth":rows})+"\n").encode()
    if write:
        TABLE.write_bytes(data)
    check(TABLE.read_bytes()==data,"challenge table mismatch")
    return rows
