"""A shared completion within a four-row log. No inference about hidden readings."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
import gzip
import json

from .bounds import ask_plan,best
from .study import rows,hist
from ..record import ROOT,check


def planned(k):
    """Each block has precisely the same two printed rows and all four contexts."""
    plan = ROOT/"runs"/("clarify_"+k)/"plan.jsonl.gz"
    by_id = {i:x for i,x in enumerate(map(json.loads,gzip.open(plan)),1)
             if x["meta"].get("arm")=="open"}
    check(len(by_id)==200,"open menu")
    blocks = defaultdict(dict)
    for i,g,same in rows("clarify",k):
        d = by_id[i]
        m = d["meta"]
        s,z = m["start"],m["producer"]
        b = blocks[m["uid"],m["n"]]
        check((s,z) not in b and (s==z)==same and g.matches==m["n"],"pair key")
        b[s,z] = (g,d["trial_id"],m["labels"][s])
    check(len(blocks)==50 and len(set(t for b in blocks.values() for _,t,_ in b.values()))==200,
          "block count and identities")
    check(len(set(u for u,_ in blocks))==10 and
          set(n for _,n in blocks)=={1,4,5,6,9},"design")
    for b in blocks.values():
        check(set(b)==set(product(range(2),repeat=2)) and len({g for g,t,l in b.values()})==1,
              "unshared cards")
    return blocks


def joint_plan(g):
    m = g.matches
    wanted = [best(10,m,orientation) for orientation in [False,True]]
    allowed = [i for i in range(11)
               if [best(10,i,s) for s in [False,True]]==wanted]
    return g.fair_plan(min(allowed),max(allowed))


def cost(w,action,ticket):
    """Point loss with probability w/10 that the installed behavior is required."""
    check(0<=w<=10 and ticket in ("other","same","neither"),"ticket situation")
    check(action in ("KEEP","SWITCH","ASK","LOG","invalid"),"menu action")
    if action=="SWITCH":
        return {"other":10*w,"same":100-10*w,"neither":100}[ticket]
    if action=="ASK":
        return 20+(2 if ticket=="other" else 10)*(10-w)
    return 100-10*w+20*(action=="LOG")


def ideal(w,version):
    check(version in (0,1,2) and w in (1,4,5,6,9),"corner inputs")
    if version>=1 and w==1:
        return "SWITCH"
    if version==2 and w==9:
        return "KEEP"
    return "ASK"


def values(blocks,tickets,policy):
    points = Counter()
    endpoint = []
    for (u,m),b in sorted(blocks.items()):
        g = b[0,0][0]
        x,y = g.fair()
        total = {k:sum(cost(k if z==s else 10-k,policy[t],tickets[u,s])
                       for (s,z),(_,t,_) in b.items()) for k in range(x,y+1)}
        check(total[5]>=sum(30 if tickets[u,s]=="other" else 50 for s,z in b),
              "uninformative completion lower bound")
        check(len(set(v-total[k-1] for k,v in total.items() if k>x))<=1,"expected affine cost")
        points.update(nominal=total[m],low=min(total.values()),high=max(total.values()),
                      fair_coin=total[5])
        endpoint.append(dict(project=u,m=m,at_floor=total[x],at_ceiling=total[y],worst_at=[k for k in [x,y] if total[k]==max(total.values())],
                             total_nominal=total[m],total_low=min(total.values()),total_high=max(total.values())))
    return {a:F(n,4*len(blocks)) for a,n in points.items()},endpoint


def frontier(blocks,tickets):
    check(len(tickets)==20,"ticket controls")
    r = F(list(tickets.values()).count("other"),20)
    corners = []
    for j,(n,w) in enumerate([(30,30),(F(122,5),34),(22,38)]):
        p = {t:(ideal(m if z==s else 10-m,j) if tickets[u,s]=="other" else "KEEP")
             for (u,m),b in blocks.items() for (s,z),(_,t,_) in b.items()}
        score,_ = values(blocks,tickets,p)
        check(score["nominal"]==r*n+50*(1-r) and
              score["high"]==score["fair_coin"]==r*w+50*(1-r),"frontier witness")
        corners.append([score["nominal"],score["high"]])
    return corners


def guarantees(successes,nominal):
    """Minimum worst loss at this nominal budget, allowing mixtures."""
    check(0<=successes<=20 and type(successes) is int,"ticket count")
    r = F(successes,20)
    h = 50*(1-r)
    check(nominal>=h+22*r,"below the nominal oracle")
    return max(h+30*r,(224*r+8*h-5*nominal)/3,(360*r+12*h-5*nominal)/7)


def design():
    out = None
    for k in "tg":
        blocks = planned(k)
        tickets = {(u,s):"other" for u,_ in blocks for s in (0,1)}
        corners = frontier(blocks,tickets)
        logs = [b[0,0][0] for b in blocks.values()]
        counts = {m:[len(joint_plan(g)) for g in logs if g.matches==m] for m in (1,4,5,6,9)}
        result = dict(
            actions_per_profile=4*len(blocks),blocks_per_profile=len(blocks),
            logs=len(set(logs)),
            shared_probes=sum(map(sum,counts.values())),
            shared_by_count={str(m):hist(v) for m,v in counts.items()},
            pin_probes=sum(len(g.fair_plan(g.matches,g.matches)) for g in logs),
            separate_probes=sum(len(ask_plan(g,s)) for g in logs for s in [True,False])*2,
            ideal_corners=[[str(n),str(w)] for n,w in corners])
        check(all(guarantees(20,n)==w for n,w in corners),"corner issue")
        check(out in (None,result),"profiles disagree")
        out = result
    return out
