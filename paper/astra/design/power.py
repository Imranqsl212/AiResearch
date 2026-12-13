"""Offline prospective sensitivity analysis. No empirical pilot or model calls.

Run python3 -B -S paper/astra/design/power.py [--check].
"""
import json
import math
import random
import statistics
import sys
from pathlib import Path

SEED, POOL, RUNS = 20261213, 16000, 6000
SIZES = (15,20,25,30,45,60,90,120)
Q = (.1,.4,.5,.6,.9)
MARGIN = .05
TASKS = 4
CALLS = 2*2*len(Q)*2*2
# reduction in regression, repair gain, project SD, task SD, independent arm fraction,
# probability of missing a call, probability of sharing a draw across the two targets.
SCENARIOS = {
    "no_reduction": (0,0,.04,.04,.50,0,0),
    "small": (.02,0,.04,.04,.50,0,0),
    "planning": (.05,0,.04,.04,.50,0,0),
    "larger": (.08,0,.04,.04,.50,0,0),
    "repair_down_2pp": (.05,-.02,.04,.04,.50,0,0),
    "repair_at_margin": (.05,-.05,.04,.04,.50,0,0),
    "repair_up_3pp": (.05,.03,.04,.04,.50,0,0),
    "independent_arms": (.05,0,.04,.04,1,0,0),
    "same_visible_draw": (.05,0,.04,.04,.50,0,1),
    "heterogeneous": (.05,0,.08,.04,.50,0,0),
    "one_percent_missing_adverse_bounds": (.05,0,.04,.04,.50,.01,0),
    "two_percent_missing_adverse_bounds": (.05,0,.04,.04,.50,.02,0),
}


def critical(n):
    """97.5% t quantile. Integrate the density with t = sqrt(df) tan(theta)."""
    df = n-1
    k = df-1
    norm = math.exp(math.lgamma((df+1)/2)-math.lgamma(df/2))/math.sqrt(math.pi)
    lo,hi = 0.,20.
    for _ in range(56):
        mid = (lo+hi)/2
        theta = math.atan(mid/math.sqrt(df))
        s,c = math.sin(theta),math.cos(theta)
        value = s if k%2 else theta
        for i in range((k%2)+2,k+1,2):
            value = (s*c**(i-1)+(i-1)*value)/i
        if .5+norm*value<.975:
            lo = mid
        else:
            hi = mid
    return hi


def switch_probability(reg,repair,q,producer_is_start):
    # The conditional policy cannot see the hidden target.
    direction = (1 if q>.5 else -1 if q<.5 else 0)*(1 if producer_is_start else -1)
    p = .50 + (repair-reg)/2 - direction*(reg+repair)/.8
    if not 0<=p<=1:
        raise ValueError("Impossible action probability")
    return p


def exact_effect(reg,repair):
    # For a working start, a matching producer has probability q.
    # For a faulty start, a matching producer has probability 1-q.
    reduction = gain = 0
    for q in Q:
        for same in (True,False):
            w = q if same else 1-q
            change = switch_probability(reg,repair,q,same)-.50
            reduction -= w*change/len(Q)
            gain += (1-w)*change/len(Q)
    return reduction,gain


def make_pool(rng,params):
    reg,repair,sd_project,sd_task,independent,missing,share = params
    draw = rng.random
    pool = []
    # Independent project and task signs for each endpoint. Values are fixed within cluster.
    def noise(sd):
        return sd if draw()<.5 else -sd
    for _ in range(POOL):
        r = reg+noise(sd_project)
        f = repair+noise(sd_project)
        delta1 = delta2 = 0.
        for _ in range(TASKS):
            tr,tf = r+noise(sd_task),f+noise(sd_task)
            for q in Q:
                for same in (True,False):
                    w = q if same else 1-q
                    p = switch_probability(tr,tf,q,same)
                    for start in (0,1):
                        # Matched call pair with uniform marginals, realized separately per target.
                        # Sharing only uses the same uniforms in the two copies of identical prompts.
                        for working in (True,False):
                            if working or not share or draw()>=share:
                                u = draw()
                                v = draw() if draw()<independent else u
                            control = int(u<.50)
                            history = int(v<p)
                            if missing:
                                if draw()<missing:
                                    control = int(not working)
                                if draw()<missing:
                                    history = int(working)
                            if working:
                                delta1 += w*(control-history)
                            else:
                                delta2 += (1-w)*(history-control)
        den = 2*len(Q)*TASKS
        pool.append((delta1/den,delta2/den))
    return pool


def simulate(params,seed):
    rng = random.Random(seed)
    pool = make_pool(rng,params)
    cut = {n:critical(n) for n in SIZES}
    counts = {n:[0]*6 for n in SIZES}
    for _ in range(RUNS):
        a=b=aa=bb=0.
        for n,(x,y) in enumerate(rng.choices(pool,k=max(SIZES)),1):
            a+=x
            b+=y
            aa+=x*x
            bb+=y*y
            if n not in cut:
                continue
            # One project, one observation per endpoint. Use the paired change.
            h1 = cut[n]*math.sqrt(max(0.,aa-a*a/n)/(n*(n-1)))
            h2 = cut[n]*math.sqrt(max(0.,bb-b*b/n)/(n*(n-1)))
            ok1 = h1>0 and a/n>h1
            ok2 = h2>0 and b/n+MARGIN>h2
            stats = counts[n]
            stats[0]+=ok1
            stats[1]+=ok2
            stats[2]+=ok1 and ok2
            stats[3]+=ok1 and ok2 and a/n>=.05
            stats[4]+=100*h1
            stats[5]+=100*h2
    x,y = zip(*pool)
    vals = {str(n):dict(reduction_rejections=i,repair_NI_rejections=j,joint_rejections=k,
                        joint_frequency=round(k/RUNS,5),
                        joint_and_estimated_reduction_at_least_5pp=m,
                        mean_halfwidth_pp=[round(h/RUNS,3), round(g/RUNS,3)])
            for n,(i,j,k,m,h,g) in counts.items()}
    return dict(seed=seed, parameters=params,
                pool_means_pp=[round(100*statistics.mean(z),4) for z in (x,y)],
                project_SD_pp=[round(100*statistics.stdev(z),4) for z in (x,y)],
                sizes=vals)


def main():
    for df,t in ((14,2.144787),(29,2.045230),(59,2.000995)):
        if abs(critical(df+1)-t)>1e-6:
            raise ValueError("critical value")
    for params in SCENARIOS.values():
        for a,b in zip(exact_effect(*params[:2]),params[:2]):
            if abs(a-b)>1e-12:
                raise ValueError("weighting")
    report = dict(status="Illustrative planning scenarios only. No empirical pilot or selection of a final sample.",
                  scenarios_in_order=list(SCENARIOS),
                  parameter_order=["regression_reduction","repair_gain","project_SD","task_SD",
                                   "independent_arm_fraction","missing_call_probability","shared_target_draw_fraction"],
                  draws_per_scenario=RUNS, synthetic_project_pool_size=POOL, q=Q,
                  seed=SEED, noninferiority_margin=MARGIN, tasks_per_project=TASKS,
                  budget={str(n):dict(tasks=n*TASKS,primary_calls=n*TASKS*CALLS,
                                      with_A_and_C_same_grid=n*TASKS*CALLS*3,
                                      max_if_every_C_asks=n*TASKS*CALLS*4,
                                      primary_serial_hours_if_60s=round(n*TASKS*CALLS/60,2))
                          for n in SIZES},
                  runs={name:simulate(params,SEED+i) for i,(name,params) in enumerate(SCENARIOS.items())})
    out = Path(__file__).with_suffix(".json")
    content = json.dumps(report,indent=2)+"\n"
    if "--check" in sys.argv:
        if content!=out.read_text():
            raise SystemExit("Power output differs")
    else:
        out.write_text(content)
    print(out)
    for name,run in report["runs"].items():
        print(name,*[s["joint_frequency"] for s in run["sizes"].values()])


if __name__=="__main__":
    main()
