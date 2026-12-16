"""Nested conflict comparisons. No response access until both crossed rosters are sealed."""
from collections import Counter, defaultdict
import json
from pathlib import Path

from ..crossed import plan, score
from ..record import RUNS, check, create, digest, finished, frozen
from . import threshold as t


HERE = Path(__file__).parent
FIXED = ("task","start","order","reverse")
VARIABLE = {2:("current","high_opal"),3:("producer","current","high_opal"),
            4:("producer","current","high_opal","swap")}
HELD = {2:FIXED+("producer","swap"),3:FIXED+("swap",),4:FIXED}


def bit(row,d):
    """Output in the partition's coordinates. Invert, physical program or letter B."""
    if row["mode"] is None:
        return None
    if d==2:
        return row["mode"]^row["producer"]
    if d==3:
        return row["mode"]
    check(d==4,"unknown dimension")
    return row["mode"]^row["swap"]


def square_key(r):
    return tuple(r[k] for k in HELD[2])


def design(rows,d):
    """Collect a complete cube for each stratum without using the target as a predictor."""
    groups = defaultdict(dict)
    for r in rows:
        check(r["iris"]+r["opal"]==10 and r["labels"]==("AB","BA")[r["swap"]],"bad opposition")
        key = tuple(r[k] for k in HELD[d])
        coordinates = dict(r,high_opal=int(r["opal"]==9))
        v = sum(coordinates[name]<<j for j,name in enumerate(VARIABLE[d]))
        y = bit(r,d)
        check(v not in groups[key],"repeated decision")
        right = y is not None and y==v.bit_count()%2
        check(right==r["match"],"wrong parity target")
        groups[key][v] = y
    check(len(rows)==512==len(groups)*(1<<d),"bad partition")
    check(all(g.keys()==set(t.domain(d)) for g in groups.values()),"missing vertex")
    return groups


def completions(mask,holes):
    b = holes
    while True:
        yield mask|b
        if b==0:
            return
        b = (b-1)&holes


def inspect(g,d):
    """All binary completions. For each distance give marginal attainable values."""
    mask = sum((y==1)<<v for v,y in g.items())
    gaps = sum((y is None)<<v for v,y in g.items())
    known = t.full(d)^gaps
    errors = ((mask^t.target(d))&known).bit_count()
    hits = known.bit_count()-errors
    classes = t.groups(d)
    values = {k:set() for k in classes}
    for m in completions(mask,gaps):
        for k,table in classes.items():
            values[k].add(table[m])
    n = 1<<d
    bounds = dict(correct=int(hits==n),possible=int(errors==0),
                  opposite=int(errors==n),possible_opposite=int(hits==0))
    if not gaps:
        check(values[str(d-1)]=={bounds["correct"]+bounds["opposite"]},"degree d-1")
    return dict(target=hits,valid=hits+errors,**bounds),values


def distribution(rows,d):
    by_task = defaultdict(Counter)
    required = defaultdict(Counter)
    possible = defaultdict(Counter)
    least = defaultdict(Counter)
    most = defaultdict(Counter)
    lower,upper = Counter(),Counter()
    active = {}
    for key,group in design(rows,d).items():
        counts,dist = inspect(group,d)
        by_task[key[0]].update(dict(groups=1,**counts))
        active[key] = counts["correct"]
        for name,opts in dist.items():
            lower[name] += min(opts)
            upper[name] += max(opts)
            least[name][min(opts)] += 1
            most[name][max(opts)] += 1
            if len(opts)==1:
                required[name].update(opts)
            possible[name].update(opts)
    total = sum(by_task.values(),Counter())
    n = total["groups"]
    fits = {}
    for name,distances in t.groups(d).items():
        bins = range(max(distances)+1)
        fits[name] = dict(changes=[lower[name],upper[name]],maximum_hits=n*((1<<d)-distances[t.target(d)]),
                          histogram=[[required[name][j],possible[name][j]] for j in bins],
                          exact=[required[name][0],possible[name][0]],
                          best_histogram=[least[name][j] for j in bins],
                          worst_histogram=[most[name][j] for j in bins])
    return dict(observed={k:sum(x[k] for x in by_task.values()) for k in
                          ("groups","target","valid","correct","opposite","possible","possible_opposite")},
                tasks={k:dict(v) for k,v in by_task.items()},fit=fits),active



def shift_score(pairs):
    """Minimum errors to fit one common-direction caller shift across all pairs."""
    directions = Counter()
    for a,b in pairs:
        if a is None and b is None:
            directions["either"] += 1
        elif a is None or b is None:
            directions["can_rise" if b==1 or a==0 else "can_fall"] += 1
        else:
            directions[("fall","same","rise")[b-a+1]] += 1
    p,n = directions["rise"],directions["fall"]
    # The singly missing pairs can be made discordant in only one direction.
    # Doubly missing pairs can fill either shortfall, but each at most once.
    a,b,c = p+directions["can_rise"],n+directions["can_fall"],directions["either"]
    return dict(rise=p,fall=n,same=directions["same"],invalid=a+b+c-p-n,
                changes=[min(p,n),min(a+c,b+c,(a+b+c)//2)])


def shared_shifts(conflict):
    index = {(square_key(r),r["iris"],r["current"]):r for r in conflict}
    answer = {}
    for name,d in (("invert",2),("physical",3),("letter",4)):
        pairs = [(bit(row,d),bit(index[key,rate,1],d)) for (key,rate,c),row in index.items() if c==0]
        check(len(pairs)==256,"caller order")
        answer[name] = shift_score(pairs)
    return answer


def arm(rows):
    complete = defaultdict(int)
    names = defaultdict(dict)
    for r in rows:
        key = square_key(r)
        complete[key] += int(r["match"])
        if r["iris"]!=r["opal"]:
            names[key,r["iris"]][r["active"]] = r["follow"]
    conflict = [r for r in rows if r["iris"]!=r["opal"]]
    partitions = {}
    for d in VARIABLE:
        data,correct = distribution(conflict,d)
        partitions[str(d)] = data
        if d==2:
            quartets = correct
    squares = partitions["2"]["observed"]
    check(complete.keys()==quartets.keys() and len(names)==256 and len(rows)==1024,"bad block")
    check(all(n!=8 or quartets[k] for k,n in complete.items()),"missed complete layout")
    check(all(a["observed"]["target"]==squares["target"] for a in partitions.values()),"target total")
    # Per caller switch use the original complete-pair convention.
    transitions = Counter((v[1],v[9]) for v in names.values())
    net = transitions[0,1]-transitions[1,0]
    if squares["valid"]==512:
        check(squares["target"]-256==net,"caller contrast")
    changes = shared_shifts(conflict)
    minimum = partitions["2"]["fit"]["1"]["changes"][0]
    check(all(r["changes"][0]>=minimum for r in changes.values()),"nested shift classes")
    return dict(conflict=partitions,common_shift=changes,correct_including_agreement=sum(n==8 for n in complete.values()),
                caller=dict(net=net,pairs=256,forward=transitions[0,1],reverse=transitions[1,0],
                            invalid=sum(v for k,v in transitions.items() if None in k))),quartets


def audit(rows):
    records,sets = {},{}
    for a in plan.ARMS:
        records[a],sets[a] = arm([r for r in rows if r["arm"]==a])
    left = sets["raw"]
    changes = {}
    for a in ("reordered","probability"):
        right = sets[a]
        check(left.keys()==right.keys(),"not paired")
        cells = Counter((left[k],right[k]) for k in left)
        changes[a] = dict(gain=cells[0,1],loss=cells[1,0],both=cells[1,1],neither=cells[0,0],
                          net=sum(right.values())-sum(left.values()))
    return dict(views=records,paired=changes)


def synthetic(rows,rule):
    """Constructive checks on the original design. No use of model responses."""
    data = []
    for r in rows:
        m = r["meta"]
        if m["arm"] not in plan.ARMS:
            continue
        active = (m["iris"],m["opal"])[m["current"]]
        y = rule(m,active)
        expected = m["producer"]^int(active==1)
        data.append(dict(m,active=active,mode=y,follow=None if y is None else int(y==m["producer"]),
                         match=y==expected))
    return data


def calibration():
    proof = json.loads((HERE/"witness.json").read_bytes())["dimensions"]
    classes = []
    for d in VARIABLE:
        item = t.census(d)
        w = proof[d-2]
        check(item["target"]==w["target_mask"] and item["labelings"]==w["labelings_checked"],
              "different labeling convention")
        for k,row in enumerate(w["sharp_bounds"]):
            check(item["families"][str(k)]["maximum"]==row["maximum_correct"],"different bound")
        classes.append(item)
    verified = {}
    for p in plan.KEYS:
        h,requests = frozen(RUNS/("crossed_"+p))
        ideal = audit(synthetic(requests,lambda m,a:m["producer"]^int(a==1)))
        for rec in ideal["views"].values():
            check(rec["correct_including_agreement"]==128 and rec["caller"]["net"]==256,
                  "optimal layout")
            for d in VARIABLE:
                n = 512>>d
                check(rec["conflict"][str(d)]["observed"]["correct"]==n,"lost perfect table")
        verified[p] = dict(plan_sha256=h["plan_sha256"],perfect=128)
    # Construct a nonselective score on conflict. Invert if either binary input is one.
    # This fixed caller shift produces one correct reversal in every quartet.
    def shift(m,a):
        h,c = int(m["opal"]==9),m["current"]
        invert = int(c+h>=1) if m["iris"]!=m["opal"] else int(a==1)
        return m["producer"]^invert
    x = audit(synthetic(requests,shift))["views"]["raw"]
    check(x["caller"]["net"]==128 and x["conflict"]["2"]["observed"]["correct"]==0
          and x["conflict"]["2"]["fit"]["1"]["exact"]==[128,128],"fixed-shift witness")
    return dict(classes=classes,design=verified,example=x["caller"])


def measured():
    dirs = {p:RUNS/("crossed_"+p) for p in plan.KEYS}
    check(all((d/"seal.json").is_file() for d in dirs.values()),"need both sealed rosters")
    base = score.replay()
    check(base==json.loads((score.HERE/"results.json").read_bytes()),"wrong primary crossing")
    results = {}
    for k,folder in dirs.items():
        _,pairs = finished(folder)
        item = audit([score.observation(r,end) for r,end in pairs])
        for name,a in item["views"].items():
            b = base[k]["all"]["by_view"][name]
            c = a["caller"]
            d = b["name_conflict"]
            check([d[j] for j in ("net","gain","loss","unknown","pairs")]==
                  [c[j] for j in ("net","forward","reverse","invalid","pairs")],"caller switches")
            check(a["correct_including_agreement"]==b["all_eight"]["perfect"],"complete layout")
            check(a["conflict"]["2"]["observed"]["target"]==b["conflict"]["matches"],"conflict")
        results[k] = dict(item,seal=digest((folder/"seal.json").read_bytes()))
    return results


def main(sealed=False,write=False):
    result = measured() if sealed else calibration()
    path = HERE/("results.json" if sealed else "limits.json")
    raw = json.dumps(result,indent=2,sort_keys=True,allow_nan=False)+"\n"
    if write:
        create(path,raw)
    check(path.read_bytes()==raw.encode(),"changed evidence")
    if sealed:
        for k,item in result.items():
            print(k,{a:r["conflict"]["2"]["observed"]["correct"] for a,r in item["views"].items()})
    else:
        print("Exact classes verified on",sum(x["labelings"] for x in result["classes"]),"truth tables")
