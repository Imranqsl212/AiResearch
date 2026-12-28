"""Descriptive project and linked-component resampling with exact integer weights.

The linked units can have different sizes. Summing both coordinates of each
draw avoids silently changing the weighting estimand. A missing conditional
ratio is distinct from a ratio of zero. The primary analysis is in recount.py.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from math import lcm
from random import Random
import sys

from records import require

REPS = 10000
SEED = 20261222


def percent(value):
    return None if value is None else round(float(value * 100),10)


def partition(n, groups=None):
    if groups is None:
        groups = [(i,) for i in range(n)]
    result = tuple(tuple(g) for g in groups)
    require(n > 0 and all(result) and sorted(i for g in result for i in g) == list(range(n)),
            "nonempty partition required")
    return result


def units(top, bottom, groups=None):
    """Convert two project vectors to integer pairs on a common scale."""
    require(len(top)==len(bottom) and all(type(v) in (int,F) for v in (*top,*bottom))
            and all(v>=0 for v in bottom), "invalid ratio vectors")
    groups = partition(len(top),groups)
    factor = lcm(*(q.denominator for q in (*top,*bottom)))
    return tuple((sum(int(top[i]*factor) for i in g),sum(int(bottom[i]*factor) for i in g)) for g in groups)


@lru_cache(maxsize=4)
def resamples(n):
    """Indices follow the registration. Store one byte per index."""
    require(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,11)
            and 1<=n<=256, "CPython 3.11 and a small roster required")
    rng = Random(SEED)
    return tuple(bytes(rng.randrange(n) for _ in range(n)) for _ in range(REPS))


def percentile(mass, numerator):
    require(numerator in {1,39} and all(v>0 for v in mass.values()), "invalid tail")
    threshold = numerator * sum(mass.values())
    cumulative = 0
    for point in sorted(mass):
        cumulative += mass[point]
        if 40*cumulative >= threshold:
            return point
    raise ValueError("no defined ratio")


@lru_cache(maxsize=192)
def interval(blocks):
    """Point and order statistics of the ratio of sums, preserving project pairs."""
    n = len(blocks)
    a, b = zip(*blocks)
    require(min(b) >= 0, "negative denominator")
    if sum(b)==0:
        return None,None,None,0
    distribution = Counter()
    for sample in resamples(n):
        den = sum(b[j] for j in sample)
        if den:
            distribution[F(sum(a[j] for j in sample),den)] += 1
    return (F(sum(a),sum(b)),percentile(distribution,1),percentile(distribution,39),
            sum(distribution.values()))


def estimate(top, bottom=None, groups=None):
    if bottom is None:
        bottom = (1,)*len(top)
    blocks = units(top,bottom,groups)
    mean,low,high,defined = interval(blocks)
    return dict(estimate_pct=percent(mean),low_pct=percent(low),high_pct=percent(high),
                exact=str(mean) if mean is not None else "",projects=len(top),units=len(blocks),
                defined=defined,draws=REPS)


def exact_interval(blocks):
    """Convolve sums of numerators and denominators, merging equal ratios last."""
    require(blocks and all(b>0 for a,b in blocks), "exact interval needs positive denominators")
    multiplicities = Counter(blocks)
    paths = {(0,0):1}
    for _ in blocks:
        following = Counter()
        for (a,b),mass in paths.items():
            for (u,v),mult in multiplicities.items():
                following[a+u,b+v] += mass*mult
        paths = following
    distribution = Counter()
    for (a,b),count in paths.items():
        distribution[F(a,b)] += count
    n = len(blocks)
    require(sum(distribution.values()) == n**n, "inexact mass")
    return distribution


def audit(values, groups=None):
    blocks = units(values,[1]*len(values),groups)
    theoretical = exact_interval(blocks)
    low,high = percentile(theoretical,1),percentile(theoretical,39)
    _,left,right,defined = interval(blocks)
    require(defined==REPS, "undefined simulated means")
    return dict(unit="project" if groups is None else "dependency",blocks=len(blocks),
                samples=sum(theoretical.values()),distinct=len(theoretical),
                low=str(low),high=str(high),low_pp=percent(low),high_pp=percent(high),
                simulated_low_pp=percent(left),simulated_high_pp=percent(right),
                max_absolute_shift_pp=percent(max(abs(low-left),abs(high-right))))
