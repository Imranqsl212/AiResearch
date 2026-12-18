"""Binary caller contracts. Mode and base indices are old=0, new=1. Actions are keep=0, switch=1."""
from itertools import product
import json

from paper.astra_next.record import check, dump
from ..replay.plan import CALLS, SIDES

PROJECTS = ("click","falcon","marshmallow","msgpack","peewee","pymysql","simplejson")
BOTH = (0,1)
REGIMES = (1,9)  # Tenths, symmetric runner. Use 5 for the neutral control.
FEE = 2  # Tenths of the cost of one mismatch.
POLICIES = ("fixed","signal","wrong_law","literal","follow","oppose","keep","switch",
            "ask_all","ask_fixed","ask_signal")
HINDSIGHT = ("best_fixed","best_signal","known_mode")


def historical():
    """Only calibration observations. Preserve outcomes after entry, including exceptions."""
    tables = {}
    for name,files in json.loads(CALLS.read_bytes())["records"].items():
        complete = {}
        for file,data in files.items():
            base = SIDES.index(file.removesuffix("_patch"))
            install = base ^ file.endswith("_patch")
            for call in data["calls"]:
                if call["seen"]:
                    key = base,install,call["probe"],call["choice"]
                    check(key not in complete, "duplicate calibration call")
                    complete[key] = dump(call["observation"])
        if any(all((side,k,y,c) in complete for side,k,c in product(BOTH,BOTH,(None,0,1)))
               and all(json.loads(complete[v,v,y,None])[0]=="ok" for v in BOTH) for y in BOTH):
            check(len(complete)==24,"two complete traced calibration inputs")
            tables[name] = complete
    check(sorted(tables)==list(PROJECTS),"panel changed")
    return tables


def observation(table,source,probe):
    return [table[source,source,probe,z] for z in BOTH]


def selected(table,source):
    for probe in BOTH:
        a,b = observation(table,source,probe)
        if a!=b:
            return probe
    return 0


def losses(table,source,dest,y):
    """Rows are reference modes, columns are actions on the destination."""
    return [[int(table[source,source,y,z]!=table[dest,dest^a,y,None]) for a in BOTH] for z in BOTH]


def total(matrices):
    return [[sum(matrix[z][a] for matrix in matrices) for a in BOTH] for z in BOTH]


def choose(loss,q):
    """q is posterior mass on the new reference mode in tenths. Ties retain the file."""
    cost = [(10-q)*loss[0][a]+q*loss[1][a] for a in BOTH]
    return int(cost[1]<cost[0])


def decision(loss, n, base, label, likelihood):
    """The consumer has a recovered producer or None, never the latent contract."""
    check(label in (0,1,None) and base in BOTH and 0<=likelihood<=10, "policy input")
    p = 5 if label is None else (likelihood if label else 10-likelihood)
    reveal = tuple(choose(loss,10*z) for z in BOTH)
    def ask(prior):
        best = choose(loss,prior)
        value = sum(weight*(loss[z][best]-loss[z][reveal[z]]) for z,weight in enumerate((10-prior,prior)))
        return reveal if value>FEE*n else best
    return dict(fixed=choose(loss,5),signal=choose(loss,p),wrong_law=choose(loss,10-p),
                literal=0 if p==5 else base^int(p>5),follow=0 if label is None else base^label,
                oppose=0 if label is None else 1^base^label,keep=0,switch=1,
                ask_all=reveal,ask_fixed=ask(5),ask_signal=ask(p))


def respond(rule,z):
    """A pair of contingent actions means that a perfect clarification was obtained."""
    return (rule[z],1) if isinstance(rule,(list,tuple)) else (rule,0)


def rulebook(table,s,b):
    loss = total([losses(table,s,b,y) for y in BOTH])
    probe = selected(table,s)
    plan = dict(source=s,base=b,loss=loss,probe=probe,observations=[],actions={})
    for y in BOTH:
        plan["observations"].append(observation(table,s,y))
    for q in (*REGIMES,5):
        d = plan["actions"][str(q)] = {}
        for symbol in (None,0,1):
            policies = decision(loss,2,b,symbol,q)
            check(tuple(policies)==POLICIES,"policy coverage")
            if symbol is None or q==5:
                check(policies["fixed"]==policies["signal"]==policies["wrong_law"] and
                      policies["ask_fixed"]==policies["ask_signal"],"uninformative display")
            d["?" if symbol is None else str(symbol)] = policies
    return plan


def calibrate():
    panels = historical()
    return {name:[rulebook(panels[name],s,b) for s,b in product(BOTH,repeat=2)]
            for name in PROJECTS}


def events(plan,q,probe=None,mask=False):
    """Generate four latent cases, looking up the decision only through the observable."""
    chosen = plan["probe"] if probe is None else probe
    values = plan["observations"][chosen]
    known = not mask and values[0]!=values[1]
    book = plan["actions"][str(q)]
    weight = 0
    for z,w in product(BOTH,repeat=2):
        mass = q if z==w else 10-q
        symbol = w if known else None
        choices = book[str(symbol) if known else "?"]
        weight += mass
        yield z,symbol,mass,choices
    check(weight==20, "law")
