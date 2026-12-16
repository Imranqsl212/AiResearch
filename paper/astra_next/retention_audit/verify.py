"""Exact withholding calculations. The self-test uses only synthetic inventories."""

from collections import defaultdict
from fractions import Fraction as F
from itertools import product

GAIN = F(1, 20)
TIGHT = F(1, 40)
PRESETS = tuple(F(k, 100) for k in (0, 5, 10, 20, 50, 100))


def _exact(x):
    if not isinstance(x, (int, F)):
        raise TypeError("Use integers or fractions.Fraction")
    return F(x)


def _rates(s, r):
    s, r = _exact(s), _exact(r)
    if min(s, r) < 0 or s + r > 1:
        raise ValueError("Incompatible installation and alternative rates")
    return s, r


def _signal_bins():
    # For each history k/10, cross ten possible truth tickets with ten cards.
    bins = {name: defaultdict(lambda: [0, 0]) for name in ("blind", "one_card", "full_b")}
    for k, truth, card in product((1, 4, 5, 6, 9), range(10), range(10)):
        faulty = int(truth < k)
        bins["blind"][0][faulty] += 1
        bins["one_card"][card < k][faulty] += 1
        bins["full_b"][k][faulty] += 1
    return {name: tuple(tuple(b[z]) for z in sorted(b)) for name, b in bins.items()}


def _edges(cells):
    # One acceptance probability is free. Every other probability is 0 or 1.
    for i, (dw, df) in enumerate(cells):
        rest = cells[:i] + cells[i + 1:]
        for corner in product((0, 1), repeat=len(rest)):
            w = sum(x * a for (x, _), a in zip(rest, corner))
            f = sum(y * a for (_, y), a in zip(rest, corner))
            yield w, f, dw, df


BINS = _signal_bins()
EDGES = {name: tuple(_edges(cells)) for name, cells in BINS.items()}


def bounds(s, r, P) -> dict[str, F] | None:
    """Maximum absolute expected repair at exactly P, or None if infeasible."""
    s, r = _rates(s, r)
    P = _exact(P)
    if not s <= P <= 1:
        return None
    if r == 0:  # Includes s = 1.
        return {name: F(0) for name in EDGES}
    target = 250 * (1 - P) / (1 - s)
    return {
        name: r / 250 * max(f + df * (target - w) / dw
                            for w, f, dw, df in edges if w <= target <= w + dw)
        for name, edges in EDGES.items()
    }


def expected_change(s, r, lam):
    """Signed changes in preservation and repair under uniform withholding."""
    s, r = _rates(s, r)
    lam = _exact(lam)
    if not 0 <= lam <= 1:
        raise ValueError("Invalid veto probability")
    return lam * (1 - s), -lam * r


def window(s, r, g=GAIN, m=GAIN):
    """Return (closed lower endpoint, upper endpoint, upper included) or None."""
    s, r = _rates(s, r)
    g, m = _exact(g), _exact(m)
    if g < 0 or m < 0:
        raise ValueError("Negative threshold")
    if g > 1 - s or m == 0:
        return None
    lo = g / (1 - s) if s < 1 else F(0)
    if r < m:
        return lo, F(1), True
    return (lo, m / r, False) if lo < m / r else None


def draw_probability(installed, alternative, neither, lam, g=GAIN, m=GAIN):
    """Exact probability for independent context vetoes with equal context weights."""
    counts = installed, alternative, neither
    if any(type(n) is not int or n < 0 for n in counts) or not sum(counts):
        raise ValueError("Expected a nonempty inventory of integer counts")
    lam, g, m = _exact(lam), _exact(g), _exact(m)
    if not 0 <= lam <= 1 or min(g, m) < 0:
        raise ValueError("Invalid veto probability or thresholds")
    p, q = lam.numerator, lam.denominator
    # Track unnormalized mass by (preservation gains, repairs lost).
    mass = {(0, 0): 1}
    for i in range(alternative + neither):
        updated = defaultdict(int)
        for (gained, lost), weight in mass.items():
            updated[gained, lost] += (q - p) * weight
            updated[gained + 1, lost + (i < alternative)] += p * weight
        mass = updated
    n = sum(counts)
    passing = sum(v for (x, y), v in mass.items() if x >= n * g and y < n * m)
    return F(passing, q ** (alternative + neither))


def self_test():
    assert BINS == {
        "blind": ((250, 250),),
        "one_card": ((159, 91), (91, 159)),
        "full_b": ((90, 10), (60, 40), (50, 50), (40, 60), (10, 90)),
    }
    # Independent supporting lines, including every knot and interval midpoint.
    for k in range(501):
        x = F(k, 500)
        rates = {
            "blind": x,
            "one_card": min(159 * x / 91, (68 + 91 * x) / 159),
            "full_b": min(9 * x, (3 + 15 * x) / 10, x + F(2, 5),
                          (8 + 10 * x) / 15, (8 + x) / 9),
        }
        assert bounds(0, 1, 1 - x) == rates
        assert bounds(F(2, 5), F(3, 10), 1 - F(3, 5) * x) == {
            name: value * F(3, 10) for name, value in rates.items()
        }
    assert bounds(1, 0, 1) == bounds(0, 0, GAIN) == dict.fromkeys(BINS, F(0))
    assert bounds(1, 0, 1 + GAIN) is None and bounds(GAIN, 0, 0) is None
    assert bounds(0, F(1, 2), F(1, 2))["full_b"] == F(13, 30)
    assert bounds(GAIN, TIGHT, GAIN) == dict.fromkeys(BINS, TIGHT)
    for i in range(41):
        for j in range(41 - i):
            s, r, f = F(i, 40), F(j, 40), F(40 - i - j, 40)
            for margin, test in ((GAIN, f > 0), (TIGHT, r < f)):
                interval = window(s, r, GAIN, margin)
                assert bool(interval) == (1 - s >= GAIN and test)
                for lam in PRESETS:
                    gain, change = expected_change(s, r, lam)
                    inside = interval is not None and interval[0] <= lam and (
                        lam < interval[1] or interval[2] and lam == interval[1])
                    assert inside == (gain >= GAIN and -change < margin)

    # One failure, a singleton interval, and strict ties.
    assert window(0, F(39, 40)) == (GAIN, F(2, 39), False)
    assert window(F(38, 40), TIGHT) == (1, 1, True)
    assert window(F(37, 40), TIGHT, GAIN, TIGHT) == (F(2, 3), 1, False)
    assert window(F(36, 40), GAIN, GAIN, TIGHT) is None
    assert window(1, 0) is None and window(0, 1) is None
    assert window(1, 0, 0, GAIN) == (0, 1, True)
    for lam in PRESETS:
        assert expected_change(1, 0, lam) == (0, 0)
        assert draw_probability(40, 0, 0, lam) == 0
        assert draw_probability(0, 39, 1, lam) == 39 * lam**2 * (1 - lam)**38
        assert draw_probability(38, 1, 1, lam) == lam**2
        assert draw_probability(36, 2, 2, lam, GAIN, TIGHT) == lam**2 * (1 - lam)**2
        # Enumerate all 64 veto patterns on each six-context inventory.
        for a in range(7):
            for b in range(7 - a):
                direct = F(0)
                for veto in product((0, 1), repeat=6):
                    if sum(veto[a:]) >= 2 and sum(veto[a:a + b]) < 3:
                        k = sum(veto)
                        direct += lam**k * (1 - lam)**(6 - k)
                assert draw_probability(a, b, 6 - a - b, lam, F(1, 3), F(1, 2)) == direct
    print("Verified 501 acceptance levels, 861 synthetic inventories and strict endpoints.")


if __name__ == "__main__":
    self_test()
