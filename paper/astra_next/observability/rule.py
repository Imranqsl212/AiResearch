"""Reason on a displayed trace before using it to veto a candidate."""
from enum import Enum
from fractions import Fraction as F
from math import comb

from ..deploy.rules import equal


class Relation(Enum):
    UNKNOWN = "undetermined"
    SHARED = "same return"
    DISTINGUISHES = "different returns"


def compatible(installed, shown, proposed, relation=Relation.UNKNOWN):
    """Can proposed be the other return on this input? All are successful JSON.
    Relation is a certified fact about both allowed programs at this input.
    """
    if type(relation) is not Relation:
        raise ValueError("unknown relation")
    if relation is Relation.SHARED and not equal(installed,shown):
        raise ValueError("the display contradicts a certified shared return")
    if not equal(installed,shown):
        return equal(proposed,shown)
    if relation is Relation.UNKNOWN:
        return True
    return (relation is Relation.SHARED)==equal(proposed,installed)


def units(n,d):
    if type(n) is not int or type(d) is not int or not 0<=d<=n:
        raise ValueError("require 0 <= D <= N")


def price(x):
    if type(x) not in (F,int) or x<0:
        raise ValueError("use a nonnegative integer or Fraction")
    return F(x)


def miss(n,d,k):
    """Probability of missing an informative input in the first k draws."""
    units(n,d)
    if type(k) is not int or not 0<=k<=n:
        raise ValueError("invalid lookahead")
    return F(comb(n-d,k),comb(n,k))


def menu(n,d,q,probe,*,label=None,client=None):
    """Conditional costs after a shared display. q is the runner's fidelity.

    Replay uses the same producer. label gives that producer's identity.
    Client tells the true target. Missing prices remove their actions.
    """
    units(n,d)
    q = price(q)
    probe = price(probe)
    if q>1:
        raise ValueError("invalid fidelity")
    costs = {"guess":F(1,2)}
    if client is not None:
        costs["ask"] = price(client)
    residual = min(q,1-q,costs.get("ask",1))
    if label is not None:
        costs["identity"] = price(label)+residual
    if d:
        costs["replay"] = probe*F(n+1,d+1)+residual
    return costs


def schedule(n,d,q,probe,*,label=None,client=None):
    costs = menu(n,d,q,probe,label=label,client=client)
    method = min(costs,key=costs.get)
    return method,costs[method]


def horizons(n,d,q,probe,*,label=None,client=None):
    """Each entry pays for draws only through the first hit or the stated cap."""
    costs = menu(n,d,q,probe,label=label,client=client)
    fallback = min(v for k,v in costs.items() if k!="replay")
    residual = min(q,1-q,fallback)
    draws = F()
    for k in range(n+1):
        tail = miss(n,d,k)
        yield probe*draws+fallback*tail+residual*(1-tail)
        draws += tail
