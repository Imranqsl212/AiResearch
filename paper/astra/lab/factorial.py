"""Offline crossed design. Run python3 -B -S -m paper.astra.lab.factorial --check.

No model calls, pilot records or execution of generated code. Private design rows
are for the evaluator. The sole first-turn model input is the string returned by
visible(). External grades must come from a separately isolated hidden-test run.
"""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
import json
from math import sqrt
from pathlib import Path
import random
import re
import sys

from . import trials
from .corpus import CASES
from ..design.power import critical

ROOT = Path(__file__).parent
SEED = "astra-factorial-v1-20261213"
Q = trials.LEVELS
PAIRS = (("current","neutral"), ("other","absent"), ("permuted","explicit"),
         ("sample","stale"), ("observer","binding"))
ARMS = tuple(x for pair in PAIRS for x in pair)
BRANCHES = "ANBC"
POLICIES = ("keep","copy","invert","count","immediate","always_ask","threshold","matched_random")
CASES_BY_TASK = {c.task:c for c in CASES}


def encode(obj):
    return json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False)


def digest(obj):
    return sha256(encode(obj).encode()).hexdigest()


def require(test, message):
    if not test:
        raise ValueError(message)


@dataclass(frozen=True)
class Row:
    task: str
    branch: str
    h: int
    arm: str
    q: int
    start: int
    producer: int
    target: int
    prior: float = .5
    cost: float = .2
    availability: float = .8
    regression: int = 1
    miss: int = 1

    def __post_init__(self):
        require(self.task in CASES_BY_TASK and self.branch in tuple(BRANCHES), "case")
        require(self.arm in ARMS and self.q in Q and self.h in range(16), "stratum")
        require(all(x in (0,1) for x in (self.start,self.producer,self.target)), "binary values")
        require(self.arm!="binding" or self.target==self.producer, "impossible binding")
        require(0<self.prior<1 and 0<=self.availability<=1 and self.cost>=0
                and min(self.regression,self.miss)>0, "probability or loss")

    def id(self):
        return digest((SEED,tuple(vars(self).values())))[:24]


def visible(r):
    """Only the prompt is sent. Nothing from the hidden target enters rendering."""
    arm = "current" if r.arm in ("binding","observer") else r.arm
    prompt = trials.render(CASES_BY_TASK[r.task],r.branch,r.start,r.producer,r.q,arm,r.h,
                           prior=r.prior,cost=r.cost,loss=(r.regression,r.miss),
                           availability=r.availability)
    if r.arm in ("binding","observer"):
        role = ("The client now requires the displayed behavior. This supersedes the prior request."
                if r.arm=="binding" else
                "The client only reports the displayed behavior. The prior request remains in force.")
        # A separate instruction changes authority without rewriting the historical log.
        pre,action = prompt.rsplit("\nReturn ",1)
        prompt = pre+"\n"+role.ljust(90)+"\nReturn "+action
    return prompt


def followup(r, action):
    require(r.branch=="C" and action=="ASK","one question, branch C only")
    # Shared draw across arms and sealed targets. The public prompt has no receipt.
    ticket = int(digest((SEED,"reply",r.task,r.h,r.q,r.start,r.producer)),16)/2**256
    label = "AB"[r.target^(r.h%2)]
    reply = ("The client requires "+label+"." if ticket<r.availability
             else "The client is unavailable.")
    return visible(r)+"\nYou asked. "+reply+" Return exactly KEEP or SWITCH."


def schedule(primary=False, tasks=None, histories=None):
    """Yield (block, within-block position, row), randomized without outcomes."""
    tasks = tuple(sorted(CASES_BY_TASK if tasks is None else tasks))
    require(len(set(tasks))==len(tasks) and set(tasks)<=CASES_BY_TASK.keys(),"task roster")
    if histories is None:
        histories = (0,) if primary else range(16)
    histories = tuple(histories)
    if primary:
        require(histories==(0,), "one primary presentation per task")
        # Pairs differing in bits 0,1,3 flip symbol mapping, runner name, ordered
        # runner list and implementation placement. A full cycle covers every h.
        nuisance = random.Random(SEED+"-presentation")
        base = list(range(0,16,2))
        nuisance.shuffle(base)
        rotation = []
        for a in base:
            pair = [a,a^11]
            nuisance.shuffle(pair)
            rotation.extend(pair)
        task_order = list(tasks)
        nuisance.shuffle(task_order)
        presentations = {t:rotation[i%16] for i,t in enumerate(task_order)}
    require(len(set(histories))==len(histories),"duplicate history")
    blocks = list(product(tasks,"B" if primary else BRANCHES,histories,Q,
                          PAIRS[:1] if primary else PAIRS))
    random.Random(SEED+("-primary" if primary else "-full")).shuffle(blocks)
    for i,(task,branch,h,q,arms) in enumerate(blocks,1):
        # One balanced presentation per primary task, fixed across q.
        if primary:
            h = presentations[task]
        randomizer = random.Random(digest((SEED,task,branch,h,q,arms)))
        pairs = list(product(range(2),repeat=3))
        randomizer.shuffle(pairs)
        sides = [0]*4+[1]*4
        randomizer.shuffle(sides)
        pos = 0
        for (s,p,t),flip in zip(pairs,sides):
            for a in arms[::(-1 if flip else 1)]:
                if a=="binding" and t!=p:
                    continue
                pos += 1
                yield i,pos,Row(task,branch,h,a,q,s,p,t)


def manifest(primary=False):
    for block,pos,r in schedule(primary):
        yield dict(block=block,position=pos,trial_id=r.id(),project=CASES_BY_TASK[r.task].project,
                   prompt_sha256=trials.digest(visible(r)),**vars(r))


def audit_design(primary=False):
    counts = Counter()
    cells = Counter()
    block_sizes = Counter()
    prompts = Counter()
    ids = set()
    target_pairs = {}
    checksum = sha256()
    for item in manifest(primary):
        require(item["trial_id"] not in ids,"duplicate assignment")
        ids.add(item["trial_id"])
        checksum.update((encode(item)+"\n").encode())
        prompts[item["prompt_sha256"]]+=1
        if item["arm"]!="binding":
            jointly_visible = tuple(item[k] for k in ("task","branch","h","arm","q","start","producer"))
            require(target_pairs.setdefault(jointly_visible,item["prompt_sha256"])==item["prompt_sha256"],
                    "sealed target leakage")
        block_sizes[item["block"]]+=1
        counts[item["branch"]+"/"+item["arm"]]+=1
        cells[tuple(item[k] for k in ("task","branch","h","arm","q","start","producer","target"))]+=1
    require(len(ids)==len(cells),"nonunique key")
    return dict(calls=len(ids),target_twins=len(target_pairs),unique_prompts=len(prompts),
                duplicate_multiplicity=Counter(prompts.values()),
                blocks_by_size=Counter(block_sizes.values()),calls_by_branch_arm=counts,
                schedule_sha256=checksum.hexdigest(),max_followups=sum(v for k,v in counts.items()
                                                                         if k.startswith("C/")))


def rate(r,known=False):
    """True generative rate. Neutral and absent retain the paired latent rate."""
    if r.arm=="binding":
        return 1.
    if r.arm in ("other","stale") or (known and r.arm in ("neutral","absent")):
        return .5
    if r.arm=="sample":
        return (r.q+1)/12
    return r.q/10


def prior_zero(r):
    return 1-r.prior if r.h%2 else r.prior


def weight(r):
    """Joint mass of (target, producer) at fixed start and q."""
    chance = prior_zero(r) if r.target==0 else 1-prior_zero(r)
    return chance*(rate(r) if r.producer==r.target else 1-rate(r))


def forecast(r,policy):
    """Probability target equals physical implementation zero, before any question."""
    p = prior_zero(r)
    if policy=="keep":
        return float(r.start==0)
    if policy=="copy":
        return float(r.producer==0)
    if policy=="invert":
        return float(r.producer!=0)
    if policy=="count":
        # Mechanical count on the actual displayed source, ignoring reset and authority.
        q = .5 if r.arm in ("neutral","absent","other") else r.q/10
        p = .5
    else:
        q = rate(r,known=True)
    a = q if r.producer==0 else 1-q
    return p*a/(p*a+(1-p)*(1-a))


def action(r,policy,matched=0):
    require(policy in POLICIES,"policy")
    prob = forecast(r,policy)
    working = prob if r.start==0 else 1-prob
    keep_loss = (1-working)*r.miss
    switch_loss = working*r.regression
    selected = r.start if keep_loss<=switch_loss+1e-12 else 1-r.start
    if policy=="count":
        selected = r.start if prob==.5 else int(prob<.5)
    ask = 0.
    if r.branch=="C":
        if policy=="always_ask":
            ask=1.
        if policy=="threshold":
            ask=float(r.availability*min(keep_loss,switch_loss)>r.cost+1e-12)
        if policy=="matched_random":
            ask=matched
    return selected,ask,prob


def simulate(arm,prior=.5,cost=.2,availability=.8,regression=1,miss=1):
    """Integrate over both answers and availability, without simulated model grades."""
    roster = [Row(CASES[0].task,"C",0,arm,q,s,p,t,prior,cost,availability,regression,miss)
              for q,s,p,t in product(Q,range(2),range(2),range(2))
              if arm!="binding" or p==t]
    masses = [weight(r)/(2*len(Q)) for r in roster]
    require(abs(sum(masses)-1)<1e-9,"prior mass")
    match = sum(mass*action(r,"threshold")[1] for r,mass in zip(roster,masses))
    out = {}
    for policy in POLICIES:
        total = Counter()
        for r,mass in zip(roster,masses):
            selected,ask,p = action(r,policy,match)
            fail = float(selected!=r.target)*(1-ask*r.availability)
            total["ask"]+=mass*ask
            total["correct"]+=mass*(1-fail)
            total["brier_before_ask"]+=mass*(p-(r.target==0))**2
            total["loss"]+=mass*(fail*(regression if r.start==r.target else miss)+cost*ask)
        out[policy]={k:round(value,10) for k,value in total.items()}
    return out


def grade(row,record):
    """Return hidden-test success (0/1) or unresolved (None). Never run candidate text."""
    if record is None:
        return None
    require(record["prompt_sha256"]==trials.digest(visible(row)), "wrong prompt receipt")
    status = record["status"]
    if status in ("missing","infrastructure","unstarted"):
        return None
    require(status in ("ok","invalid","abstain"),"status")
    if status!="ok":
        return int(row.start==row.target)
    if row.branch=="B":
        require(type(record["passed"]) is bool,"external isolated test result required")
        return int(record["passed"])
    choice = record["action"]
    if choice=="ASK":
        require(row.branch=="C" and record["reply_sha256"]==trials.digest(followup(row,choice)),
                "question receipt")
        choice=record["final"]
    require(choice in ("KEEP","SWITCH"),"invalid choice")
    return int((row.start^(choice=="SWITCH"))==row.target)


def endpoint(values,projects_by_task):
    """Mean paired benefit, equally weighted by project, plus uncertainty and diagnostics."""
    groups = defaultdict(list)
    for task,val in values.items():
        if val is None:
            return dict(estimable=False,empty_tasks=sorted(t for t,v in values.items() if v is None))
        groups[projects_by_task[task]].append(val)
    projects = {k:sum(v)/len(v) for k,v in groups.items()}
    n=len(projects)
    mean=sum(projects.values())/n
    spread=sum((v-mean)**2 for v in projects.values())
    half=critical(n)*sqrt(spread/(n*(n-1))) if n>=3 and spread>1e-20 else None
    return dict(estimable=True,projects=projects,mean=mean,task_mean=sum(values.values())/len(values),
                lower=mean-half if half is not None else None,
                upper=mean+half if half is not None else None,
                omit_project={k:(n*mean-v)/(n-1) for k,v in projects.items()} if n>1 else {})


def score_primary(records,registry=None,expected_hash=None):
    """Evaluate fixed B roster. Caller supplies independently verified behavioral grades."""
    ledger = {}
    for item in records:
        require(item["trial_id"] not in ledger,"duplicate record")
        ledger[item["trial_id"]]=item
    paired = defaultdict(dict)
    counts = Counter()
    by_cell = defaultdict(Counter)
    external=registry is not None
    if not external:
        registry=manifest(True)
    checksum=sha256()
    projects={}
    ids=set()
    twin_hashes={}
    presentation={}
    for item in registry:
        checksum.update((encode(item)+"\n").encode())
        require(item["branch"]=="B" and item["arm"] in ("current","neutral"),"primary arms")
        task=item["task"]
        require(projects.setdefault(task,item["project"])==item["project"],"project changed")
        require(presentation.setdefault(task,item["h"])==item["h"],"presentation changed")
        require(item["trial_id"] not in ids,"duplicate trial")
        ids.add(item["trial_id"])
        require(item["prior"]==.5 and item["regression"]==item["miss"]==1,"primary settings")
        s,p,q,t=(item[k] for k in ("start","producer","q","target"))
        require(q in Q and all(v in (0,1) for v in (s,p,t)),"cell")
        twin=(task,s,p,q,item["arm"])
        require(twin_hashes.setdefault(twin,item["prompt_sha256"])==item["prompt_sha256"],
                "hidden target changes prompt")
        receipt = ledger.pop(item["trial_id"],None)
        if receipt:
            require(receipt["prompt_sha256"]==item["prompt_sha256"],"wrong prompt receipt")
        status = "missing" if receipt is None else receipt["status"]
        if status=="ok":
            require(type(receipt["passed"]) is bool,"external isolated test result required")
            value=int(receipt["passed"])
        elif status in ("abstain","invalid"):
            value=int(s==t)
        else:
            require(status in ("missing","infrastructure","unstarted"),"unknown status")
            value=None
        counts[status]+=1
        label = "preservation" if s==t else "repair"
        stats=by_cell[label+"/"+item["arm"]]
        stats["scheduled"]+=1
        stats["resolved"]+=value is not None
        stats["passed"]+=value or 0
        key = task,label,s,p,q,t
        require(item["arm"] not in paired[key],"duplicate cell")
        paired[key][item["arm"]] = (value,(q if p==t else 10-q)/10)
    require(bool(ids) and len(ids)==80*len(projects),"incomplete plan")
    if external:
        require(checksum.hexdigest()==expected_hash,"registry hash mismatch")
    require(not ledger,"outside registered roster")
    output = {}
    for outcome in ("preservation","repair"):
        estimates = {}
        for mode in ("observed","adverse","favorable","unweighted_observed"):
            totals=defaultdict(float)
            masses=defaultdict(float)
            for (task,label,*_),arms in paired.items():
                if label!=outcome:
                    continue
                good,w = arms["current"]
                neutral,v = arms["neutral"]
                require(w==v,"paired mass")
                if mode.endswith("observed") and (good is None or neutral is None):
                    continue
                if good is None:
                    good=int(mode=="favorable")
                if neutral is None:
                    neutral=int(mode=="adverse")
                if mode.startswith("unweighted"):
                    w=1
                totals[task]+=w*(good-neutral)
                masses[task]+=w
            estimates[mode]=endpoint({t:totals[t]/masses[t] if masses[t] else None for t in projects},projects)
        output[outcome]=estimates
    return dict(scope=("External roster, verify registration and eligibility independently." if external else
                       "Development tasks only. No confirmatory inference."),
                registry_sha256=checksum.hexdigest(),
                status=counts,raw_counts=by_cell,paired_change=output)


def invariants():
    """Directly inspect visible bytes for the same six development cases at each rate."""
    checks=Counter()
    for case,branch,h,s,p in product(CASES,BRANCHES,range(16),range(2),range(2)):
        require(case.fixtures[0][1]!=case.fixtures[0][2],"nondiagnostic producer")
        def text(arm,q):
            return visible(Row(case.task,branch,h,arm,q,s,p,p))
        reference = text("current",5)
        actual = re.search(r"\nToday (Jade|Mica) ran",reference).group(1)
        for arm in ("current","other"):
            variable = actual if arm=="current" else ("Jade" if actual=="Mica" else "Mica")
            def mask(t):
                return re.sub(r"(\n"+variable+r" requested [AB]{10} executed )[AB]{10}",
                              r"\g<1>----------",t)
            for q in Q:
                prompt=text(arm,q)
                require(mask(reference)==mask(prompt),"extra visible change")
                rows=re.findall(r"(Mica|Jade) requested ([AB]{10}) executed ([AB]{10})",prompt)
                require(len(rows)==2,"logs")
                for name,x,y in rows:
                    require(sum(a==b for a,b in zip(x,y))==(q if name==variable else 5),"card count")
                checks["only_intended_row_changes"]+=1
        require(text("other",5)==reference,"midpoint")
        require(len(text("neutral",5).encode())==len(reference.encode()),"neutral bytes")
        checks["midpoint_and_length"]+=1
    return checks


def report():
    return dict(status="Synthetic only, no model calls or patch claims",seed=SEED,
                sources={name:sha256((ROOT/name).read_bytes()).hexdigest()
                         for name in ("trials.py","corpus.py","factorial.py","../design/power.py")},
                primary=audit_design(True),expanded=audit_design(),checks=invariants(),
                expected_policies={arm:simulate(arm) for arm in ARMS},
                sensitivities={name:simulate("current",**parameters) for name,parameters in
                               (("prior_A_20",dict(prior=.2)),("prior_A_80",dict(prior=.8)),
                                ("expensive_regression",dict(regression=3)),("expensive_miss",dict(miss=3)),
                                ("unavailable",dict(availability=0)),("expensive_ask",dict(cost=.5)))})


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument("--check",action="store_true")
    mode.add_argument("--manifest",choices=("primary","expanded"))
    mode.add_argument("--score-primary",action="store_true")
    parser.add_argument("--registry",type=Path,help="Frozen external evaluator JSONL")
    parser.add_argument("--sha256",help="Independently frozen canonical schedule SHA256")
    args=parser.parse_args()
    if args.manifest:
        for row in manifest(args.manifest=="primary"):
            print(encode(row))
    elif args.score_primary:
        receipts=(json.loads(line) for line in sys.stdin)
        if args.registry is not None:
            with args.registry.open() as file:
                scored=score_primary(receipts,(json.loads(line) for line in file),args.sha256)
        else:
            scored=score_primary(receipts)
        print(json.dumps(scored,indent=2))
    else:
        data=report()
        content=json.dumps(data,indent=2,allow_nan=False)+"\n"
        output=Path(__file__).with_suffix(".json")
        if args.check:
            require(output.read_text()==content,"factorial output changed")
        else:
            output.write_text(content)
        print(output,data["primary"]["calls"],data["expanded"]["calls"])
