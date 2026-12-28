"""SYNTHETIC DATA. Offline comparison for author deliberation, outside the v2 kit.

Use the exact marginal distribution of a repository under the reference generator.
Sample independent complete repository contrasts, never individual prompts.
"""
from csv import DictWriter
from math import comb, sqrt
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent/"power"))
from enumerate_reference import repository
from study import critical

REPS = 50000
BASE = 2026122700
SIZES = (30,60,100,200)


def simulate(n, delta):
    pmf = repository(delta)
    atoms = sorted(pmf)
    probabilities = [float(pmf[z]) for z in atoms]
    if abs(sum(probabilities)-1)>1e-12 or abs(sum(25*z*pmf[z] for z in atoms)-delta)>1e-12:
        raise ValueError("bad reference law")
    seed = BASE + n*100 + delta
    rng = Random(seed)
    square = {z:z*z for z in atoms}
    # Z = 4 D, so 25 Z is the repository contrast in percentage points.
    t = critical(n)
    if abs(t-{30:2.045230,60:2.000995,100:1.984217,200:1.971957}[n])>1e-6:
        raise ValueError("95 percent cutoff")
    half_scale = 25*t/(n*sqrt(n-1))
    width = width2 = reject = cover = total = 0
    for _ in range(REPS):
        values = rng.choices(atoms,weights=probabilities,k=n)
        m = sum(values)
        radius = half_scale*sqrt(n*sum(map(square.get,values))-m*m)
        center = 25*m/n
        reject += abs(center)>radius
        cover += abs(center-delta)<=radius
        total += center
        width += 2*radius
        width2 += (2*radius)**2
    w = width/REPS
    pw = reject/REPS
    se = sqrt((width2/REPS-w*w)/(REPS-1))
    sigma = sqrt(sum(float(pmf[z])*(25*z-delta)**2 for z in atoms))
    if abs(total/REPS-delta)>5*sigma/sqrt(n*REPS):
        raise ValueError("simulated mean")
    if abs(width2/REPS-4*t*t*sigma*sigma/n)>.03*4*t*t*sigma*sigma/n:
        raise ValueError("squared width vs sample variance identity")
    if n==30 and abs(pw-{0:.047155,5:.104777,10:.289265}[delta])>5*sqrt(pw*(1-pw)/REPS):
        raise ValueError("reference enumeration")
    return dict(domain="SYNTHETIC DATA",n_enrolled=n,true_gain_pp=delta,seed=seed,panels=REPS,
                full_width_pp=round(w,4),width_mcse_pp=round(se,5),
                coverage_pct=round(100*cover/REPS,3),reject_pct=round(100*pw,3),
                reject_mcse_pp=round(100*sqrt(pw*(1-pw)/REPS),4),
                calls=8*n,max_test_slots=8*n,seconds_per_call_at_4h_no_setup=1800/n)


def at_least(frame, rate, target):
    """Binomial thought experiment only, conditional on complete ascertainment."""
    return sum(comb(frame,k)*rate**k*(1-rate)**(frame-k) for k in range(target,frame+1))


def main():
    out=None
    for n in SIZES:
        for delta in (0,5,10):
            row=simulate(n,delta)
            if out is None:
                out=DictWriter(sys.stdout,fieldnames=row,lineterminator="\n")
                out.writeheader()
            out.writerow(row)
    for m in SIZES:
        for rate in (.1,.2,.3):
            p=at_least(m,rate,30)
            if not 0<=p<=1:
                raise ValueError("yield probability")
            print(f"SYNTHETIC DATA m={m} r={rate:.0%} E[n]={m*rate:g} P(n>=30)={100*p:.10g}%",
                  file=sys.stderr)


if __name__=="__main__":
    main()
