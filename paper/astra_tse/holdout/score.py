"""Score file choices against explicit calls on previously unused inputs."""
from collections import Counter
from fractions import Fraction
import json

from paper.astra_next.record import check
from .decision import (BOTH, FEE, HINDSIGHT, POLICIES, REGIMES, PROJECTS,
                       decision, events, losses, respond, total)
from .plan import PROBES

ADDITIONAL = ("probe0","probe1","mask","neutral")
TYPES = ("migration","local")
DEN = len(REGIMES)*20


def assessment(plan,loss,test):
    """Evaluate fixed calibration decisions. Fit hindsight policies only on complete blocks."""
    items = Counter()
    for q in REGIMES:
        for z,label,mass,policy in events(plan,q):
            choices = dict(policy)
            if test is not None:
                limits = decision(test,len(PROBES),plan["base"],label,q)
                choices.update(best_fixed=limits["fixed"],best_signal=limits["signal"],
                               known_mode=limits["ask_all"])
            for rule,action in choices.items():
                a,asked = respond(action,z)
                items[rule] += mass*loss[z][a]
                if rule.startswith("ask_"):
                    items[rule+"_questions"] += mass*asked
                if rule=="signal":
                    items["switch_mass"] += mass*a
                    items["signal_"+str(q)] += mass*loss[z][a]
        for name,idx,hide in (("probe0",0,False),("probe1",1,False),("mask",None,True)):
            for z,_,mass,d in events(plan,q,idx,hide):
                items[name] += mass*loss[z][d["signal"]]
    for z,_,mass,d in events(plan,5):
        items["neutral"] += len(REGIMES)*mass*loss[z][d["signal"]]
    check(items["mask"]==items["neutral"]==items["fixed"],"negative controls")
    check(items["signal"]==items["probe"+str(plan["probe"])],"chosen probe")
    check(items["signal_1"]+items["signal_9"]==items["signal"],"regime sum")
    check(items["ask_all_questions"]==DEN and all(0<=v<=DEN for v in items.values()),"score")
    return dict(items)


def observations(table,valid):
    """Check stability and report any differences. No outcome is filled from that identity."""
    rows = []
    for y in valid:
        for v in BOTH:
            for a in BOTH:
                file = v^a
                observed = table[v,file,y,None]
                counterpart = table[v,v,y,file]
                stable = sum(table[v,v,y,z]==table[v,file,y,z] for z in BOTH)
                rows.append(dict(probe=y,base=v,edit=a,stable=stable,agrees=int(observed==counterpart)))
    return rows


def unit(plan,table,valid):
    s,b = plan["source"],plan["base"]
    tests = {y:losses(table,s,b,y) for y in valid}
    test = total(list(tests.values())) if len(tests)==len(PROBES) else None
    rows = []
    for y,loss in tests.items():
        normal = all(json.loads(value)[0]=="ok" for (_,_,idx,_),value in table.items() if idx==y)
        values = plan["observations"][plan["probe"]]
        distinct = int(values[0]!=values[1])
        counts = Counter(sum(row) for row in loss)
        estimate = assessment(plan,loss,test)
        rows.append(dict(kind="migration" if s!=b else "local",source=s,base=b,probe=y,
                         calibration_input=plan["probe"],informative=distinct,normal=int(normal),
                         old_keep=loss[0][0],old_switch=loss[0][1],
                         new_keep=loss[1][0],new_switch=loss[1][1],
                         neither=counts[2],only_one=counts[1],both=counts[0],
                         denominator=DEN,**estimate))
    if test is not None:
        sums = {k:sum(row[k] for row in rows) for k in ("fixed","signal",*HINDSIGHT)}
        check(sums["known_mode"]<=sums["best_signal"]<=sums["best_fixed"]<=sums["fixed"],
              "hindsight bounds")
        check(sums["best_signal"]<=sums["signal"],"conditional bound")
    return rows


def summary(rows,planned=None):
    size = len(rows)
    if planned is None:
        planned = size
    check(planned>=size,"row count")
    fields = (*POLICIES,*ADDITIONAL,"switch_mass","signal_1","signal_9")
    if size and all("best_fixed" in r for r in rows):
        fields += HINDSIGHT
    sums = {k:sum(r[k] for r in rows) for k in fields}
    gain = sums["fixed"]-sums["signal"]
    doubtful = (planned-size)*DEN
    if planned:
        interval = [str(Fraction(gain+sign*doubtful,planned*DEN)) for sign in (-1,1)]
    else:
        interval = None
    def fraction(num,den=1):
        return str(Fraction(num,den*DEN*size)) if size else None
    clarify = {}
    for rule in POLICIES:
        if rule.startswith("ask_"):
            questions = sum(r[rule+"_questions"] for r in rows)
            clarify[rule] = dict(questions=questions,rate=fraction(questions),
                cost=fraction(10*sums[rule]+FEE*questions,10))
    out = dict(planned=planned,n=size,denominator=size*DEN,counts=sums,questions=clarify,
               gain=fraction(gain),gain_mass=gain,bounds=interval,
               rates={k:fraction(x*(2 if k in ("signal_1","signal_9") else 1)) for k,x in sums.items()})
    for key in ("neither","only_one","both","informative","normal"):
        out[key] = sum(r[key] for r in rows)
    check(out["neither"]+out["only_one"]+out["both"]==2*size,"attainability")
    return out


def analyze(tables,calibration):
    rows, consistency = [],[]
    for name in PROJECTS:
        table = tables.get(name,{})
        valid = [y for y in PROBES if sum(k[2]==y for k in table)==12]
        for r in observations(table,valid):
            consistency.append(dict(project=name,**r))
        for plan in calibration[name]:
            rows.extend(dict(project=name,**r) for r in unit(plan,table,valid))
    result = {}
    for kind in TYPES:
        selected = [r for r in rows if r["kind"]==kind]
        report = result[kind] = summary(selected,len(PROJECTS)*len(PROBES)*2)
        report["normal_returns"] = summary([r for r in selected if r["normal"]])
        report["by_display"] = {str(d):summary([r for r in selected if r["informative"]==d])
                                for d in BOTH}
        report["directions"] = {p:[summary([r for r in selected if r["project"]==p and
                                                r["source"]==s],len(PROBES)) for s in BOTH]
                                for p in PROJECTS}
        report["delete"] = {p:summary([r for r in selected if r["project"]!=p],
                                      (len(PROJECTS)-1)*len(PROBES)*2)["bounds"] for p in PROJECTS}
    return result,rows,consistency
