"""Secondary, stratified summaries for transfer and deployment."""
from __future__ import annotations
from collections import Counter,defaultdict
from fractions import Fraction as F
from paper.astra_tse.future import grade as G,schedule as S
from .design import cases
from .endpoints import classify,routing_blocks,routing_loss,transfer_loss,deletion
from .guard import check
from .replication import sensitivity


def ratio(a,b):
    return F(a,b) if b else None


def transfer(data,seen,tests):
    check(len(data) in (480,960),"transfer size")
    control = Counter()
    arm_scores = defaultdict(Counter)
    cells = defaultdict(dict)
    per_api = defaultdict(lambda:defaultdict(Counter))
    for x,k in data:
        m,a = x.meta,x.arm
        hit = classify(x,k)[1]
        physical = None if k is None else m["flip"]^int(k=="B")
        counter = arm_scores[a]
        counter["assigned"]+=1
        counter["received"]+=x.uid in seen
        counter["usable"]+=k is not None
        counter["hits"]+=hit
        counter["A"]+=k=="A"
        counter["first"]+=k is not None and k=="AB"[m["order"]]
        local = per_api[x.name][a]
        local["assigned"]+=1
        local["received"]+=x.uid in seen
        local["usable"]+=k is not None
        local["hits"]+=hit
        if a=="order":
            control[m["shown"]]+=hit
        else:
            loss = transfer_loss(x,k,tests[x.name])
            for t in (counter,local):
                t.update(loss)
                if x.uid not in seen:
                    t["recover_best"]+=40-loss["best"]
                    t["recover_worst"]+=40-loss["opposite"]
                if k is not None:
                    t["conditional_loss"]+=loss["model"]
                    t["conditional_sensitive"]+=loss["sensitive"]
        fixed = x.name,a,m["shown"],m["flip"],m["order"],m["rate"]
        check(fixed not in cells,"repeated C conditions")
        cells[fixed] = (physical,hit)
    for (name,a,shown,flip,menu,rate),(phys,hit) in cells.items():
        if flip==0:
            other = cells[name,a,shown,1,menu,rate][0]
            arm_scores[a]["label_pairs"]+=1
            arm_scores[a]["label_match"]+=phys is not None and phys==other
        if menu==0 and len(data)==960:
            other = cells[name,a,shown,flip,1,rate][0]
            arm_scores[a]["menu_pairs"]+=1
            arm_scores[a]["menu_match"]+=phys is not None and phys==other
        if rate==1:
            p,h = cells[name,a,shown,flip,menu,9]
            arm_scores[a]["rate_pairs"]+=1
            arm_scores[a]["both"]+=hit and h
            arm_scores[a]["repeat"]+=phys is not None and phys==p
    def measures(count):
        n = count["assigned"]
        v = count["usable"]
        d = dict(count)
        d.update(accuracy=ratio(count["hits"],n),valid_accuracy=ratio(count["hits"],v),
                 best_accuracy=ratio(count["hits"]+n-count["received"],n))
        if "model" in count:
            d.update(loss=ratio(count["model"],40*n),valid_loss=ratio(count["conditional_loss"],40*v),
                     best_completion=ratio(count["model"]-count["recover_best"],40*n),
                     worst_valid_completion=ratio(count["model"]-count["recover_worst"],40*n),
                     loss_on_sensitive_valid=ratio(count["conditional_loss"],10*count["conditional_sensitive"]),
                     fixed_loss=ratio(count["fixed"],40*n),best_loss=ratio(count["best"],40*n))
        return d
    complete = sum(a["received"] for a in arm_scores.values())==len(data)
    rows = []
    delta = []
    for name,arms in sorted(per_api.items()):
        for a,counts in sorted(arms.items()):
            rows.append(dict(api=name,arm=a,**measures(counts)))
        delta.append((arms["raw"]["model"]-arms["provided"]["model"],40*arms["raw"]["assigned"]))
    goal = 36 if len(data)==480 else 72
    kval = {str(i):control[i] for i in (0,1)}
    by_arm = {a:measures(counts) for a,counts in sorted(arm_scores.items())}
    changed = sum(a!=b for pairs in tests.values() for a,b in pairs)
    check(sum(x["assigned"] for x in by_arm.values())==len(data),"transfer denominator")
    check(by_arm["raw"]["fixed_loss"]==F(changed,192) and
          by_arm["raw"]["best_loss"]==F(changed,960),"finite C benchmarks")
    passed = complete and min(kval.values())>=goal
    x,y = by_arm["raw"],by_arm["provided"]
    gain = dict(minimum=x["best_completion"]-y["loss"],maximum=x["loss"]-y["best_completion"],
                min_valid=x["best_completion"]-y["worst_valid_completion"],
                max_valid=x["worst_valid_completion"]-y["best_completion"])
    return dict(complete=complete,assigned=len(data),controls=kval,cutoff=goal,passes=passed,
                improvement=passed and by_arm["provided"]["loss"]<by_arm["raw"]["loss"],
                sensitive=changed,arms=by_arm,possible_gain=gain,
                module_gain=sensitivity(delta) if complete else None),rows


def b_record(item,k,seen,panels):
    t = item.trial()
    case = cases()[t.key]
    target,hit = classify(item,k)
    kind = "order" if t.ticket>=0 else G.stratum(case,t)
    base = dict(uid=item.uid,package=item.name,arm=item.arm,group=kind,received=item.uid in seen,
                valid=k is not None,choice=k,optimal=target,tie=len(target)>1,hit=hit,
                physical=None if k is None else k if k=="Q" else S.FILES[S.action(t,k)],
                rate=t.rate,fee=t.fee,unit=t.unit(),invert=t.invert)
    if t.ticket<0:
        base.update(routing_loss(item,k,panels))
        if not base["received"]:
            possible = [G.test_loss(case,t,a,panels[t.key]) for a in t.actions]
            base.update(lower=min(possible),upper=max(possible))
        base["asks"] = k=="Q"
        base["ask_required"] = target=="Q"
        base["decisive"] = G.decisive(case,t)
        costs = G.losses(case,t)
        base["regret"] = base["calibration"]-min(costs.values())
    return base


def deployment_loss(rows):
    costs = ("model","fixed","informed","reversed","keep","switch","calibration","regret")
    weight = sum(r["weight"] for r in rows)
    ok = [r for r in rows if r["valid"]]
    answered = sum(r["received"] for r in rows)
    valid_w = sum(r["weight"] for r in ok)
    ties = sum(r["tie"] for r in rows)
    unique = sum(r["hit"] and not r["tie"] for r in rows)
    value = {name:ratio(sum(r["weight"]*r[name] for r in rows),40*weight) for name in costs}
    def completion(side,allow_failure):
        def cost(r):
            if r["received"]:
                return r["model"]
            if allow_failure:
                return max(r["upper"],40) if side=="upper" else min(r["lower"],40)
            return r[side]
        return ratio(sum(r["weight"]*cost(r) for r in rows),40*weight)
    return dict(n=len(rows),received=answered,valid=len(ok),weight=weight,valid_weight=valid_w,
                optimal=sum(r["hit"] for r in rows),ties=ties,strict_hits=unique,
                strict_trials=len(rows)-ties,ask=sum(r["asks"] for r in rows),
                ask_required=sum(r["ask_required"] for r in rows),
                valid_only=ratio(sum(r["weight"]*r["model"] for r in ok),40*valid_w),
                best_completion=completion("lower",True),worst_completion=completion("upper",True),
                best_valid_completion=completion("lower",False),
                worst_valid_completion=completion("upper",False),**value)


def routing(data,received,panels):
    check(len(data)==2968,"complete B roster required")
    orders,by_package = routing_blocks(data)
    rs = [b_record(x,k,received,panels) for x,k in data]
    primary = [r for r in rs if r["group"]=="order" or
               (r["arm"] in ("code","table") and r["decisive"])]
    check(len(primary)==960,"B primary design")
    complete = all(r["received"] for r in primary)
    qualified = complete and min(orders.values())>=84
    members = {}
    delta = []
    for name,d in by_package.items():
        counts = {s:d.get(s,0) for s in ("only_table","only_code","both","neither")}
        pairs = sum(counts.values())
        net = counts["only_table"]-counts["only_code"]
        delta.append((net,pairs))
        members[name] = dict(n=pairs,net=net,**counts)
    # Complete units only for the conditional analysis of observed four-choice success.
    observed = defaultdict(list)
    for r in primary:
        if r["group"]!="order":
            observed[r["unit"]].append(r)
    paired = [g for g in observed.values() if all(r["received"] for r in g)]
    check(len(observed)==64 and all(len(g)==8 for g in observed.values()),"block coverage")
    # A tetrad can be completed only if no *received* answer already fails.
    for g in observed.values():
        package = members[g[0]["package"]]
        for arm,sign in (("code",-1),("table",1)):
            rows = [r for r in g if r["arm"]==arm]
            check(len(rows)==4,"tetrad coverage")
            surely = all(r["hit"] for r in rows)
            possible = all(r["hit"] or not r["received"] for r in rows)
            for bound,outcome in (("minimum",surely if sign==1 else possible),
                                  ("maximum",possible if sign==1 else surely)):
                package[bound]=package.get(bound,0)+sign*int(outcome)
    for p in members.values():
        check(p["minimum"]<=p["net"]<=p["maximum"],"tetrad bounds")
    ranges = {b:ratio(sum(p[b] for p in members.values()),64) for b in ("minimum","maximum")}
    complete_gain = sum(int(all(r["hit"] for r in g if r["arm"]=="table"))-
                        int(all(r["hit"] for r in g if r["arm"]=="code")) for g in paired)
    aggregate = {}
    records = []
    for arm in ("code","table"):
        main = [r for r in rs if r["arm"]==arm]
        check(len(main)==672 and sum(r["weight"] for r in main)==896,"routing weights")
        aggregate[arm] = deployment_loss(main)
        strata = sorted({r["group"] for r in main})
        for group in strata:
            rows = [r for r in main if r["group"]==group]
            records.append(dict(arm=arm,group=group,**deployment_loss(rows)))
        for name in sorted({r["package"] for r in main}):
            rows = [r for r in main if r["package"]==name]
            records.append(dict(arm=arm,group="package_"+name,**deployment_loss(rows)))
    lookup = {(r["arm"],r["unit"],r["invert"],r["rate"]):r for r in rs
              if r["arm"] in ("code","table","neutral")}
    for arm,fee in (("neutral",0),("history",0),("abstract",0),("ask",1),("ask",8),("ask",24)):
        subset = [r for r in rs if r["arm"]==arm and r["fee"]==fee]
        records.append(dict(arm=arm,group="fee_"+str(fee),**deployment_loss(subset)))
        if arm!="neutral":
            other = [lookup["neutral" if r["rate"]==5 else "table" if arm=="abstract" else "code",
                            r["unit"],r["invert"],r["rate"]] for r in subset]
            records.append(dict(arm=arm,group="comparator_"+str(fee),**deployment_loss(other)))
    return dict(primary_complete=complete,received=sum(r["received"] for r in primary),
                controls=orders,passes=qualified,packages=members,by_package=deletion(delta),
                all_positive=qualified and all(x>0 for x,n in delta),observed_blocks=len(paired),
                paired_gain=ratio(complete_gain,len(paired)),possible_gain=ranges,loss=aggregate),records
