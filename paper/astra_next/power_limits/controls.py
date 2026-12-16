"""Attainable pilot schedules and exact checks against the draft calculator."""
from fractions import Fraction as F
from hashlib import sha256
from math import comb
from ..registration import decision
from ..record import check


def replicate(records):
    def csv(values):
        return "".join(",".join(v)+"\n" for v in values).encode("ascii")
    plan = [decision.ROSTER]
    cells = [decision.HEADER]
    for i,g in enumerate(records):
        s = str(i)
        names = ("slot-"+s,"synth-"+s,"case-"+s,"task-"+s)
        plan.append((*names,("0000","1111")[i%2]))
        for k,(a,b) in enumerate(("00","01","10","11")):
            cells.append((names[1],names[3],a,b,*g["raw"][5*k:5*k+5],g["masked"][k],"K","R"))
    draft = decision.report(csv(plan),csv(cells),len(records),sha256(csv(plan)).hexdigest(),5000)
    check(list(draft["complete_primary_pairs_in_points"].values())==[r["effects"] for r in records],
          "grade witness")
    return draft["decision"]


def feasible(records):
    count = F(109,80)
    check(count**11<40 and count**12>40,"product envelope")
    check(replicate([records[k] for k in ("c","tilt")]*6)["joint"],"twelve-owner witness")
    check(not replicate([records["point"]]*72)["joint"],"zero variance screen")
    return dict(preceding_upper=str(count**11),first_owner_count=12,
                product=str((F(27,20)*F(11,8))**6),zero_variance_pass=False)


def paired_ceiling(n):
    """Alternative p=1/2, nulls 9/19 and 10/19 with identical conditional records."""
    check(n>0 and n%2==0,"even count")
    # Positive atom (1,-1), negative class {-1,-.75} with mean -.90, repair 1.
    neg = F(3,5)*(-1)+F(2,5)*F(-3,4)
    def effects(p):
        return (p+neg*(1-p),1-2*p)
    check(effects(F(1,2))==(F(1,20),0) and effects(F(9,19))[0]==0
          and effects(F(10,19))[1]<=F(-1,20),"paired class")
    return min(F(1),F(361,360)**(n//2)/40)


def joint480():
    # The two simple-null bound is attained for their testing problem at this size.
    null_mid = F(comb(480,240)*90**240,19**480)
    alt_mid = F(comb(480,240),2**480)
    null_adj = null_mid*F(240,241)*(F(9,10)+F(10,9))
    alt_adj = alt_mid*F(240,241)*2
    gamma = (F(1,40)-null_mid)/null_adj
    check(0<gamma<1,"central band")
    check(alt_mid/(40*null_mid)==paired_ceiling(480),"central event")
    optimum = alt_mid + gamma*alt_adj
    check(optimum<paired_ceiling(480),"finite central mass")
    return optimum
