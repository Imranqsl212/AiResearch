"""Calendar and missingness calculations only. No permissions or launch capability."""
from datetime import datetime, timezone
from fractions import Fraction as F

UTC = timezone.utc
# Exclusive end points. Registration receipts are distinct from these proposals.
WINDOWS = {
    'events': ('2026-01-01', '2026-12-01'),
    'A': ('2027-01-01', '2027-01-18'),
    'staff': ('2027-01-18', '2027-02-01'),
    'acquire': ('2027-02-01', '2027-02-15'),
    'review': ('2027-02-15', '2027-03-01'),
    'oracles': ('2027-03-01', '2027-03-15'),
    'B': ('2027-03-15', '2027-03-22'),
    'requests': ('2027-03-22', '2027-03-25'),
    'tests': ('2027-03-25', '2027-03-29'),
    'impact': ('2027-03-29', '2027-04-12'),
    'analysis': ('2027-04-12', '2027-04-19'),
}


def window(stage):
    return tuple(datetime.fromisoformat(t).replace(tzinfo=UTC) for t in WINDOWS[stage])


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def utc(t):
    require(type(t) is datetime and t.utcoffset() is not None, "timezone required")
    return t.astimezone(UTC)


def check_stage(stage, when):
    lo, hi = window(stage)
    require(lo <= utc(when) < hi, "outside " + stage)


def receipt(stage, *, submitted, approved, public, verified):
    """Return time of the last milestone for a synthetic or documented receipt.

    Both availability and approval must be observed, ordering can vary.
    This checks chronology only and can never attest an approval.
    """
    require(stage in ('A','B'), 'unknown commitment')
    s, a, p, v = map(utc,(submitted,approved,public,verified))
    require(s <= min(a,p) and max(a,p) <= v, 'receipt order')
    for t in (s, a, p, v):
        check_stage(stage, t)
    return v


def frame(approved):
    """Argument is the later verified A milestone, not the original OSF date."""
    check_stage("A", approved)
    return window("events")


def verify_sequence(events):
    """Temporal audit of completed stages. Absence of a gate is not a success.

    A and B are verified receipt times. Other values are the timestamps of
    final lock of each named ledger. The caller must also check every action.
    """
    stages = list(WINDOWS)[1:]
    require(type(events) is dict and set(events) == set(stages), 'incomplete stage ledger')
    for name in stages:
        check_stage(name, events[name])
    return tuple(stages)


def unobserved_envelope(total, absent, observed_sum):
    """Illustration for completely unknown tasks only, never a substitute for
    the tighter shared-file enumeration in estimands.py on partially observed tasks.
    """
    require(type(total) is int and type(absent) is int and 0 <= absent <= total <= 30
            and type(observed_sum) in (int, F) and abs(observed_sum) <= total-absent,
            'impossible observed task total')
    if not total:
        return None
    return (F(observed_sum-absent,total), F(observed_sum+absent,total))
