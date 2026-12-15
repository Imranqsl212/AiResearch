"""Smallest sharp schedules for the four-versus-six decision problem."""
from fractions import Fraction
from functools import cache
from math import comb

from ..depth import design
from ..first_two import verify as small
from ..identification import score
from ..lab.adapter import check


# Column order is unrestricted, equal weights, balanced classes, both.
_FIVE_SEVEN = ("bit210", "bit210", "mix308", "full420")
_NAMES = {
    1: ("four4", "cycle5", "split5", "pair10"),
    2: ("pair8", "pair10", "pair8", "pair10"),
    3: ("half30",) * 4,
    4: ("quad60",) * 4,
    5: _FIVE_SEVEN,
    6: ("full420",) * 4,
    7: _FIVE_SEVEN,
    8: ("full420",) * 4,
}


def name(depth, balanced=False, equal=False):
    check(type(depth) is int and depth in _NAMES, "choose depth 1 through 8")
    check(type(balanced) is bool and type(equal) is bool, "constraints must be boolean")
    return _NAMES[depth][2 * balanced + equal]


def _small(blocks, masses):
    for block, (low, high) in zip(blocks, masses, strict=True):
        if low:
            yield block, low
        if high:
            yield block ^ small.ALL, high


@cache
def histories(schedule):
    """One (ten-bit word, integer mass) per distinct prompt, before panel permutation."""
    if schedule.startswith(('fixed-', 'fixedbalanced-')):
        from .fixed import words
        prefix, depth=schedule.split('-')
        return tuple((format(w, '010b')[::-1],1) for w in words(int(depth),prefix=='fixedbalanced'))
    if schedule.startswith(('even-', 'small-')):
        from .compact import words
        prefix, depth=schedule.split('-')
        return tuple((format(w, '010b')[::-1],1) for w in words(int(depth),prefix=='even'))
    if schedule in ("half30", "quad60"):
        return tuple((r["bits"], 1) for r in score.schedules()[schedule])
    if schedule in ("bit210", "mix308", "full420"):
        rows = design.schedules()[schedule].items()
    else:
        rows = {
            "four4": _small(small.FOUR, [(2, 0)] + [(0, 1)] * 3),
            "cycle5": _small(small.FIVE, [(1, 0)] * 2 + [(0, 1)] * 3),
            "split5": _small(small.FOUR, [(4, 0), (1, 1), (0, 2), (0, 2)]),
            "pair8": _small(small.FOUR, [(2, 2)] + [(1, 1)] * 3),
            "pair10": _small(small.FIVE, [(1, 1)] * 5),
        }[schedule]
    # Integer mask bit zero denotes the first position in both source constructions.
    return tuple((format(x, "010b")[::-1], w) for x, w in rows)


@cache
def _errors(rows):
    # Identical copies are inseparable by every query. Expand only inside the
    # exact tree solver, never in the request stream.
    bits = [x for x, w in rows for _ in range(w)]
    return tuple(score.adaptive(bits, [x.count("1") == 6 for x in bits])["errors"])


def majority(depth):
    """Some fixed odd majority does at least this well on every distribution."""
    k = depth if depth % 2 else depth - 1
    correct = sum(comb(6, r) * comb(4, k - r) for r in range(k // 2 + 1, k + 1))
    return Fraction(correct, comb(10, k))


def describe(depth, balanced=False, equal=False, once=False, fixed=False):
    schedule = name(depth, balanced, equal)
    check(type(once) is bool, 'one-error switch must be boolean')
    check(type(fixed) is bool and (not fixed or once), '--fixed requires --one-error')
    if once:
        if fixed:
            from .fixed import identifier
        else:
            from .compact import identifier
        schedule = identifier(depth,balanced)
    rows = histories(schedule)
    check(len(dict(rows)) == len(rows) and all(
        len(x) == 10 and set(x) == {"0", "1"} and x.count("1") in (4, 6)
        and type(w) is int and w > 0 for x, w in rows), "invalid history design")
    mass = sum(w for _, w in rows)
    low = sum(w for x, w in rows if x.count("1") == 4)
    check(not balanced or 2 * low == mass, "unequal class probabilities")
    check(not equal or len({w for _, w in rows}) == 1, "unequal weights")
    ceiling = mass - _errors(rows)[depth]
    extra={}
    if fixed:
        from .fixed import loss
        check(mass==len(rows) and loss(rows,depth)==1, "fixed projection check failed")
        extra.update(fixed_ceiling_mass=mass-1,adaptive_perfect_depth=_errors(rows).index(0))
    elif once:
        check(ceiling == mass-1 and mass == len(rows), "incorrect single-error schedule")
    else:
        check(Fraction(ceiling, mass) == majority(depth), "schedule misses the sharp bound")
    return dict(depth=depth, schedule=schedule, balanced_required=balanced, equal_required=equal,
                prompts=len(rows), mass=mass, low_mass=low, high_mass=mass - low,
                adaptive_ceiling_mass=ceiling,**extra)


def table():
    """JSON-ready minimum supports and exact agreement fractions, one row per depth."""
    result = []
    for depth in _NAMES:
        sizes = {key: describe(depth, balanced, equal)["prompts"]
                 for key, balanced, equal in (("any", False, False), ("equal", False, True),
                                             ("balanced", True, False), ("both", True, True))}
        bound = majority(depth)
        result.append(dict(depth=depth, ceiling=[bound.numerator, bound.denominator], **sizes))
    return result
