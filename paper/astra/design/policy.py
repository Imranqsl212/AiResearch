"""Exact binary decision rules and synthetic cross-checks. No model inference.

Run python3 -B -S paper/astra/design/policy.py [--check].
"""
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import random
import sys

SEED, REPEATS = 20261213, 100_000
LEVELS = tuple(F(i,10) for i in (1,4,5,6,9))


def probability(x):
    if not 0<=x<=1:
        raise ValueError("outside probability range")
    return x


def update(p, q, observation):
    """Return event mass and posterior P(A). None means zero probability."""
    probability(p)
    probability(q)
    if observation not in ("A","B"):
        raise ValueError(observation)
    a = q if observation=="A" else 1-q
    evidence = p*a+(1-p)*(1-a)
    return evidence, (p*a/evidence if evidence else None)


def predicted(matches, n, alpha=1, beta=1, retained=1, reset=F(1,2)):
    """Stationary beta-Bernoulli predictive probability with optional regime change."""
    if not 0<=matches<=n or min(alpha,beta)<=0:
        raise ValueError("invalid sample or prior")
    probability(retained)
    probability(reset)
    return retained*F(matches+alpha,n+alpha+beta)+(1-retained)*reset


def immediate(p,start,regression,miss):
    if start not in ("A","B") or min(regression,miss)<0:
        raise ValueError("invalid start or costs")
    correct_start = probability(p) if start=="A" else 1-probability(p)
    keep,switch = (1-correct_start)*miss,correct_start*regression
    return ("KEEP" if keep<=switch else "SWITCH"),min(keep,switch)


def decide(p,start,regression=1,miss=1,cost=F(1,5),availability=F(4,5),reliability=1):
    """Unavailability is uninformative. Answer noise is conditionally symmetric."""
    if cost<0:
        raise ValueError("negative price")
    probability(availability)
    now,loss = immediate(p,start,regression,miss)
    after = 0
    for answer in "AB":
        mass,post = update(p,reliability,answer)
        if mass:
            after += mass*immediate(post,start,regression,miss)[1]
    value = availability*(loss-after)
    return dict(immediate=now,risk=loss,ask_risk=loss-value+cost,
                clarification_value=value,optimal="ASK" if value>cost else now)


def case(prior,q,producer="A",start="A",**options):
    mass,p = update(prior,q,producer)
    result = dict(prior=prior,q=q,producer=producer,start=start,event_mass=mass,posterior=p,
                  options=options)
    if p is not None:
        result.update(decide(p,start,**options))
    return result


def examples():
    rows = {}
    for i,(p,q) in enumerate(((F(1,5),F(3,5)),(F(3,4),F(2,5)),(F(1,4),F(7,10)))):
        for letter in "AB":
            rows[f"prior_{i}_{letter}"] = case(p if letter=="A" else 1-p,q,letter,letter)
    rows.update(regression_price_3=case(F(1,5),F(3,5),regression=3),
                informative_start=case(update(F(1,5),F(4,5),"A")[1],F(3,5)),
                known_6_of_10=case(F(2,5),F(3,5)),
                complete_9_of_10=case(F(1,2),F(9,10)),
                sample_9_of_10=case(F(1,2),predicted(9,10)),
                skeptical_9_of_10=case(F(1,2),predicted(9,10,5,5)),
                stale_9_of_10=case(F(1,2),predicted(9,10,retained=F(1,4))),
                incomplete_lower=case(F(1,2),F(4,10)),incomplete_upper=case(F(1,2),F(8,10)),
                question_low_price=case(F(1,2),F(3,5),cost=F(1,10)),
                question_high_price=case(F(1,2),F(3,5),cost=F(2,5)),
                question_unavailable=case(F(1,2),F(3,5),availability=0),
                question_uninformative=case(F(1,2),F(3,5),reliability=F(1,2)),
                zero_mass=case(F(0),F(1)),opposite=case(F(1,2),F(0)),
                observer=case(F(1,2),F(1,10)))
    # A binding requirement sets the target; it is not a likelihood update.
    rows["binding"] = dict(producer="A",start="A",historical_q=F(1,10),posterior=F(1),
                           **decide(F(1),"A"))
    return rows


def exact_grid():
    rows = []
    for p,q,producer,start in product((F(1,5),F(1,2),F(4,5)),LEVELS,"AB","AB"):
        item = case(p,q,producer,start)
        post = item["posterior"]
        copy = "KEEP" if producer==start else "SWITCH"
        invert = "SWITCH" if copy=="KEEP" else "KEEP"
        policies = {"always_keep":"KEEP","copy":copy,"invert":invert,
                    "majority":copy if q>F(1,2) else invert if q<F(1,2) else "KEEP",
                    "optimal_now":item["immediate"]}
        confidence = post if start=="A" else 1-post
        risks = {name:(1-confidence if action=="KEEP" else confidence) for name,action in policies.items()}
        if risks["optimal_now"]!=min(risks.values()):
            raise ValueError("non-optimal choice")
        rows.append(dict(**item,policies=policies,risks=risks))
    return rows


def ask_experiment():
    # Uniform over levels. With equal priors, the immediate error is min(q,1-q).
    # Policy evaluation uses common independent uniforms per trial.
    availability,cost = F(4,5),F(1,5)
    levels = [decide(q,"A",cost=cost,availability=availability) for q in LEVELS]
    rate = F(sum(r["optimal"]=="ASK" for r in levels),len(LEVELS))
    modes = dict(always=[1]*5,never=[0]*5,
                 threshold=[int(r["optimal"]=="ASK") for r in levels],matched_random=[rate]*5)
    rng = random.Random(SEED)
    ask_counts = {k:0 for k in modes}
    errors = ask_counts.copy()
    for _ in range(REPEATS):
        i = rng.randrange(len(LEVELS))
        wrong = rng.random()<float(levels[i]["risk"])
        available = rng.random()<float(availability)
        ask_draw = rng.random()
        for key,probabilities in modes.items():
            ask = ask_draw<float(probabilities[i])
            ask_counts[key]+=ask
            errors[key]+=wrong and not (ask and available)
    out = {}
    for k,pr in modes.items():
        exact = sum((1-a)*r["risk"]+a*r["ask_risk"] for a,r in zip(pr,levels))/5
        measured = (errors[k]+cost*ask_counts[k])/REPEATS
        if abs(measured-exact)>.01:
            raise ValueError("Monte Carlo check")
        out[k] = dict(expected_query_rate=F(sum(pr),5),exact_risk=exact,queries=ask_counts[k],
                      errors=errors[k],simulated_loss=float(measured))
    return out


def posterior_checks():
    rng = random.Random(SEED+1)
    out = []
    for prior,q in product((F(1,5),F(1,2),F(4,5)),LEVELS):
        counts = {t:[0,0] for t in "AB"}
        for _ in range(REPEATS):
            a = rng.random()<float(prior)
            observed = "A" if a==(rng.random()<float(q)) else "B"
            counts[observed][0]+=a
            counts[observed][1]+=1
        for producer,(hits,n) in counts.items():
            _,p = update(prior,q,producer)
            if abs(hits/n-p)>.015:
                raise ValueError("posterior simulation")
            out.append(dict(prior=prior,q=q,producer=producer,analytic=p,A=hits,n=n))
    return out


def validate():
    for p,q in product([F(i,10) for i in range(11)],repeat=2):
        a,b = update(p,q,"A"),update(p,q,"B")
        if a[0]+b[0]!=1 or sum(mass*post for mass,post in (a,b) if mass)!=p:
            raise ValueError("total probability")
        for c,rc,mc in product("AB",(0,1,3),(0,1,2)):
            x = decide(p,c,rc,mc)
            y = decide(1-p,"A" if c=="B" else "B",rc,mc)
            if x!=y or x["clarification_value"]<0:
                raise ValueError("symmetry or information")
    checks = examples()
    if (checks["prior_0_A"]["posterior"]!=F(3,11) or checks["zero_mass"]["posterior"] is not None
        or checks["prior_0_A"]["immediate"]!="SWITCH" or checks["regression_price_3"]["immediate"]!="KEEP"
        or checks["observer"]["immediate"]!="SWITCH" or checks["binding"]["immediate"]!="KEEP"
        or checks["question_uninformative"]["clarification_value"]!=0):
        raise ValueError("policy counterexample")


if __name__=="__main__":
    validate()
    out = Path(__file__).with_suffix(".json")
    info = dict(status="Synthetic checks of decision rules, no model responses",seed=SEED,
                n_per_simulation=REPEATS, examples=examples(),grid=exact_grid(),
                clarification=ask_experiment(),posterior_simulation=posterior_checks())
    payload = json.dumps(info,indent=2,default=str)+"\n"
    if "--check" in sys.argv:
        if payload!=out.read_text():
            raise SystemExit("Policy output differs")
    else:
        out.write_text(payload)
    print(out)
    print(info["clarification"])
