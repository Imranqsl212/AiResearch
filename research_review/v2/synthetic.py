"""SYNTHETIC DATA only. Exercise normalized joins, never execution or collection.

All histories and events are fictional. Numeric roster IDs exercise ordering only.
Canonical request bodies are constructed offline. Responses are stipulated and
integer observations are worked out by hand from the fictional functions.
The flaky fixture injects one conflicting trace deliberately. These examples
cannot verify a transport, runtime, observer, real typed serializer or custody.
"""
from datetime import timedelta
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import frame, oracles as o, protocol as p, provenance as s, ledger as l
sys.path.pop(0)

TAG = "SYNTHETIC DATA"
SEED = 20261227
PATH = "src/fiction/example.py"
TEST = "tests/test_revision.py"
OLD = "tests/test_prior.py"
IMP = "from fiction.example import step\n"
T = s.START+timedelta(days=2)
H = timedelta(hours=1)
W,S = p.ARMS


def blob(text):
    return ("100644",text.encode())


def fingerprint(v):
    return frame.digest([TAG,SEED,v])


def source(i=0, case="positive"):
    repo = s.FRAME[i]
    same = case=="same_behavior"
    operator = "<=" if case=="ties" else "=="
    formula = f"value * 2 + {i}" if same else f"value + {i+1}"
    a,h,m = [fingerprint([i,role,formula,operator])[:40] for role in ("target","head","merge")]
    before = {PATH:blob(f"def step(value):\n    return value + {i}\n"),
              OLD:blob(IMP+"def test_prior():\n    assert step(0) >= 0\n")}
    after = before | {
        PATH:blob(f"def step(value):\n    return {formula}\n"),
        TEST:blob(IMP+f"def test_added():\n    assert step(0) {operator} {i if same else i+1}\n")}
    return dict(repo=repo, issue=4, pr=7, opened=T, pr_opened=T+2*H, merged=T+3*H,
                references=[(repo,4)], events=[(T+3*H,"pr",repo,7)], integrations=[(7,m)],
                versions=[(T,"Check step",f"{TAG}. Edge case in step")], last_edited=None,
                text_proof="unedited",branch="stable",default_status="unknown",
                target=a,head=h,merge_sha=m,merge_bases=[a],parents=[a,h],
                trees={a:before,h:after,m:dict(after)},history={h:(T+H,T+H,[T+H],[PATH,TEST])},
                evidence={k:fingerprint([i,k]) for k in s.PROOFS})


def page(repo, present, proof):
    return dict(repo=repo,after=None,next=None,items=[(7,T+2*H)] if present else [],
                proof=fingerprint([repo,proof]))


def catalog(n, case="positive"):
    if type(n) is not int or not 0<=n<=30:
        raise ValueError("synthetic count")
    inventories, rows, displays = {}, [], {}
    for i,r in enumerate(s.FRAME):
        inventories[r] = frame.reconcile(r,[page(r,i<n,0)],[page(r,i<n,1)])
        if i<n:
            c = s.validate(source(i,case))
            displays[r] = p.displays(c)
            rows.append(frame.Disposition(r,7,"eligible","static",fingerprint(i),c))
    integrations={r:{} for r in s.FRAME}
    for row in rows:
        integrations[row.repo][row.pr]=row.case.merge_sha
    chosen,_,_ = frame.freeze(inventories,{},rows,[],integration_census=integrations)
    codes = {r:(fingerprint(["code",r])[:32],displays[r][0]["secondary"] is not None) for r in chosen}
    calls,tests = frame.schedule(codes)
    locks = {code:(r,"component-"+str(s.FRAME.index(r)//2)) for r,(code,_) in codes.items()}
    tests_by_id = {code:displays[r][0] for r,(code,_) in codes.items()}
    options = json.loads((HERE/"design.json").read_bytes())["request"]
    p.require(options.pop("user_messages")==1 and options.pop("additional_messages")==0,
              "synthetic payload requires one user message")
    bind = {}
    for uid in calls:
        c,a,b = uid.split(".")
        message = dict(role="user",content=displays[locks[c][0]][1][a,b])
        bind[uid] = frame.digest(dict(options,messages=[message]))
    return locks,tests_by_id,bind,tests


SCENARIOS = ("positive","negative","zero_churn","mixed","ties","invalid","missing","label",
             "position","flaky","empty","one","short","same_behavior","blind","interrupted","resume")


def response(uid, case, i):
    _,arm,bits = uid.split(".")
    pick = arm==S
    if case=="negative" or case=="mixed" and i%2:
        pick = not pick
    if case=="zero_churn":
        pick ^= bits[0]=="1"
    if case=="blind":
        pick ^= bits=="11"
    if case=="invalid":
        return "bad JSON"
    if case=="label":
        return '"A"'
    if case=="position":
        return json.dumps(p.positions(bits)[0][0])
    return json.dumps(next(x for x,f in p.positions(bits) if (f=="merged")==pick))


def fixture(case, *, full_size=False):
    if case not in SCENARIOS:
        raise ValueError("unknown synthetic case")
    n = 0 if case=="empty" else 1 if case=="one" else 2
    if full_size:
        p.require(case=="mixed","full-size stress fixture")
        n=30
    locks,tests_by_id,bind,tests = catalog(n,case)
    rows = []
    for j,(uid,h) in enumerate(bind.items()):
        c,arm,bits = uid.split(".")
        state = "completed"
        cut = 0 if case=="missing" else 5
        if case in ("missing","short","interrupted") and j>=cut:
            state = "unsent" if j>cut or case=="short" else (
                "interrupted" if case=="interrupted" else "unknown")
        content = response(uid,case,list(locks).index(c)) if state=="completed" else None
        rows.append(dict(uid=uid,kind="answer",request=h,state=state,content=content))
    for uid in tests:
        c,kind,k = uid.split(".")
        f = o.ORDER[int(k)]
        pin = tests_by_id[c]["primary" if kind=="primary" else "secondary"]
        i = s.FRAME.index(locks[c][0])
        val = i if f=="previous" or case=="same_behavior" else i+1
        if case=="flaky" and k=="3" and kind=="primary":
            val = i+2
        passed = (val>=0 if kind=="unchanged" else val<=i+1 if case=="ties" else
                  val==(i if case=="same_behavior" else i+1))
        status = "pass" if passed else "assertion"
        observed = {"return":["int",val],"post_args":[["int",0]]}
        proof = {key:pin[key] for key in o.PINNED}
        proof.update(phase="call", hits=1, verified=True,origin=o.ORIGIN[status],
                     observation_sha256=frame.digest(observed),
                     implementation_sha256=pin[f+"_sha256"])
        rows.append(dict(uid=uid,kind="check",file=f,status=status,proof=proof))
    return rows


def simulate(case):
    """SYNTHETIC DATA. Only known scenarios can enter. Resume is offline replay, never resending."""
    rows = fixture(case)
    locks,cases,bind,tests = catalog((0 if case=="empty" else 1 if case=="one" else 2),case)
    study = l.binding(TAG,case,locks,cases,bind,tests)
    data,last = l.pack(TAG,study,case,rows)
    seal = frame.digest([TAG,study,case,len(rows),last])
    if case=="resume":
        first,h = l.pack(TAG,study,case,rows[:5])
        checkpoint = frame.digest([TAG,study,case,5,h])
        p.require(len(l.check(first,domain=TAG,study=study,scenario=case,seal=checkpoint))==5,
                  "verified prefix length")
        rest,end = l.pack(TAG,study,case,rows[5:],offset=5,previous=h)
        p.require(data==first+rest and last==end,"resume mismatch")
    result = l.replay(data,locks,cases,bind,tests,domain=TAG,study=study,scenario=case,seal=seal)
    primary = result["primary"]
    coverage = {"planned":result["coverage"]["matched"]["planned"]}
    for name,item in result["coverage"]["matched"].items():
        if name!="planned":
            coverage[name] = dict(item,rate=str(item["rate"]) if item["rate"] is not None else None)
    return dict(domain=TAG,seed=SEED,schema=l.SCHEMA,scenario=case,receipt=seal,
                repositories=len(locks),calls=len(bind),test_slots=len(tests),
                gain=None if not locks else [str(f) for f in result["panel"]["gain"]],
                matched=primary["counts"]["matched"],observed=result["observed"]["matched"],
                coverage=coverage,
                older=result["diagnostics"]["switches"])


def report():
    return (json.dumps([simulate(c) for c in SCENARIOS],sort_keys=True,indent=2)+"\n").encode()


if __name__=="__main__":
    sys.stdout.buffer.write(report())
