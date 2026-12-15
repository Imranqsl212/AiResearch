"""Exact finite-sample power ceilings for synthetic complete owner rows."""

from fractions import Fraction as F
from hashlib import sha256
import importlib.util
import json
from math import comb
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_grades():
    """Pass one synthetic roster through the public calculator, entirely in memory."""
    path = Path(__file__).resolve().parents[1] / "registration" / "decision.py"
    spec = importlib.util.spec_from_file_location("registered_calculator", path)
    calculator = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(calculator)
    # (X, Y) in points, raw grades in increasing weight order, masked grade.
    fixtures = (
        ((5, 0), "FFKFF", "F"),  # Only the first context gets this K.
        ((-100, 0), "FFFFF", "K"),
        ((100, 0), "KKKKK", "F"),
        ((0, -100), "FFFFF", "R"),
        ((100, -100), "KKKKK", "R"),
        ((-100, 100), "RRRRR", "K"),
        ((0, 100), "RRRRR", "F"),
        ((0, 0), "FFFFF", "F"),
        ((80, 60), "RRKKK", "F"),
        ((60, 80), "RRRKK", "F"),
    )
    roster = [",".join(calculator.ROSTER)]
    grades = [",".join(calculator.HEADER)]
    expected = {}
    for i, (pair, raw, masked) in enumerate(fixtures):
        layout = "1111" if i % 2 else "0000"
        roster.append(f"p{i},o{i},l{i},t{i},{layout}")
        expected[f"o{i}"] = list(pair)
        for start, producer in ("00", "01", "10", "11"):
            row = raw if start == producer else raw[::-1]
            if i == 0 and start + producer != "00":
                row = "FFFFF"
            grades.append(",".join((f"o{i}", f"t{i}", start, producer,
                                    *row, masked, "K", "R")))
    data = "\n".join(roster).encode()
    report = calculator.report(data, "\n".join(grades).encode(), len(fixtures),
                               sha256(data).hexdigest(), 1)
    require(report["complete_primary_pairs_in_points"] == expected, "grade mismatch")
    require(report["decision"]["controls_complete"], "missing control")


def decimal(ratio):
    """Render probabilities only after exact comparisons."""
    scale = 10**12
    whole, digits = divmod(round(ratio * scale), scale)
    return f"{whole}.{digits:012d}"


def summarize(n, power, **detail):
    require(0 <= power <= 1, "invalid power")
    return dict(n=n, power=decimal(power), reaches_target=power >= F(4, 5), **detail)


def contamination(n):
    return summarize(n, min(F(1), F(21, 20)**n / 40))


def one_null(n):
    """Randomize on the last included upper-tail count. Masses are unnormalized."""
    null_total = 2**n
    null_mass, alt_mass = 1, 21**n
    null_tail = alt_tail = 0
    for k in range(n, -1, -1):
        if 40 * (null_tail + null_mass) >= null_total:
            gamma = F(null_total - 40 * null_tail, 40 * null_mass)
            require(0 <= gamma <= 1, "invalid one-sided randomization")
            require(40 * (null_tail + gamma * null_mass) == null_total, "not level")
            power = (alt_tail + gamma * alt_mass) / 40**n
            return summarize(n, power, k=k, gamma=decimal(gamma))
        null_tail += null_mass
        alt_tail += alt_mass
        null_mass, rem0 = divmod(null_mass * k, n - k + 1)
        alt_mass, rem1 = divmod(alt_mass * k * 19, (n - k + 1) * 21)
        require(rem0 == rem1 == 0, "inexact one-sided mass recurrence")
    raise ValueError("no one-sided boundary")


def band(n, p, left, right):
    """Integer binomial weights at left, strictly inside, at right and in total."""
    a, b = p.numerator, p.denominator - p.numerator
    first = mass = comb(n, left) * a**left * b**(n - left)
    inside = 0
    for k in range(left, right):
        mass, rem = divmod(mass * (n - k) * a, (k + 1) * b)
        require(rem == 0, "inexact mass recurrence")
        if k + 1 < right:
            inside += mass
    return first, inside, mass, (a + b)**n


def two_nulls(n, probs, left, right):
    """Certify a central test by its two binding sizes and positive dual weights."""
    px, pa, py = probs
    require(0 < px < pa < py < 1 and 0 <= left < right <= n, "invalid band")
    xl, xi, xr, xd = band(n, px, left, right)
    al, ai, ar, ad = band(n, pa, left, right)
    yl, yi, yr, yd = band(n, py, left, right)
    denom = 40 * (xl * yr - xr * yl)
    ln = (xd - 40 * xi) * yr - (yd - 40 * yi) * xr
    rn = (yd - 40 * yi) * xl - (xd - 40 * xi) * yl
    require(denom > 0 and 0 <= ln <= denom and 0 <= rn <= denom, "invalid mixing")
    for l, i, r, d in ((xl, xi, xr, xd), (yl, yi, yr, yd)):
        require(40 * (l * ln + i * denom + r * rn) == d * denom, "not level")
    require(al * yr > ar * yl and ar * xl > al * xr, "invalid dual weights")
    power = F(al * ln + ai * denom + ar * rn, ad * denom)
    return summarize(n, power, left=left, right=right,
                     gamma_left=decimal(F(ln, denom)), gamma_right=decimal(F(rn, denom)))


def check_means(means):
    (x0, _), alt, (_, y0) = means
    require(x0 <= 0 and alt == (F(1, 20), 0) and y0 <= -F(1, 20), "wrong means")


def heterogeneous_laws():
    c = F(27, 28) - F(13, 14 * 3138)
    delta = 1 / (40 * c)
    pooled = tuple((1 + j * delta) / 2 for j in (-1, 1, 3))
    for n in range(3138, 4046, 2):
        m = 27 * n // 28
        r = F(n, 28 * (n - m))
        b = 140 * delta * m / n - 3
        require(c <= F(m, n) and m <= 3899, "invalid informative count")
        require(0 <= r <= 1 and 0 <= b <= 1, "invalid auxiliary mixture")
        aux_x = (n - m) * r * (4 - b) / 5
        aux_y = (n - m) * r * (3 + b) / 5
        shifts = [m * (2 * p - 1) for p in pooled]
        check_means([((aux_x + s) / n, (aux_y - s) / n) for s in shifts])
    return pooled


def main():
    check_grades()
    iid = (F(9, 19), F(1, 2), F(21, 40))
    check_means([(p - (1 - p) * F(9, 10), 1 - 2 * p) for p in iid])
    pooled = heterogeneous_laws()
    checks = {
        "contamination": [contamination(n) for n in (70, 71, 72)],
        "iid_preservation": [one_null(n) for n in (480, 3136, 3137, 3138)],
        "iid_joint": [two_nulls(n, iid, l, r) for n, l, r in
                      ((3996, 1955, 2036), (3997, 1955, 2037), (3998, 1956, 2037))],
        "heterogeneous_joint": [two_nulls(3899, pooled, 1960, 2040),
                                two_nulls(3900, pooled, 1961, 2041)],
    }
    floors = {}
    for name, rows in checks.items():
        first = min(row["n"] for row in rows if row["reaches_target"])
        require(any(row["n"] == first - 1 for row in rows), "missing predecessor")
        for row in rows:
            require(row["reaches_target"] == (row["n"] >= first), "nonmonotone power")
        owners = (28 * first + 26) // 27 if name == "heterogeneous_joint" else first
        floors[name] = owners + owners % 2
    require(floors == dict(contamination=72, iid_preservation=3138, iid_joint=3998,
                           heterogeneous_joint=4046), "unexpected threshold")
    require(32 * 19**67 > 20**67 and 32 * 19**68 <= 20**68, "repair mixture")
    print(json.dumps(dict(minimum_even_owners=floors, certificates=checks), indent=2))


if __name__ == "__main__":
    main()
