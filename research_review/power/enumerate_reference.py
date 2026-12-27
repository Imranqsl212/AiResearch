"""SYNTHETIC DATA. Deterministic paired-t cross-check for the reference design.

Run with CPython 3.11. Read only the saved planning CSV. No RNG, simulation
imports, records, or file output. Exact integer probability weights cover every
attainable panel. The t cutoff and square roots use floating point. This checks
a specified hypothetical generator, not its fit to real repositories.
"""
from collections import defaultdict
import csv
from fractions import Fraction as F
from itertools import product
from math import atan, comb, fsum, isclose, lcm, pi, sin, sqrt
from pathlib import Path

N = 30
REPS = 10_000
GRID = (-20, -15, -10, -5, -2.5, 0, 2.5, 5, 10, 15, 20)


def check(ok, what):
    if not ok:
        raise ValueError(what)


def one_layout(w, s):
    """Conditional loss difference. Each invalid independently forces loss 1."""
    mass = defaultdict(F)
    invalid = ((0, F(49, 50)), (1, F(1, 50)))
    for (a, pa), (b, pb) in product(invalid, repeat=2):
        mass[max(w, a) - max(s, b)] += pa * pb
    return mass


def four(law):
    """Four independent draws, conditional on the supplied latent information."""
    mass = defaultdict(F)
    for states in product(law.items(), repeat=4):
        (a, p), (b, q), (c, r), (d, t) = states
        mass[a+b+c+d] += p*q*r*t
    return mass


def add(target, law, weight):
    check(weight >= 0 and sum(law.values()) == 1, "invalid mixture")
    for x, prob in law.items():
        target[x] += prob * weight


def repository(delta_pp):
    """Return P(Z=z), Z = 4 D. All assumptions are hard-coded independently."""
    q, both_fail = F(7, 10), F(3, 50)
    d, p, h = F(7, 20), F(1, 2), F(1, 25)
    g = F(delta_pp) / (100 * q * F(49, 50))
    mass = defaultdict(F)
    # On a tie, only invalids can modify the losses, independently by layout.
    add(mass, four(one_layout(0, 0)), 1-q-both_fail)
    add(mass, four(one_layout(1, 1)), both_fail)
    # Conditional on discrimination, which physical file fails is immaterial.
    # Integrate the task propensity AFTER taking the fourth power.
    for effect in (g - h, g + h):
        help_prob, harm_prob = (d+effect)/2, (d-effect)/2
        pairs = {(1, 0): help_prob, (0, 1): harm_prob,
                 (1, 1): p-help_prob, (0, 0): 1-p-harm_prob}
        mixture = defaultdict(F)
        for pair, prob in pairs.items():
            law = one_layout(*pair)
            # In half the tasks a common loss pair precedes eight fresh invalids.
            add(mass, four(law), q/4 * prob)
            add(mixture, law, prob)
        # In the other half, each layout draws its own pair, then invalids.
        add(mass, four(mixture), q/4)
    check(sum(mass.values()) == 1 and set(mass) == set(range(-4, 5)), "repository mass")
    check(sum(25*z*prob for z, prob in mass.items()) == delta_pp, "repository mean")
    return mass


def panels(law):
    """Joint count DP over (sum Z, sum Z²), exact mass scaled by denom**N."""
    denom = lcm(*(v.denominator for v in law.values()))
    # Pack both integer coordinates into a single key. No carry is possible.
    stride = 16*N + 1
    steps = [((z+4)*stride + z*z, int(p*denom)) for z, p in law.items()]
    counts = {0: 1}
    for _ in range(N):
        nxt = defaultdict(int)
        for state, count in counts.items():
            for step, multiplicity in steps:
                nxt[state+step] += count*multiplicity
        counts = nxt
    size = denom**N
    check(sum(counts.values()) == size, "lost panel mass")
    for state, count in counts.items():
        shifted, ss = divmod(state, stride)
        yield shifted-4*N, ss, count, size


def cutoff():
    """Independent inversion of central t probability, df=29.

    Under t=sqrt(29) tan(theta) the density is proportional to cos(theta)^28.
    Integrate its finite Fourier series over a symmetric arc and normalize.
    """
    coeff = [comb(28, 14-j) / (j*comb(28, 14)) for j in range(1, 15)]
    lo, hi = 0., 10.
    for _ in range(60):
        mid = (lo+hi)/2
        a = atan(mid/sqrt(29))
        central = 2/pi * (a + fsum(c*sin(2*j*a) for j, c in enumerate(coeff, 1)))
        if central < .95:
            lo = mid
        else:
            hi = mid
    critical = (lo+hi)/2
    check(abs(critical - 2.045229642) < 1e-9, "t cutoff")
    return critical


def reference(delta, critical):
    law = repository(delta)
    spread_mass = defaultdict(int)
    reject = cover = 0
    target = N*delta
    for total, squares, count, size in panels(law):
        spread = N*squares - total*total
        spread_mass[spread] += count
        # Compare in units of n times percentage points. A zero variance
        # interval is the singleton at the observed mean, including at zero.
        radius = 25*critical*sqrt(spread/(N-1))
        center = 25*total
        if spread:
            check(min(abs(abs(center)-radius), abs(abs(center-target)-radius)) > 1e-8,
                  "numerically ambiguous interval boundary")
        reject += count * (abs(center) > radius)
        cover += count * (abs(center-target) <= radius)
    flat = spread_mass[0]
    check(F(flat, size) == sum(p**N for p in law.values()), "flat probability")
    if not delta:
        check(reject + cover == size, "null complementarity")
    widths = [(count/size, 50*critical/N*sqrt(v/(N-1))) for v, count in spread_mass.items()]
    width = fsum(p*w for p, w in widths)
    width_var = fsum(p*(w-width)**2 for p, w in widths)
    sd = sqrt(sum(p*(25*z-delta)**2 for z, p in law.items()))
    return reject/size, cover/size, width, width_var, flat/size, sd


def compare(row, result):
    """Diagnostic tolerances, not a multiple-testing claim.

    Use the enumerated standard errors, independent of the saved estimates.
    A normal approximation is unsuitable for the very rare constant panels.
    """
    reject, cover, width, width_var, flat, sd = result
    check(row["label"] == "SYNTHETIC DATA" and int(row["reps"]) == REPS, "unexpected row")
    for field, truth in (("repo_sd_pp", sd), ("theoretical_se_pp", sd/sqrt(N))):
        check(isclose(float(row[field]), truth, rel_tol=1e-9), field)
    errors = {}
    for field, truth, var in (("paired_t_reject", reject, reject*(1-reject)),
                              ("paired_t_coverage", cover, cover*(1-cover)),
                              ("paired_t_width_pp", width, width_var)):
        emp = float(row[field])
        mcse = sqrt(var/REPS)
        check(isclose(float(row[field+"_mcse"]), mcse, rel_tol=.10), field+" MCSE")
        errors[field] = abs(emp-truth)/mcse
        check(errors[field] <= 5, field+" beyond 5 MCSE")
    # Compute the binomial probability of at least the observed rare-event
    # count. Here the expected count is below 0.01, so only excesses matter.
    k = float(row["zero_variance"])*REPS
    check(k.is_integer() and 0 <= k <= REPS and REPS*flat < .01, "flat count")
    term = (1-flat)**REPS
    lower = 0.
    for i in range(int(k)):
        lower += term
        term *= (REPS-i)/(i+1)*flat/(1-flat)
    check(1-lower >= 1e-6, "flat count outside binomial check")
    return max(errors.values())


def main():
    rows = {}
    with Path(__file__).resolve().parents[1].joinpath("POWER_RESULTS.csv").open(
            encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["scenario"] == "reference" and int(row["n"]) == N:
                delta = float(row["delta_pp"])
                check(delta not in rows, "duplicate reference cell")
                rows[delta] = row
    check(set(rows) == set(GRID), "wrong reference grid")
    critical = cutoff()
    print(f"SYNTHETIC DATA | n={N} | paired t | critical={critical:.10f}")
    print(" pp   reject %  cover %  width pp   P(flat)   max |MC error|/MCSE")
    for delta in GRID:
        result = reference(delta, critical)
        error = compare(rows[delta], result)
        r, c, w, _, flat, _ = result
        print(f"{delta:5g} {100*r:9.4f} {100*c:8.4f} {w:9.4f} {flat:10.3g} {error:12.3f}")


if __name__ == "__main__":
    main()
