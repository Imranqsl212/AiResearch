"""Rational geometry in x = q6 and y = q9. No fitting or numerical tolerance."""
from fractions import Fraction as F
from itertools import combinations
from typing import NamedTuple

HALF = F(1, 2)
BASE = F(3, 5), F(9, 10)
CHANCE = HALF, HALF
GAIN = F(1, 20)
MARGINS = (F(1, 20), F(1, 40))


class Form(NamedTuple):
    intercept: F
    q6: F
    q9: F

    def at(self, xy):
        x, y = xy
        return self.intercept + self.q6*x + self.q9*y

    def minus(self, value):
        return self._replace(intercept=self.intercept-value)

    def negate(self):
        return Form(*(-c for c in self))


# All half-spaces are >= 0 unless explicitly strict.
TRIANGLE = (Form(-HALF, 1, 0), Form(0, -1, 1), Form(1, 0, -1))
# Max-coordinate distance is affine in each sector between these lines.
KINKS = (Form(BASE[1]-BASE[0], 1, -1), Form(-sum(BASE), 1, 1))


def crossings(lines):
    for u,v in combinations(lines, 2):
        det = u.q6*v.q9-u.q9*v.q6
        if det:
            yield (F(u.q9*v.intercept-v.q9*u.intercept, det),
                   F(v.q6*u.intercept-u.q6*v.intercept, det))


def within(point, constraints):
    return all(h.at(point) >= 0 for h in constraints)


def vertices(closed):
    lines = TRIANGLE + tuple(closed)
    return sorted({z for z in crossings(lines) if within(z, lines)})


def distance(z):
    return max(abs(a-b) for a,b in zip(z, BASE, strict=True))


def nearest(closed, strict=None):
    """Infimum distance to joint half-spaces, at most one strict boundary.

    The sorted intersections include all vertices of the closure cut by the
    distance sectors, also if the feasible set is a segment or point.
    """
    all_constraints = tuple(closed) + (() if strict is None else (strict,))
    lines = TRIANGLE + all_constraints
    pts = sorted({z for z in crossings(lines+KINKS) if within(z, lines)})
    legal = [z for z in pts if strict is None or strict.at(z) > 0]
    if not legal:
        return None
    inf = min(map(distance, pts))
    witness = min(legal, key=distance)
    if distance(witness) == inf:
        return dict(radius=inf, attained=True, boundary=witness)
    return dict(radius=inf, attained=False, boundary=min(pts, key=distance), toward=witness)


def path_pass(p, r, margin):
    """Closed or half-open subset of rho in [0,1], from BASE toward CHANCE."""
    lo, hi = F(0), F(1)
    lo_closed = hi_closed = True
    for h, strict in [(p.minus(GAIN),False), (r.minus(-margin),True)]:
        value = h.at(BASE)
        slope = h.at(CHANCE)-value
        if not slope:
            if value < 0 or (strict and value == 0):
                return None
            continue
        cut = -value/slope
        if slope>0 and cut>=lo:
            lo_closed = not strict and (cut>lo or lo_closed)
            lo = cut
        if slope<0 and cut<=hi:
            hi_closed = not strict and (cut<hi or hi_closed)
            hi = cut
    if lo>hi or (lo==hi and not (lo_closed and hi_closed)):
        return None
    return dict(lower=lo, include_lower=lo_closed, upper=hi, include_upper=hi_closed)


def passes_at(p, r, margin, z):
    return p.at(z) >= GAIN and r.at(z) > -margin


def assess(p, r, margin):
    """Joint region, nearest status change, and exact chance-mixture interval."""
    preserve, repair = p.minus(GAIN), r.minus(-margin)
    meet = nearest([preserve], repair)
    # Failure is a union. Ties prefer a boundary that already changes status.
    failures = [nearest([], preserve.negate()), nearest([repair.negate()])]
    miss = min((d for d in failures if d is not None),
               key=lambda d:(d["radius"],not d["attained"],d["boundary"]), default=None)
    passes = passes_at(p,r,margin,BASE)
    flip = miss if passes else meet
    if flip:
        for name in ("boundary", "toward"):
            if name in flip:
                z = flip[name]
                changed = passes_at(p,r,margin,z) != passes
                if changed != (flip["attained"] or name=="toward"):
                    raise ValueError("invalid change certificate")
                flip[name+"_delta"] = (p.at(z),r.at(z))
    return dict(nominal_pass=passes, possible=meet is not None, all_pass=miss is None,
                pass_closure_vertices=vertices([preserve,repair]) if meet else [],
                nearest_status_change=flip, chance_path_pass=path_pass(p,r,margin))
