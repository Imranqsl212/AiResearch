"""SYNTHETIC DATA. Joint local, shared and storage stops before A-KG selection.

No transport or measurement code. Only the proposed ceilings and dates are read.
All per-slot work sizes and probabilities are invented, never fitted.
"""
from datetime import date
import json
from math import fsum, isfinite, isclose, prod
from pathlib import Path


TAG = "SYNTHETIC DATA"
MIB = 1 << 20
MAX_ATTEMPTS = 20_000
FRAME = 30
HERE = Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise ValueError(message)


def budget(*, retained, available, seconds, reserve=256*MIB, slack=3600):
    """Static scenario only. available is already net of unrelated disk use."""
    fields = (retained, available, seconds, reserve, slack)
    require(all(type(v) is int and v > 0 for v in fields), "positive integer resources")
    design = json.loads((HERE / "v2/design.json").read_bytes())
    cap = design["ceilings"]
    begin, end = map(date.fromisoformat, design["dates_utc_exclusive_ends"]["acquire"])
    days = (end-begin).days
    require((days, cap["frame"], cap["http_requests"], cap["retained_source_gib"])
            == (14, FRAME, MAX_ATTEMPTS, 10), "source plan changed")
    # Keep a positive margin in each dimension. Never assume a next send can run.
    room = min(available, cap["retained_source_gib"]*1024*MIB)
    return max(0, min(MAX_ATTEMPTS-1, (room-reserve)//retained,
                      (days*86400-slack)//seconds))


def mass(plan, limit, gap, keep):
    """Distribution of charges up to the cap, omitting paths with any eligible
    slot when keep = 1-yield. No global shocks in this step. No normalization.
    """
    survival = 1.0 - gap
    weights = [1.0]
    for length in plan:
        size = len(weights)
        result = [0.0] * min(size+length, limit+1)
        alive = survival ** length
        # A local gap charges its last attempt even when it occurs on L.
        # q * sum_{a=1..L} (1-q)^(a-1) weights[t-a] in constant work per t.
        running = 0.0
        for t in range(1, len(result)):
            running *= survival
            if t <= size:
                running += gap * weights[t-1]
            if t > length:
                running -= gap * alive * weights[t-length-1]
            value = running
            if t >= length:
                value += alive * keep * weights[t-length]
            require(value >= -1e-12, "probability underflow")
            result[t] = max(0.0, value)
        weights = result
    return weights


def risk(plan, limit, *, gap, shared, eligible):
    """Probability law of six exclusive dispositions for 1..30 artificial slots."""
    require(type(plan) is tuple and 1 <= len(plan) <= FRAME
            and all(type(x) is int and 0 < x <= MAX_ATTEMPTS for x in plan),
            "synthetic attempt counts")
    require(type(limit) is int and 0 <= limit <= MAX_ATTEMPTS, "attempt limit")
    require(all(type(x) in (float, int) and 0 <= x <= 1 and isfinite(x)
                for x in (gap, shared, eligible)), "rates")
    total = sum(plan)
    u = 1.0 - shared
    miss = 1.0 - eligible
    if gap == 0:
        # A deterministic number of charges cannot leave local gaps.
        intact = u**min(total, limit)
        none = intact*miss**len(plan) if total <= limit else 0.0
        return dict(shared_stop=1.0-intact, capacity_stop=intact if total > limit else 0.0,
                    complete_zero=none, zero_with_gaps=0.0,
                    complete_nonempty=intact-none if total <= limit else 0.0,
                    nonempty_with_gaps=0.0)
    if total <= limit:
        # Independent product, useful also when a large cap is inactive.
        def one(length, factor):
            active = ((1.0-gap)*u)**length
            return active*factor + gap*u*fsum(((1.0-gap)*u)**j for j in range(length))

        closure = prod(one(x, 1.0) for x in plan)
        empty = prod(one(x, miss) for x in plan)
        capped = 0.0
        clear = ((1.0-gap)*u)**total
    else:
        any_result = mass(plan, limit, gap, 1.0)
        no_match = mass(plan, limit, gap, miss)
        closure = fsum(p * u**i for i, p in enumerate(any_result))
        empty = fsum(p * u**i for i, p in enumerate(no_match))
        # A cap is hit only if there was no shared stop in the first limit sends.
        capped = (1.0 - fsum(any_result)) * u**limit
        clear = 0.0
    none = clear * miss**len(plan)
    raw = dict(shared_stop=1.0-closure-capped if shared else 0.0, capacity_stop=capped,
               complete_zero=none, zero_with_gaps=empty-none,
               complete_nonempty=clear-none, nonempty_with_gaps=closure-empty-clear+none)
    require(all(-1e-11 <= x <= 1+1e-11 for x in raw.values()), "probability bounds")
    p = {k: max(0.0, min(1.0, x)) for k, x in raw.items()}
    require(isclose(fsum(p.values()), 1.0, abs_tol=1e-11, rel_tol=0), "lost mass")
    return p


def examples():
    flat = (400,)*FRAME
    skew = (100,)*24 + (1600,)*6
    # First two fields specify local and shared hazards per send. The other
    # constants are charge size and available source allowance in MiB.
    for plan, q, g, size, space in (
            (flat, 0, 0, .5, 10240),
            (flat, .0002, 0, .5, 10240),
            (flat, .0002, .00001, .5, 10240),
            (skew, .0002, .00001, .5, 10240),
            (flat, 0, 0, 1, 10240),
            (flat, .0002, .00001, 1, 10240),
            (skew, .0002, .00001, 1, 10240),
            (flat, .0002, .00001, .5, 5120)):
        limit = budget(retained=int(size*MIB), available=space*MIB, seconds=30)
        outcomes = risk(plan, limit, gap=q, shared=g, eligible=.1)
        yield dict(work="even" if plan == flat else "uneven", gap=q, shared=g,
                   eligible=.1, charge_MiB=size, allowance_MiB=space,
                   limit=limit, probabilities=outcomes)


if __name__ == "__main__":
    print(json.dumps(dict(domain=TAG, planning_only=True, scenarios=list(examples())),
                     indent=2, allow_nan=False))
