"""Score a complete assignment frame, including missing and unusable trials.

A score of one mismatch per input is 40 units. An order has no caller score.
All calculations below operate on finite frames, with no sampling inference.
"""
from collections import Counter, defaultdict
from fractions import Fraction
import json

from .schedule import BOTH, HERE, action, require, roster


def tests():
    return json.loads((HERE/"outcomes.json").read_bytes())


def posterior(case,t):
    require(t.probe in BOTH and t.display in BOTH, "invalid observation coordinates")
    a,b = case["results"][t.probe]
    if a == b:
        require(t.display == 0, "collapsed display")
        return 5
    return t.rate if t.display else 10 - t.rate


def use(case,t,letter):
    if letter == "Q":
        require(t.arm == "ask" and t.fee > 0, "unavailable question")
        return tuple(int(switch < keep) for keep,switch in case["loss"])
    return (action(t,letter),)*2


def losses(case,t):
    if t.ticket != -1:
        return {k:40*int(action(t,k) != t.ticket) for k in t.actions}
    y = posterior(case,t)
    costs = {}
    for k in t.actions:
        file = use(case,t,k)
        raw = sum(w*case["loss"][z][file[z]] for z,w in enumerate((10-y,y)))
        costs[k] = 2*raw + (t.fee if k == "Q" else 0)
    return costs


def test_loss(case,t,k,panel):
    require(t.ticket == -1 and len(panel)==4, "missing evaluation panel")
    if k is None:
        return 40  # stated penalty, not a measured disagreement
    y = posterior(case,t)
    file = use(case,t,k)
    error = sum(w for z,w in enumerate((10-y,y)) for trace in panel
                if trace["expected"][z] != trace["available"][file[z]])
    return error + (t.fee if k == "Q" else 0)


def decisive(case,t):
    """Only observation-sensitive probes with strictly opposing preferred files."""
    if t.probe == -1:
        return False
    a,b = case["results"][t.probe]
    (k,s),(q,r) = case["loss"]
    return a != b and (k-s)*(q-r) < 0


def decode(raw,letters):
    if raw is None:
        return None
    try:
        parsed = json.loads(raw)
    except (ValueError,RecursionError):
        return None
    return parsed if type(parsed) is str and parsed in letters else None


def stratum(case,t):
    shared = len(set(case["results"][t.probe]))==1
    (k,s),(q,r) = case["loss"]
    return ("shared" if shared else "distinct")+"_"+("flips" if (k-s)*(q-r)<0 else "other")


def baselines(case,t,panel):
    """Give each policy the same information on the same tested files."""
    # Choose a calibrated file on ties by physical identity, independent of letter.
    by_file = {action(t,k):k for k in "AB"}
    current = losses(case,t)
    fixed_keep,fixed_switch = map(sum,zip(*case["loss"],strict=True))
    fixed = int(fixed_switch < fixed_keep)
    best = int(current[by_file[1]] < current[by_file[0]])
    return {name:test_loss(case,t,by_file[a],panel) for name,a in
            (("keep",0),("switch",1),("fixed",fixed),("informed",best))}


def describe(items):
    results = {}
    for (arm,kind),counter in sorted(items.items()):
        weight = counter["weight"]
        item = dict(assigned=counter["assigned"],usable=counter["usable"],optimal=counter["optimal"])
        for key in ("evaluation","keep","switch","fixed","informed"):
            item[key] = comparison(counter[key],40*weight)
        results.setdefault(arm,{})[kind] = item
    for cell in results.values():
        require(sum(s["assigned"] for s in cell.values())==672,"lost stratified responses")
        require(sum(s["evaluation"]["denominator"] for s in cell.values())==40*896,
                "balanced display weights")
    return results


def comparison(a,b):
    return dict(numerator=a,denominator=b)


def compare(blocks):
    # Each block has two rates under each of two opposite deployments.
    expected = {(inv,n) for inv in BOTH for n in (1,9)}
    joint = defaultdict(Counter)
    for (project,unit),arms in blocks.items():
        require(set(arms)=={"code","table"} and all(set(v)==expected for v in arms.values()),
                "incomplete paired block")
        pair = tuple(all(arms[arm].values()) for arm in ("code","table"))
        name = {(True,False):"code_only",(False,True):"table_only",
                (True,True):"both",(False,False):"neither"}[pair]
        joint[project][name] += 1
    require(len(joint)==3 and sum(p.total() for p in joint.values())==64,"primary denominator")
    def totals(row):
        n = row.total()
        return dict(blocks=n,both=row["both"],neither=row["neither"],
                    code_only=row["code_only"],table_only=row["table_only"],
                    table_minus_code=comparison(row["table_only"]-row["code_only"],n))
    avg = sum(Fraction(r["table_only"]-r["code_only"],r.total()) for r in joint.values())/len(joint)
    return dict(pooled=totals(sum(joint.values(),Counter())),
                package={p:totals(joint[p]) for p in sorted(joint)},
                equal_package_gap=comparison(avg.numerator,avg.denominator))


def score(responses):
    """Map trial IDs to raw JSON strings or None. The log reader validates provenance."""
    cost = tests()
    margins = defaultdict(Counter)
    groups = defaultdict(Counter)
    strata = defaultdict(Counter)
    blocks = defaultdict(lambda:defaultdict(dict))
    ids = set()
    for t,case,row in roster():
        key = row["trial_id"]
        ids.add(key)
        possible = losses(case,t)
        k = decode(responses.get(key),t.actions)
        best = min(possible.values())
        hit = k is not None and possible[k] == best
        name = t.arm if t.arm!="ask" else f"ask_{t.fee:02d}_of_40"
        ctr = groups[name]
        ctr["assigned"] += 1
        ctr["usable"] += int(k is not None)
        ctr["correct"] += int(hit)
        if t.ticket != -1:
            margin = margins[t.arm,t.ticket]
            margin["assigned"] += 1
            margin["correct"] += int(hit)
            continue
        ctr["ties"] += int(list(possible.values()).count(best)>1)
        ctr["ask"] += int(k=="Q")
        weight = 2 if len(set(case["results"][t.probe]))==1 else 1
        ctr["weight"] += weight
        ctr["weighted_usable"] += weight*int(k is not None)
        ctr["weighted_correct"] += weight*int(hit)
        ctr["calibration"] += weight*possible.get(k,40)
        ctr["minimum"] += weight*best
        loss = test_loss(case,t,k,cost[t.key])
        ctr["test"] += weight*loss
        if k is not None:
            ctr["test_valid"] += weight*loss
        if t.arm in ("code","table"):
            s = strata[t.arm,stratum(case,t)]
            s["assigned"] += 1
            s["usable"] += int(k is not None)
            s["optimal"] += int(hit)
            s["weight"] += weight
            s["evaluation"] += weight*loss
            for rule,error in baselines(case,t,cost[t.key]).items():
                s[rule] += weight*error
        if t.arm in ("code","table") and decisive(case,t):
            blk = blocks[(case["package"],t.unit())][t.arm]
            require((t.invert,t.rate) not in blk,"duplicate decision")
            blk[t.invert,t.rate] = hit
    require(ids >= responses.keys(),"unassigned response")
    require(len(margins)==4 and all(r["assigned"]==112 for r in margins.values()),"control denominator")
    summaries = {}
    for name,v in sorted(groups.items()):
        item = dict(assigned=v["assigned"],usable=v["usable"],optimal=v["correct"])
        if v["weight"]:
            n = 40*v["weight"]
            item.update(ties=v["ties"],asked=v["ask"],
                        weighted_success=comparison(v["weighted_correct"],v["weight"]),
                        calibration=comparison(v["calibration"],n),
                        calibration_regret=comparison(v["calibration"]-v["minimum"],n),
                        evaluation=comparison(v["test"],n),
                        evaluation_usable=comparison(v["test_valid"],40*v["weighted_usable"])
                        if v["weighted_usable"] else None)
        summaries[name] = item
    return dict(assigned=len(ids),passes_all_four_margins=all(v["correct"]>=84 for v in margins.values()),
                margins={a+"_"+("switch" if b else "keep"):dict(v) for (a,b),v in sorted(margins.items())},
                primary=compare(blocks),by_condition=summaries,by_observation=describe(strata))
