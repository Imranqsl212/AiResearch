"""Verify favorable and adversarial power bounds at the planned five-point alternative."""
import argparse
from fractions import Fraction as F
from pathlib import Path
import json

from .controls import feasible,paired_ceiling,joint480
from .bernoulli import achieved,component
from .overlap import LAWS,means,witness,certificate
from ..record import check

HERE = Path(__file__).resolve().parent
GOAL = F(4,5)


def endpoint(n,mean,null):
    check(-1<null<=mean<=1,"mean shift")
    return min(F(1),((1+mean)/(1+null))**n/40)


def point(n):
    return min(endpoint(n,F(1,20),F(0)),endpoint(n,F(0),F(-1,20)))


def grid(x,ceil=False):
    """Round toward the guaranteed side. 12 decimal digits after the point."""
    a = x*10**12
    m = -(-a.numerator//a.denominator) if ceil else a.numerator//a.denominator
    return f"{m//10**12}.{m%10**12:012}"


def binomial(n):
    x,y,low = achieved(n)
    def entry(cell):
        k,gamma,power = cell
        return dict(cut=k,partial_lower=grid(gamma),partial_upper=grid(gamma,True),
                    power_lower=grid(power),power_upper=grid(power,True))
    return dict(n=n,x=entry(x),y=entry(y),joint_lower=grid(low),
                joint_lower_at_least_target=low>=GOAL)


def grade():
    rows = witness()
    w = [x if s==z else 10-x for s in range(2) for z in range(2) for x in (1,4,5,6,9)]
    # Two K, one R and one F at each w. Convert an F at w=5 to K.
    grades = list("F"*20)
    for v in sorted(set(w)):
        ids = [i for i,u in enumerate(w) if u==v]
        for i,g in zip(ids,"KKR"+("K" if v==5 else "F"),strict=True):
            grades[i] = g
    check(sum(v for v,g in zip(w,grades) if g=="K")==55 and
          sum(10-v for v,g in zip(w,grades) if g=="R")==25,"point witness")
    rows["point"] = dict(raw="".join(grades),masked="KKRF",effects=[5,0])
    raw = list(rows["c"]["raw"])
    check(raw[12]=="R","third tied delivery")
    raw[12]="K"
    rows["tilt"] = dict(raw="".join(raw),masked="FFFF",effects=[75,65])
    rows["partial"] = dict(raw="R"*20,masked="KKKF",effects=[-75,100])
    rows["plus"] = dict(raw="K"*20,masked="FFFF",effects=[100,0])
    rows["minus"] = dict(raw="F"*20,masked="KKKK",effects=[-100,0])
    return rows


def sharp_bounds():
    def read(path):
        return json.loads((HERE.parent/path).read_bytes())
    a = read("power_limits/integer.json")
    b = read("triple/certificate.json")
    c = read("owner_limit/certificate.json")
    d = read("power_limits/geometry.json")
    low,high = map(F,a["upper_expression"])
    l,h = map(F,b["necessity"]["dual_interval"])
    check(a["n"]==b["necessity"]["n"]==4125 and l<=low<=high<=h<GOAL,
          "independent obstructions")
    check(a["means"]==b["necessity"]["means"] and
          [[F(i,sum(row)) for i in row] for row in a["laws"]]==
          [list(map(F,row)) for row in b["necessity"]["laws"]],"law mismatch")
    check(d["scores"]==29459 and [v["effects"] for v in d["vertices"]]==b["vertices"],
          "attainable hull")
    size = max(map(F,[c["low_variance"],c["null_clipped"],*c["null_far"],*c["null_grid"].values()]))
    power = F(c["joint_power"])
    check(len(c["failure_vertices"])==6 and 1-max(map(F,c["failure_vertices"]))>=power>=GOAL
          and size<F(1,40) and a["n"]+1==c["n"]==4126,"sufficient test")
    return dict(minimum=c["n"],preceding_ceiling=a["upper_expression"][1],
                level_upper=grid(size,True),power_lower=grid(power),score_pairs=d["scores"])


def report():
    small = {str(n):grid(point(n),True) for n in [9,10,20,24,29,30,48,70,71,72,96]}
    check(point(71)<GOAL<=point(72),"point bound")
    hi,lo = binomial(4200),binomial(4198)
    check(hi["joint_lower_at_least_target"] and not lo["joint_lower_at_least_target"],
          "one construction")
    raw = certificate()
    check(F(raw["power_upper"])<GOAL,"mixture bound")
    l = raw["n"]+2
    h = hi["n"]
    # Exact component-only obstruction with Y=0 at both atoms.
    gap = {str(n):grid(component(n)[2],True) for n in (3136,3137,3138)}
    check(component(3137)[2]<GOAL<=component(3138)[2],"one endpoint")
    two={str(j):grid(paired_ceiling(j),True) for j in [10,24,30,48,72,96,288,480]}
    sharp = sharp_bounds()
    return dict(sharp=sharp,first_possible=feasible(grade()),point_ceiling=small,one_component=gap,
                paired_ceiling=two,paired_480=grid(joint480(),True),witnesses=grade(),overlap=raw,
                laws={a:{"probabilities":list(map(str,v)),"means":list(map(str,means(v)))}
                      for a,v in zip("PQR",LAWS)},
                achievable=hi,comparison=lo,simple_bracket=[l,h],even_minimum_range=[sharp["minimum"]]*2,
                design=[dict(owners=j,primary=j*24,confirmations=j*8,calls=j*32,
                             maximum_generated_tokens=j*32*1152) for j in [72,l,sharp["minimum"],h]])


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    summary = report()
    path = HERE/"bounds.json"
    s = json.dumps(summary,indent=2,sort_keys=True)+"\n"
    if parser.parse_args().write:
        path.write_text(s)
    check(path.read_text()==s,"power certificate drift")
    print("Uniform 80% power for complete grade laws",summary["sharp"])
    print("Partial rejection lower bounds",summary["achievable"])
