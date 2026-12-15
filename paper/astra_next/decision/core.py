"""Risk, information value and dual grading. All arithmetic is exact."""

from dataclasses import dataclass
from fractions import Fraction as F
from typing import NamedTuple


def _number(value):
    if type(value) not in (int, F) or value < 0:
        raise ValueError("expected a nonnegative integer or Fraction")
    return F(value)


def _prob(value):
    if _number(value) > 1:
        raise ValueError("probability above one")
    return F(value)


def _label(value):
    if value not in ("A", "B"):
        raise ValueError("expected A or B")
    return value


def observe(prior, q, producer):
    """Return event mass and P(target=A | producer). None marks an impossible event."""
    p, q = _prob(prior), _prob(q)
    likelihood_a = q if _label(producer) == "A" else 1 - q
    mass = p * likelihood_a + (1 - p) * (1 - likelihood_a)
    return mass, (p * likelihood_a / mass if mass else None)


def _counts(matches, n):
    if type(matches) is not int or type(n) is not int or not 0 <= matches <= n:
        raise ValueError("invalid match count or sample size")


def deck_rates(matches, shown, size=10):
    """All possible fresh-draw rates after arbitrary omission from a finite deck."""
    _counts(matches, shown)
    _counts(shown, size)
    if not size:
        raise ValueError("empty deck")
    return tuple(F(matches + i, size) for i in range(size - shown + 1))


def predictive(matches, n, alpha=1, beta=1, retained=1, reset=F(1, 2)):
    """Beta-Bernoulli prediction with pre-observation regime persistence."""
    _counts(matches, n)
    a, b = _number(alpha), _number(beta)
    if not a or not b:
        raise ValueError("prior shapes must be positive")
    h = _prob(retained)
    return h * (matches + a) / (n + a + b) + (1 - h) * _prob(reset)


def replies(availability=1, reliability=1):
    """Columns condition on working/faulty. Rows are 'same', 'other', silence."""
    a, r = _prob(availability), _prob(reliability)
    return ((a * r, a * (1 - r)), (a * (1 - r), a * r), (1 - a, 1 - a))


class Plan(NamedTuple):
    keep: F
    edit: F
    ask: F
    value: F
    immediate: str
    optimal: str
    continuation: tuple


@dataclass(frozen=True)
class Editor:
    """One attempt. Residual probability produces a file satisfying neither suite."""

    same: F = 0
    other: F = 1
    rejected: F = 0
    fallback: bool = False
    regression: F = 1
    miss: F = 1
    overhead: F = 0

    def __post_init__(self):
        if type(self.fallback) is not bool:
            raise ValueError("fallback must be boolean")
        _prob(_prob(self.same) + _prob(self.other) + _prob(self.rejected))
        for cost in (self.regression, self.miss, self.overhead):
            _number(cost)

    @property
    def gains(self):
        """Net reduction on a faulty start and net increase on a working start."""
        retained = self.same + (self.rejected if self.fallback else 0)
        return (F(self.miss * self.other - self.overhead),
                F(self.regression * (1 - retained) + self.overhead))

    @property
    def threshold(self):
        """Edit exactly below this working-start probability. KEEP wins ties."""
        gain, harm = self.gains
        return gain / (gain + harm) if gain > 0 else F(0)

    def ask_band(self, price, availability=1):
        """Open interval where a perfect answer with independent availability wins."""
        price, a = _number(price), _prob(availability)
        gain, harm = self.gains
        if not a or gain <= 0 or not harm:
            return None
        lo, hi = price / (a * harm), 1 - price / (a * gain)
        return (lo, hi) if lo < hi else None

    def solve(self, working, price, channel):
        """One question. A likelihood pair per reply, including any silence."""
        w, price = _prob(working), _number(price)
        likelihood = tuple((_prob(x), _prob(y)) for x, y in channel)
        if tuple(map(sum, zip(*likelihood))) != (1, 1):
            raise ValueError("each state must give total reply probability one")
        gain, harm = self.gains
        good, bad = (1 - w) * gain, w * harm
        keep = (1 - w) * self.miss
        edit = keep - good + bad
        immediate = "EDIT" if edit < keep else "KEEP"
        after = keep
        continuation = []
        for x, y in likelihood:
            improvement = good * y - bad * x
            after -= max(0, improvement)
            action = "EDIT" if improvement > 0 else "KEEP"
            continuation.append(action if w * x + (1 - w) * y else None)
        value = min(keep, edit) - after
        return Plan(keep, edit, after + price, value, immediate,
                    "ASK" if value > price else immediate, tuple(continuation))


def grade(pass_a, pass_b):
    """Encode the two complete test results of a single deployed artifact."""
    if type(pass_a) is not bool or type(pass_b) is not bool or (pass_a and pass_b):
        raise ValueError("expected disjoint Boolean grades")
    return "A" if pass_a else "B" if pass_b else "neither"


class Score(NamedTuple):
    """All fields are additive masses or losses. Divide only after weighting."""

    working: F
    preserved: F
    repaired: F
    rejected: F
    neither: F
    loss: F
    oracle: F
    selection_low: F
    selection_high: F

    @property
    def success(self):
        return self.preserved + self.repaired

    @property
    def preservation(self):
        return self.preserved / self.working if self.working else None

    @property
    def repair(self):
        return self.repaired / (1 - self.working) if self.working < 1 else None

    @property
    def execution_bounds(self):
        excess = self.loss - self.oracle
        return excess - self.selection_high, excess - self.selection_low


def score(working, start, result, *, regression=1, miss=1, fallback=False):
    """Score a realized behavior against both possible targets, before action fees."""
    w = _prob(working)
    _label(start)
    if result not in ("A", "B", "neither", "rejected") or type(fallback) is not bool:
        raise ValueError("unknown result or fallback")
    rejected = result == "rejected"
    deployed = start if rejected and fallback else result
    same = deployed == start
    other = deployed in ("A", "B") and not same
    g, m = w * _number(regression), (1 - w) * _number(miss)
    loss, oracle = (0 if same else g) + (0 if other else m), min(g, m)
    low, high = (loss - oracle,) * 2 if same or other else (F(0), abs(g - m))
    return Score(w, w * same, (1 - w) * other, F(rejected), F(result == "neither"),
                 loss, oracle, low, high)


def mix(weighted):
    """Pool (weight, Score) pairs with predeclared weights summing to one."""
    totals = [F(0)] * len(Score._fields)
    mass = F(0)
    for weight, row in weighted:
        if not isinstance(row, Score):
            raise ValueError("expected a Score")
        weight = _prob(weight)
        mass += weight
        totals = [x + weight * y for x, y in zip(totals, row, strict=True)]
    if mass != 1:
        raise ValueError("weights must sum to one")
    return Score(*totals)


def crossed(prior, q, start, by_producer, **scoring):
    """Standardize two producer rows to their mechanism masses, including zeroes."""
    _label(start)
    if set(by_producer) != {"A", "B"}:
        raise ValueError("one entry required per producer")
    rows = []
    for producer in ("A", "B"):
        mass, posterior = observe(prior, q, producer)
        result = by_producer[producer]
        if not mass:
            if result is not None:
                raise ValueError("use None for an impossible event")
            continue
        w = posterior if start == "A" else 1 - posterior
        rows.append((mass, score(w, start, result, **scoring)))
    return mix(rows)


def frontier(preservation_weight, repair_weight, *, four=False):
    """Sharp maximum weighted preservation + repair per balanced quad60 block."""
    if type(four) is not bool:
        raise ValueError("four must be boolean")
    lo, hi = sorted((_number(preservation_weight), _number(repair_weight)))
    if not four:
        return max(hi, F(3, 5) * (hi + lo))
    return hi + (4 * max(0, 6 * lo - 4 * hi) + max(0, 11 * lo - 9 * hi)) / F(150)
