"""Two finite-sample certificates. Python 3.11+, standard library, no input files."""

from fractions import Fraction as F
import json
from math import comb, lcm


ALPHA = F(1, 40)
TARGET = F(4, 5)
SCALE = 10**32


def interval(lo, hi=None):
    """Round outward for display, including for nonterminating fractions."""
    if hi is None:
        hi = lo
    digits = 18
    unit = 10**digits

    def show(i):
        return f"{i // unit}.{i % unit:0{digits}d}"

    assert 0 <= lo <= hi <= 1
    return [show((unit * lo) // 1), show(-((-unit * hi) // 1))]


def contrast(rows):
    """Four contexts, each with five raw grades, one masked, two confirmed."""
    x = y = 0
    for row, equal in zip(rows, (True, False, False, True), strict=True):
        assert len(row) == 8 and set(row) <= set("KRF") and row[-2:] == "KR"
        for q, grade in zip((1, 4, 5, 6, 9), row[:5], strict=True):
            w = q if equal else 10 - q
            x += w * (grade == "K")
            y += (10 - w) * (grade == "R")
        x -= 25 * (row[5] == "K")
        y -= 25 * (row[5] == "R")
    return F(x, 100), F(y, 100)


def laws():
    effects = (
        contrast(("KKKKKRKR",) * 4),
        contrast(("RRRRRKKR",) * 4),
        contrast(("RRKKKFKR", "KKRRRFKR", "KKRRRFKR", "RRKKKFKR")),
    )
    assert effects == ((1, -1), (-1, 1), (F(7, 10), F(7, 10)))
    # One other legal vector is constant at the planning means.
    constant = ("FFKFFFKR",) + ("FFFFFFKR",) * 3
    assert contrast(constant) == (F(1, 20), 0)
    c = F(1, 28) - F(12, 10000)
    d = F(1, 28) - F(13, 10000)
    p = (F(277, 560), F(263, 560), F(20, 560))
    q = (F(1, 2) - F(17, 20) * c, F(1, 2) - F(3, 20) * c, c)
    r = (F(21, 40) - F(3, 20) * d, F(19, 40) - F(17, 20) * d, d)

    def means(probs):
        assert min(probs) > 0 and sum(probs) == 1
        return tuple(sum(t * v[i] for t, v in zip(probs, effects, strict=True))
                     for i in (0, 1))

    assert means(p) == (F(1, 20), 0)
    assert means(q)[0] == 0 and means(r)[1] == F(-1, 20)
    return p, q, r


def line(m, a, u, v, seed):
    """Lower masses for counts i and m-i, starting at i=a, in SCALE units."""
    yield a, seed
    mass = seed
    for i in range(a + 1, m + 1):
        mass = mass * (m - i + 1) * u // (i * v)
        if mass == 0:
            break
        yield i, mass
    mass = seed
    for i in range(a - 1, -1, -1):
        mass = mass * (i + 1) * v // ((m - i) * u)
        if mass == 0:
            break
        yield i, mass


def count_rows(n, probs):
    """Return a function giving lower masses by count of A for each count of C."""
    den = lcm(*(p.denominator for p in probs))
    u, v, w = (int(p * den) for p in probs)
    a, c = n * u // den, n * w // den
    b = n - a - c
    numerator = comb(n, c) * comb(n - c, a) * u**a * v**b * w**c
    seed = SCALE * numerator // den**n
    anchors = dict(line(n - a, c, w, v, seed))

    def row(k):
        if k not in anchors:
            return {}
        return dict(line(n - k, a, u, v, anchors[k]))

    return row


def obstruction(n=4122):
    p_row, q_row, r_row = (count_rows(n, law) for law in laws())
    overlap = 0
    dp = dq = dr = SCALE
    for k in range(n + 1):
        p, q, r = p_row(k), q_row(k), r_row(k)
        dp -= sum(p.values())
        dq -= sum(q.values())
        dr -= sum(r.values())
        overlap += sum(min(mass, 3 * (q.get(i, 0) + r.get(i, 0)))
                       for i, mass in p.items())
    assert min(dp, dq, dr) >= 0
    # The true overlap can exceed our sum by at most the weighted mass deficits.
    hi = 6 * ALPHA + 1 - F(overlap, SCALE)
    lo = hi - F(dp + 3 * dq + 3 * dr, SCALE)
    assert hi < TARGET
    return {
        "owners": n,
        "dual_expression_interval": interval(lo, hi),
        "mass_scale": str(SCALE),
        "lower_mass_deficits_P_Q_R_in_scale_units": list(map(str, (dp, dq, dr))),
        "overlap_lower_in_scale_units": str(overlap),
    }


def binomial_descending(n, p):
    """Exact point probabilities, largest count first, scaled by p.denominator**n."""
    u, v = p.numerator, p.denominator - p.numerator
    mass = u**n
    for k in range(n, -1, -1):
        yield k, mass
        mass = mass * k * v // ((n - k + 1) * u)


def component(n, p0, p1):
    d0, d1 = p0.denominator**n, p1.denominator**n
    t0 = t1 = 0
    for (k, m0), (_, m1) in zip(binomial_descending(n, p0),
                                binomial_descending(n, p1), strict=True):
        if t0 + m0 >= ALPHA * d0:
            gamma = (ALPHA * d0 - t0) / m0
            assert 0 <= gamma <= 1 and (t0 + gamma * m0) / d0 == ALPHA
            # Both integer CDF arguments lie in the stipulated comparison ranges.
            assert k - 1 >= n * p0 and k <= n * p1 - 1
            power = (t1 + gamma * m1) / d1
            return power, {
                "null_probability": str(p0),
                "alternative_probability": str(p1),
                "boundary": k,
                "boundary_rejection_probability_interval": interval(gamma),
                "binomial_power_interval": interval(power),
            }
        t0 += m0
        t1 += m1
    raise ArithmeticError("No binomial boundary")


def construction(n=4200):
    px, x = component(n, F(1, 2), F(21, 40))
    py, y = component(n, F(19, 40), F(1, 2))
    bound = px + py - 1
    assert bound >= TARGET
    return {
        "owners": n,
        "preservation": x,
        "repair": y,
        "joint_power_lower_bound_interval": interval(bound),
    }


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so all checks are active.")
    print(json.dumps({"obstruction": obstruction(), "construction": construction()},
                     indent=2))
