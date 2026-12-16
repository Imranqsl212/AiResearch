"""All sign tables of each polynomial degree on two, three and four binary factors."""
from collections import Counter, deque
from functools import cache
from itertools import combinations, product

from ..record import check, digest


def domain(d):
    check(d in (2,3,4),"expected a small cube")
    return range(1<<d)


def bits(i,d):
    return tuple((i>>j)&1 for j in range(d))


def target(d):
    return sum((i.bit_count()%2)<<i for i in domain(d))


def full(d):
    return (1<<(1<<d))-1


@cache
def det(rows):
    """Cofactor expansion. All input matrices here are at most 4 by 4."""
    if not rows:
        return 1
    return sum((-1)**j*x*det(tuple(v[:j]+v[j+1:] for v in rows[1:]))
               for j,x in enumerate(rows[0]) if x)


def product_sum(x,y):
    return sum(a*b for a,b in zip(x,y,strict=True))


def linear(d):
    """Enumerate the vertices of all feasible unit-margin systems modulo recoding."""
    # An affine score can be scaled so every signed margin is at least one.
    # The full-rank system has no lines. At a vertex d+1 independent
    # constraints bind. Translate one such vertex of the input cube to 0,
    # reversing the sign of the score if necessary, so the intercept is 1.
    points = [bits(i,d) for i in domain(d)]
    initial = set()
    for rows in combinations(points[1:],d):
        t = det(rows)
        if not t:
            continue
        for values in product((-2,0),repeat=d):
            # Cramer's rule. Keep the common denominator until sign extraction.
            coeff = [det(tuple(r[:j]+(value,)+r[j+1:]
                               for r,value in zip(rows,values,strict=True))) for j in range(d)]
            scores = [t+product_sum(v,coeff) for v in points]
            if all(abs(y)>=abs(t) for y in scores):
                initial.add(sum((y*t>0)<<i for i,y in enumerate(scores)))
    out = set()
    for signs in initial:
        for offset in domain(d):
            m = sum(((signs>>(i^offset))&1)<<i for i in domain(d))
            out.update((m,m^full(d)))
    return frozenset(out)


@cache
def dual_degree_d_minus_two(d):
    """Return the sign tables possible at degree d−2 via the orthogonal complement."""
    # A desired strict sign pattern fails iff the orthogonal subspace
    # contains a nonzero vector of matching weak signs. That subspace is
    # parity times the affine functions. A nonempty pointed cone has an
    # extreme ray where d independent constraints bind.
    points = [(1,*bits(i,d)) for i in domain(d)]
    excluded = set()
    for rows in combinations(points,d):
        coeff = [(-1)**j*det(tuple(v[:j]+v[j+1:] for v in rows)) for j in range(d+1)]
        if not any(coeff):
            continue
        weak = [(-1)**i.bit_count()*product_sum(v,coeff) for i,v in enumerate(points)]
        fixed = sum((y>0)<<i for i,y in enumerate(weak))
        free = sum((y==0)<<i for i,y in enumerate(weak))
        # A zero coordinate imposes no sign constraint.
        s = free
        while True:
            code = fixed | s
            excluded.update((code,code^full(d)))
            if s==0:
                break
            s = (s-1)&free
    return frozenset(range(full(d)+1)).difference(excluded)


@cache
def family(d,k):
    check(0<=k<=d<=4 and d>=2,"unsupported degree")
    if k==0:
        return frozenset((0,full(d)))
    if k==1:
        return linear(d)
    if k==d-2:
        return dual_degree_d_minus_two(d)
    if k==d-1:
        return frozenset(range(full(d)+1)).difference((target(d),target(d)^full(d)))
    return frozenset(range(full(d)+1))


@cache
def distances(d,k):
    """Shortest number of outcome flips to any member of the class."""
    seeds = family(d,k)
    todo = deque(seeds)
    result = bytearray([255])*(full(d)+1)
    for x in seeds:
        result[x] = 0
    while todo:
        x = todo.popleft()
        for i in domain(d):
            y = x^(1<<i)
            if result[y]==255:
                result[y] = result[x]+1
                todo.append(y)
    check(255 not in result,"unreachable response")
    return bytes(result)


@cache
def omission(d):
    """Distance to any rule that ignores at least one coordinate."""
    # For a specified omitted coordinate, change exactly one end of
    # every disagreeing edge along it. Edges in that direction are disjoint.
    deltas = [1<<i for i in range(d)]
    masks = [(n,sum(1<<j for j in domain(d) if not j&n)) for n in deltas]
    return bytes(min(((x^(x>>n))&mask).bit_count() for n,mask in masks)
                 for x in range(full(d)+1))


def groups(d):
    return {**{str(k):distances(d,k) for k in range(d+1)},"omission":omission(d)}


def census(d):
    check(family(d,d-2)==dual_degree_d_minus_two(d),"dual check failed")
    catalog = groups(d)
    out = {}
    for name,table in catalog.items():
        counts = Counter(table)
        row = dict(exact=counts[0],distribution=[counts[j] for j in range(max(counts)+1)],
                   distance_sha256=digest(table),maximum=(1<<d)-table[target(d)])
        if name!="omission":
            k = int(name)
            if k:
                check(family(d,k-1)<=family(d,k),"degree nesting")
            # Pick an explicit truth table attaining the limit.
            row["attaining"] = min(family(d,k),key=lambda x:((target(d)^x).bit_count(),x))
            check(row["exact"]==len(family(d,k)),"zero set")
        out[name] = row
    # Eliminating one possible label from the target forces d−1 or less.
    check(all(catalog[str(d-1)][target(d)^(1<<i)]==0 for i in domain(d)),"one flip")
    check(out[str(d-1)]["exact"]==full(d)-1 and out["omission"]["maximum"]==1<<(d-1),"cube counts")
    return dict(bits=d,vertices=1<<d,labelings=full(d)+1,target=target(d),families=out)
