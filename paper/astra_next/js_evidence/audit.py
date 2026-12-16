"""Offline audit of the selected adapter options. No response logs or model execution."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

if __package__:
    from .rules import answer, yaml_text
else:
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from rules import answer, yaml_text

HERE = Path(__file__).resolve().parent
BANK = HERE.parent/"cases/js"
INPUTS = ("probes.json", "measure.mjs", "../cases/js/cases.json", "../cases/js/package.json",
          "../cases/js/package-lock.json")
PAIRS = (("C08","C09"), ("C11","C12"), ("C15","C16"), ("C19","C20"),
         ("C23","C24"), ("C27","C28"), ("C31","C32"))
TASKS = [x for p in PAIRS for x in p]
PROBE = 8
SIBLING_OFFSET = 9
VISIBLE = (0,)
HIDDEN = tuple(range(1,8))
EIGHT = VISIBLE+HIDDEN
WIDTHS = (-1, *range(1,81))
PARTS = {"shown":VISIBLE, "held_out":HIDDEN, "original":EIGHT}
# Common option order when the sibling changes from absent to explicit.
# Each pair has two interpretations of the same function, except for YAML.
MULTI = ((3,1,2,0), (0,2,1,3), None, (3,1,2,0), (3,1,2,0), (0,2,1,3), (3,1,2,0))


def check(test, message):
    if not test:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def encoded(obj, ordered=False):
    return json.dumps(obj,sort_keys=not ordered,ensure_ascii=False,allow_nan=False,separators=(",",":"))


def same(x,y):
    return encoded(x)==encoded(y)


def digest(b):
    return sha256(b).hexdigest()


def load():
    original = read(BANK/"receipt.json")
    receipt = read(HERE/"receipt.json")
    pins = {p:digest((HERE/p).read_bytes()) for p in INPUTS}
    check(receipt["pins"]==pins, "changed measurement inputs or code")
    check(receipt["node"]==original["node"], "unexpected reference runtime")
    for k in ("cases.json","package.json","package-lock.json"):
        check(pins["../cases/js/"+k]==original["sha256"][k], "source drift "+k)
    catalog = read(BANK/"cases.json")
    cases = {r["id"]:r["examples"] for r in catalog if r["id"] in TASKS}
    check(list(cases)==list(receipt["records"])==TASKS, "task census")
    groups = read(HERE/"probes.json")
    probes = {uid:x for ids,x in groups.items() for uid in ids.split(",")}
    check(len(groups)==8 and list(probes)==TASKS, "probe census")
    return cases,probes,receipt


def validate_task(uid, old, extra, rows):
    check(len(old)==8, "original test count")
    check(not any(same(extra,e["input"]) for e in old), "repeated input")
    for j in (*EIGHT,PROBE):
        x = old[j]["input"] if j<8 else extra
        labels = old[j]["outputs"] if j<8 else [None,None]
        actual = rows[j]
        check(len(actual)==4, "missing option states")
        predicted = [answer(uid,x,side,changed,labels[side]) for changed in (False,True)
                     for side in (0,1)]
        check(same(actual,predicted), f"{uid} independent check, row {j}")
        if j<8:
            check(same(actual[:2],labels), f"{uid} baseline drift, row {j}")
    check(not same(rows[0][0],rows[0][1]), uid+" displayed modes collide")
    check(len(set(map(encoded,rows[8])))==(2 if uid=="C16" else 4),uid+" probe signatures")


def cross_check(records, a, b, perm):
    n = 17 if perm else 9
    check(len(records[a])==len(records[b])==n, "borrowed call count")
    if perm is None:
        return
    for i in range(9):
        # The extra witness at position 8 is shared. Original calls are borrowed in order.
        j = SIBLING_OFFSET+i if i<8 else PROBE
        for left,right in ((a,b),(b,a)):
            baseline = records[left][i]
            other = records[right][j]
            check(same(baseline, [other[k] for k in perm]), f"{left} and {right} settings disagree")


def signatures(rows,indices):
    return len({encoded([rows[i][k] for i in indices]) for k in range(4)})


def undetected(rows, side, column, indices):
    return all(same(rows[i][side],rows[i][column]) for i in indices)


def compare(rows,indices):
    counts = Counter()
    for s in (0,1):
        for name, i in (("opposite",1-s), ("sibling",s+2), ("both",3-s)):
            counts[name] += undetected(rows,s,i,indices)
    return dict(counts, signatures=signatures(rows,indices))


def recoverable(rows,indices):
    """A task and its output vector identify one group of observationally equal settings."""
    groups = {}
    for col in range(4):
        signature = encoded([rows[i][col] for i in indices])
        groups.setdefault(signature,[]).append(col)
    # In the tested settings the *requested* option remains identifiable.
    check(all(len({i%2 for i in group})==1 for group in groups.values()), "focal drift")
    return list(groups.values())


def minimum(rows, a, b):
    """Distinguish 4 settings jointly over the paired 14 withheld inputs."""
    keys = {**{i:f"{a}/{i}" for i in HIDDEN}, **{i+9:f"{b}/{i}" for i in HIDDEN}}
    for n in range(1,len(keys)+1):
        winners = [c for c in combinations(keys,n) if signatures(rows,c)==4]
        if winners:
            return dict(size=n,solutions=len(winners),example=[keys[i] for i in winners[0]])
    raise ValueError("joint pool insufficient")


def width_study(old, extra, hashes):
    phrases = [e["input"] for e in old]+[extra]
    check(len(extra)==81, "width probe length")
    words = {w:[yaml_text(x,w) for x in phrases] for w in WIDTHS}
    reconstructed = {str(w):digest(encoded(out).encode()) for w,out in words.items()}
    check(hashes==reconstructed, "width family disagreement")
    def compatible(wanted, js):
        return [w for w in WIDTHS if all(words[w][i]==words[wanted][i] for i in js)]
    schedules = {**PARTS, "augmented":EIGHT+(8,), "replace":(*HIDDEN[:-1],8)}
    return {k:{str(w):compatible(w,idx) for w in (18,-1)} for k,idx in schedules.items()}


def alternative(cases,probes,records):
    """Candidate replacement for the hidden-only criterion, with the old grades intact."""
    moves = {}
    for j,pair in enumerate(PAIRS):
        for uid, peer in (pair,pair[::-1]):
            rows = records[uid]
            if signatures(rows,HIDDEN)==4:
                continue
            cut = max(i for i in HIDDEN if same(*rows[i][:2]))
            borrow = MULTI[j] is not None
            take = SIBLING_OFFSET+1 if borrow else PROBE
            x = cases[peer][1]["input"] if borrow else probes[uid]
            y = rows[take][:2]
            expected = [answer(uid,x,s,False) for s in (0,1)]
            check(same(y,expected), uid+" added check needs review")
            check(not any(same(x,e["input"]) for e in cases[uid]), "reused task input")
            fixed = tuple(i for i in HIDDEN if i!=cut)+(take,)
            check(signatures(rows,fixed)==(2 if uid=="C16" else 4),uid+" insufficient replacement")
            separating = sum(not same(*rows[i][:2]) for i in fixed)
            check(4<=separating<7, "insufficient shared controls")
            moves[uid] = dict(remove=cut, origin=(peer+"/1" if borrow else "probes/"+uid),
                              input=x, outputs=y, separating_after=separating)
    return moves


def report():
    cases, probes, receipt = load()
    records = receipt["records"]
    details, costs = {},{}
    for (a,b), perm in zip(PAIRS,MULTI,strict=True):
        for uid in (a,b):
            rows = records[uid]
            validate_task(uid,cases[uid],probes[uid],rows)
            separating = [i for i in HIDDEN if not same(*rows[i][:2])]
            check(4<=len(separating)<7,uid+" inconsistent controls")
            check(len({encoded(e["input"]) for e in cases[uid]})==8,uid+" duplicate input")
            details[uid] = dict(separating=separating,
                                **{k:compare(rows,index) for k,index in PARTS.items()},
                                drift_indices=[[i for i in EIGHT if not same(rows[i][s],rows[i][s+2])]
                                               for s in (0,1)])
        cross_check(records,a,b,perm)
        if perm:
            check({encoded(e["input"]) for e in cases[a]}.isdisjoint(
                {encoded(e["input"]) for e in cases[b]}),"distinct task pools required")
            costs[a+"+"+b] = minimum(records[a],a,b)
    widths = width_study(cases["C16"],probes["C16"],receipt["widths"])
    moves = alternative(cases,probes,records)
    totals = {}
    for k in PARTS:
        cells = [r[k] for r in details.values()]
        active = [uid for uid in TASKS if uid!="C16"]
        groups = [recoverable(records[uid],PARTS[k]) for uid in active]
        totals[k] = dict(targets=2*len(cells),active_targets=2*(len(cells)-1),
                         undetected_opposite=sum(r["opposite"] for r in cells),
                         undetected_both=sum(r["both"] for r in cells),
                         undetected_sibling_active=sum(r["sibling"] for r in cells)-details["C16"][k]["sibling"],
                         configurations=4*len(active),
                         recoverable_configurations=sum(map(len,groups)),
                         by_signature_count=dict(sorted(Counter(str(r["signatures"]) for r in cells).items())))
    augmented = {u:dict(input=probes[u], reference=r[8][:2], changed_setting=r[8][2:]) for u,r in records.items()}
    calls = 4*sum(map(len,records.values())) + 9*len(WIDTHS)
    summary = dict(receipt_sha256=digest((HERE/"receipt.json").read_bytes()),
                   distinct_extra_inputs=len({encoded(x) for x in probes.values()}),
                   library_calls_per_order=calls,
                   hidden=len(HIDDEN)*len(cases),
                   separating=sum(len(r["separating"]) for r in details.values()),
                   totals=totals, task=details, minimum_joint_sets=costs, widths=widths)
    return {"results.json":summary,"extensions.json":{"probes":augmented,"substitutions":moves}}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    files = report()
    for name, doc in files.items():
        target = HERE/name
        raw = (json.dumps(doc,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode("utf8")
        if args.write:
            with target.open("xb") as f:
                f.write(raw)
        check(target.read_bytes()==raw, "saved report differs "+name)
    result = files["results.json"]
    print("Verified",result["library_calls_per_order"],"responses per order in the reference record.")
    print("Hidden inputs",result["hidden"],"separating",result["separating"])
    print("Sibling changes missed at the visible input, hidden inputs, and both",
          [result["totals"][k]["undetected_sibling_active"] for k in PARTS], "of 26")
    print("Counterfactual substitutions",len(files["extensions.json"]["substitutions"]))
