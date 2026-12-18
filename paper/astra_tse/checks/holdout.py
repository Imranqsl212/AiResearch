"""Recount the new migration test via explicit decks and equality classes of the observations."""
from collections import Counter,defaultdict
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from . import behavior,fresh
from .recount import canonical

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT/"holdout"
OUT = ROOT/"results"
STAMP = "c7c8a579931516973fe46e5ff4c184de5ce6f6f40d30762d8bb3aa387ef63502"
SIDES = ("old","new")
KEYS = ("fixed","signal","literal","keep","switch","follow","oppose","wrong_law",
        "ask_all","ask_fixed","ask_signal","best_fixed","best_signal","known_mode",
        "mask","neutral","probe0","probe1","signal_1","signal_9","switch_mass")


def addresses():
    old,cases,logs = fresh.original()
    anchors = json.loads((RUN/"design.json").read_bytes())
    assert fresh.sign(anchors)==STAMP and anchors["previous"]==fresh.sign(old)
    for rel,digest in anchors["inputs"].items():
        assert sha256((RUN/rel).read_bytes()).hexdigest()==digest
    dataset = {}
    for p,files in logs.items():
        cal = {}
        for v,rec in files.items():
            for r in rec["calls"]:
                if r["seen"]:
                    cal[v,r["probe"],r["choice"]] = canonical(r["observation"])
        if len(cal)==24:
            assert any(all(json.loads(cal[v,y,None])[0]=="ok" for v in SIDES) for y in range(2))
            dataset[p] = cal
    assert len(dataset)==7
    addresses = []
    for y,p,file,c in product(range(4),sorted(dataset),fresh.LABELS,(None,0,1)):
        source = logs[p][file]
        addresses.append(dict(position=len(addresses)+1,case=cases[p]["id"],project=p,
            side=file.removesuffix("_patch"),edit="_" in file,variant=file,
            tree=source["tree"],target=source["target"],choice=c,probe=y))
    assert fresh.sign(addresses)==anchors["schedule_sha256"] and len(addresses)==anchors["calls"]==336
    return addresses,cases,dataset


def observations(pairs,calls):
    tasks,cases,cal = addresses()
    chain = STAMP
    dates,resources = [],[]
    tables = defaultdict(dict)
    assert len(pairs)==len(tasks)==len(calls)
    for t,(start,end) in zip(tasks,pairs,strict=True):
        p,v,y,c = t["project"],t["variant"],t["probe"],t["choice"]
        a = cases[p]
        req = dict(file=a["module"],function=a["function"],parameter=a["parameter"],
                   project=p,values=[a[k]["default"] for k in SIDES],def_line=a[t["side"]]["def_line"],
                   probe=y,choice=c)
        assert canonical(t)==canonical(start["task"]) and start["previous"]==chain
        assert start["request"]==fresh.sign(req) and fresh.sign(start)==end["start"]
        dates.extend((datetime.fromisoformat(start["utc"]),datetime.fromisoformat(end["utc"])))
        call = end["call"]
        assert canonical([y,c])==canonical([call["probe"],call["choice"]])
        key = (v,y,c)
        assert key not in tables[p]
        literal = SIDES.index(t["side"])^int(t["edit"]) if c is None else c
        typed = behavior.typed(req["values"][literal])
        seq = call["seen"]
        assert all(x==typed for x in seq)
        value = canonical(call["observation"])
        if seq:
            tables[p][key] = value
        status = call["observation"][0] if seq else "untraced"
        item = calls.pop((str(t["position"]),))
        behavior.check(item,project=p,variant=v,probe=y,setting="omit" if c is None else SIDES[c],
                       entries=len(seq),status=status,result=value)
        resources.append(end["usage"])
        chain = fresh.sign(end)
    assert not calls and sorted(dates)==dates
    return cal,tables,chain,resources


def mismatch(data,ref,base,y):
    options = (base,base+"_patch")
    return {(z,k):int(data[ref,y,z]!=data[option,y,None])
            for k,option in enumerate(options) for z in (0,1)}


def one_case(losses,subset):
    """Exhaust the two actions and the four policies available with perfect answers."""
    def error(a,b):
        return sum(x[z,b if z else a] for x in losses for z in subset)
    risk,action = min((error(k,k),k) for k in (0,1))
    best = [min((sum(x[z,j] for x in losses),j) for j in (0,1))[1] for z in (0,1)]
    revealed = min(error(a,b) for a,b in product(range(2),repeat=2))
    assert error(*best)==revealed
    prefer_question = 5*(risk-revealed)>len(subset)*len(losses)
    return action,best if prefer_question else action,best

def block(calls,tests,ref,base,book):
    before = [mismatch(calls,ref,base,y) for y in range(2)]
    after = [mismatch(tests,ref,base,y) for y in range(4)]
    chosen = next((n for n in range(2) if calls[ref,n,0]!=calls[ref,n,1]),0)
    steady,ask_fixed,always = one_case(before,(0,1))
    fixed_best = one_case(after,(0,1))[0]
    assert book["base"]==SIDES.index(base) and book["source"]==SIDES.index(ref)
    assert book["probe"]==chosen
    assert book["loss"]==[[sum(c[z,a] for c in before) for a in (0,1)] for z in (0,1)]
    assert book["observations"]==[[calls[ref,y,z] for z in (0,1)] for y in (0,1)]
    counts = [Counter() for _ in after]
    for display in (chosen,1-chosen):
        panels = {}
        for q in (1,5,9):
            g = defaultdict(list)
            for z,slot in product(range(2),range(10)):
                used = z if slot<q else 1-z
                g[calls[ref,display,used]].append((z,used))
            assert sum(map(len,g.values()))==20
            panels[q] = g
        for q,groups in panels.items():
            for seen,group in groups.items():
                clients = [z for z,w in group]
                w = {producer for z,producer in group}
                flip = [z for z,t in panels[10-q][seen]]
                action,ask,_ = one_case(before,clients)
                invert = one_case(before,flip)[0]
                hindsight,_,known = one_case(after,clients)
                key = "?" if len(w)>1 else str(next(iter(w)))
                follow = oppose = 0
                if len(w)==1:
                    follow = int(SIDES[int(key)]!=base)
                    oppose = 1-follow
                native = SIDES.index(base)
                literal = int(clients.count(1-native)>clients.count(native))
                choices = dict(fixed=steady,signal=action,wrong_law=invert,follow=follow,
                    literal=literal,oppose=oppose,keep=0,switch=1,ask_fixed=ask_fixed,
                    ask_all=always,ask_signal=ask)
                assert book["actions"][str(q)][key]==choices
                if q==5:
                    assert action==steady
                    continue
                if display!=chosen:
                    for z in clients:
                        for y,x in enumerate(after):
                            counts[y]["probe"+str(display)] += x[z,action]
                    continue
                choices.update(best_fixed=fixed_best,best_signal=hindsight,known_mode=known,
                               mask=steady,neutral=steady)
                choices["probe"+str(display)] = action
                for z in clients:
                    for y,x in enumerate(after):
                        counts[y]["switch_mass"] += action
                        counts[y]["signal_"+str(q)] += x[z,action]
                        for method,policy in choices.items():
                            asked = isinstance(policy,list)
                            a = policy[z] if asked else policy
                            counts[y][method] += x[z,a]
                            if method.startswith("ask_"):
                                counts[y][method+"_questions"] += int(asked)
    for y,outcome in enumerate(after):
        row = dict(counts[y])
        row.update(probe=y,denominator=40,calibration_input=chosen,
                   informative=int(calls[ref,chosen,0]!=calls[ref,chosen,1]),
                   old_keep=outcome[0,0],old_switch=outcome[0,1],
                   new_keep=outcome[1,0],new_switch=outcome[1,1],
                   normal=int(all(json.loads(v)[0]=="ok" for (_,idx,_),v in tests.items() if idx==y)))
        possible = [sum(outcome[i,j]==0 for j in (0,1)) for i in range(2)]
        row.update(neither=possible.count(0),only_one=possible.count(1),both=possible.count(2))
        yield row


def group(rows,report):
    n = len(rows)
    assert report["n"]==report["planned"]==n and report["denominator"]==n*40
    for field in ("normal","informative","neither","only_one","both"):
        assert sum(x[field] for x in rows)==report[field]
    if not n:
        assert report["bounds"] is None
        return
    assert set(report["rates"])==set(KEYS)
    def average(field,divisor=40):
        return sum(Fraction(r[field],divisor) for r in rows)/n
    for feature in KEYS:
        div = 20 if feature in ("signal_1","signal_9") else 40
        value = average(feature,div)
        assert str(value)==report["rates"][feature] and value*div*n==report["counts"][feature]
        if feature.startswith("ask_"):
            rate = average(feature+"_questions")
            assert report["questions"][feature]==dict(questions=rate*40*n,rate=str(rate),cost=str(value+rate/5))
    gain = average("fixed")-average("signal")
    assert report["gain"]==str(gain) and report["gain_mass"]==gain*n*40
    assert report["bounds"]==[str(gain),str(gain)]


def check_totals(rows,data):
    for kind in ("migration","local"):
        only = [r for r in rows if r["kind"]==kind]
        report = data[kind]
        group(only,report)
        group([r for r in only if r["normal"]],report["normal_returns"])
        for i in (0,1):
            group([r for r in only if r["informative"]==i],report["by_display"][str(i)])
        for p in set(r["project"] for r in rows):
            for source in (0,1):
                group([r for r in only if r["project"]==p and r["source"]==source],
                      report["directions"][p][source])
            other = [r["fixed"]-r["signal"] for r in only if r["project"]!=p]
            assert report["delete"][p]==[str(Fraction(sum(other),len(other)*40))]*2


def verify():
    data = json.loads((OUT/"holdout.json").read_bytes())
    reads = list(fresh.evidence(RUN/"calls.jsonl.gz"))
    calls = behavior.indexed("holdout_calls","position")
    reports = behavior.indexed("holdout","project","source","base","probe")
    checks = behavior.indexed("holdout_checks","project","base","edit","probe")
    cal,test,chain,resources = observations(reads,calls)
    stats = data["dispatch"]
    assert stats["last_receipt"]==chain and stats["design"]==STAMP
    assert stats["received"]==stats["planned"]==336 and not stats["unresolved"]+stats["unstarted"]
    assert stats["events"]==sum(len(b["call"]["seen"]) for a,b in reads)
    assert stats["status"]==Counter(b["call"]["observation"][0] for a,b in reads)
    assert stats["peak_worker_kib"]==max(r["peak_kib"] for r in resources)
    assert stats["cpu_with_monitor"]==round(sum(r["cpu"] for r in resources),4)
    frozen = json.loads((RUN/"calibration.json").read_bytes())
    assert fresh.sign(frozen)==json.loads((RUN/"design.json").read_bytes())["calibration_sha256"]
    assert set(cal)==set(test)==set(frozen)
    full,agree,stable = [],0,0
    for p,t in test.items():
        assert len(t)==48
        for file,y in product(fresh.LABELS,range(4)):
            base = file.removesuffix("_patch")
            i = SIDES.index(base)
            switched = int(file!=base)
            matches = sum(t[file,y,k]==t[base,y,k] for k in (0,1))
            same = t[file,y,None]==t[base,y,i^switched]
            behavior.check(checks.pop((p,str(i),str(switched),str(y))),agrees=same,stable=matches)
            agree += same
            stable += matches*switched
        for i,(s,b) in enumerate(product(SIDES,repeat=2)):
            for row in block(cal[p],t,s,b,frozen[p][i]):
                left,right = SIDES.index(s),SIDES.index(b)
                actual = dict(project=p,kind="local" if s==b else "migration",source=left,base=right,**row)
                stored = reports.pop((p,str(left),str(right),str(row["probe"])))
                assert {k:str(value) for k,value in actual.items()}==stored, (p,s,b,row["probe"])
                full.append(actual)
    assert not reports and not checks
    assert data["consistency"]==dict(files=112,agree=agree,stable=stable)
    check_totals(full,data)
    print("Independently reconstructed",len(reads),"calls and",len(full),"input-directions using explicit decks.")


if __name__=="__main__":
    verify()
