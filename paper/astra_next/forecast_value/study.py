"""Cost thresholds for converting separate binary forecasts into deployments."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import json

from ..interfaces import parse
from ..record import RUNS, ROOT, check, create, dump, finished, frozen, digest
from ..transfer.plan import PROFILES_USED
from ..forecast.study import LABELS, TYPES

HERE=Path(__file__).resolve().parent
SPEC="b6c5314e1656f74c43fc29a6cd393abb8d585a7de6f90ad2e6f18a2f2cdccdf4"
PRICE=" Each mistake costs one."
F_SUFFIX="Estimate the probability that today's client requires mode A."
D_SUFFIX="Use the most likely requested behavior."
RULES=("raw","count","oracle","keep","switch","half")


def key(r):
    m=r["meta"]
    return m["uid"],m["start"],m["producer"],m["n"],m["view"]


def shared(text,suffix):
    check(text.count(suffix)==1,"missing or ambiguous question")
    return text.split(suffix)[0]


def join(forecasts,choices):
    def index(rows):
        result={key(r):r for r in rows}
        check(len(result)==len(rows)==400,"duplicate or incomplete questions")
        return result
    f=index(forecasts)
    c=index([r for r in choices if r["meta"]["mode"]=="one" and r["meta"]["view"] in TYPES])
    check(f.keys()==c.keys(),"different price comparisons")
    result={}
    for k,r in sorted(f.items()):
        menu=c[k]
        meta=r["meta"]
        check(meta["labels"]==menu["meta"]["labels"] and
              sorted(meta["labels"])==["A","B"],"answer labels")
        a=shared(r["prompt"],F_SUFFIX)
        b=shared(menu["prompt"],D_SUFFIX)
        check(b.count(PRICE)==1 and PRICE not in a and a==b.replace(PRICE,""),"different evidence")
        uid,s,p,n,view=k
        fail=n if p!=s else 10-n
        row=result.setdefault(k[:4],dict(uid=uid,installed=meta["labels"][s],b=fail))
        check(row["b"]==fail and row["installed"]==meta["labels"][s],"different installation")
        row[view]=(r["trial_id"],menu["trial_id"])
    check(len(result)==200 and all(set(TYPES)<=set(row) for row in result.values()),"pairing")
    for uid in {r["uid"] for r in result.values()}:
        check(Counter(r["b"] for r in result.values() if r["uid"]==uid)=={n:4 for n in (1,4,5,6,9)},
              "five probabilities per project")
    return list(result.values())


def questions(profile):
    return join(frozen(RUNS/("forecast_"+profile))[1],frozen(RUNS/("transfer_"+profile))[1])


def read(profile):
    ff=dict((r["trial_id"],e) for r,e in finished(RUNS/("forecast_"+profile))[1])
    dd=dict((r["trial_id"],e) for r,e in finished(RUNS/("transfer_"+profile))[1])
    records=[]
    for row in questions(profile):
        out=dict(uid=row["uid"],b=row["b"])
        for view in TYPES:
            a,b=row[view]
            f=parse(ff[a],labels=LABELS)
            y=parse(dd[b])
            out[view]=None if f is None else (10-int(f) if row["installed"]=="A" else int(f))
            out[view+"_direct"]=None if y is None else bool(y!=row["installed"])
        records.append(out)
    return records


def rate(row,kind):
    if kind in TYPES:
        return row[kind] if row[kind] is not None else 0
    return dict(oracle=row["b"],keep=0,switch=10,half=5)[kind]


def masses(rows,orders):
    keep_error=regress=switches=faulty=0
    for row,order in zip(rows,orders,strict=True):
        check(type(order) is bool and type(row["b"]) is int and 0<=row["b"]<=10,"ordered behavior")
        switches+=order
        faulty+=row["b"]
        if order:
            regress+=10-row["b"]
        else:
            keep_error+=row["b"]
    return dict(switches=switches,working=10*len(rows)-faulty,faulty=faulty,
                regress=regress,miss=keep_error,repairs=faulty-keep_error,
                preserved=10*len(rows)-faulty-regress)


def loss(block,t):
    return (block["miss"]*(1-t)+block["regress"]*t)/(block["working"]+block["faulty"])


def curve(rows,kind):
    n=len(rows)
    segments=[]
    area=F(0)
    for j in range(10):
        m=masses(rows,(rate(r,kind)>j for r in rows))
        left=loss(m,F(j,10))
        right=loss(m,F(j+1,10))
        segments.append(dict(**m,left=str(left),right_limit=str(right)))
        area+=(left+right)/20
    noise=sum(r["b"]*(10-r["b"]) for r in rows)
    excess=sum((r["b"]-rate(r,kind))**2 for r in rows)
    check(area*2==F(noise+excess,100*n),"area and Brier mismatch")
    return dict(segments=segments,area=str(area),noise_hundredths=noise,
                excess_hundredths=excess,Brier=str(2*area),
                at_one=str(F(sum(10-x["b"] for x in rows),10*n)) if kind=="switch" else "0")


def compare(a,b):
    # Positive Raw - Count means adding the tally lowered expected cost.
    delta=[]
    lengths=dict(raw=F(0),count=F(0),tie=F(0))
    limits=[]
    signed=F(0)
    for j,(u,v) in enumerate(zip(a["segments"],b["segments"],strict=True)):
        x,y=(F(u[k])-F(v[k]) for k in ("left","right_limit"))
        limits.extend((x,y))
        t=F(j,10)
        root=None
        if x*y<0:
            w=x/(x-y)
            root=t+w/10
            lengths["count" if x>0 else "raw"]+=w/10
            lengths["count" if y>0 else "raw"]+=(1-w)/10
        else:
            lengths["count" if x+y>0 else "raw" if x+y<0 else "tie"]+=F(1,10)
        signed+=(x+y)/20
        delta.append(dict(start=str(t),left=str(x),right_limit=str(y),
                          interior_zero=None if root is None else str(root)))
    end=F(a["at_one"])-F(b["at_one"])
    limits.append(end)
    check(sum(lengths.values())==1 and 2*signed==F(a["Brier"])-F(b["Brier"]),"curve audit")
    return dict(segments=delta,at_one=str(end),infimum=str(min(limits)),supremum=str(max(limits)),
                equal_price=delta[5]["left"],lengths={k:str(v) for k,v in lengths.items()},
                Count_never_worse=min(limits)>=0,Raw_never_worse=max(limits)<=0,
                twice_area=str(2*signed))


def menu(rows,view):
    def immediate(r):
        return r[view+"_direct"] is True
    def choices(r):
        f,y=r[view],r[view+"_direct"]
        if f is None:
            return "missing_both" if y is None else "missing_forecast"
        if y is None:
            return "missing_direct"
        if f==5:
            return "tied_switch" if y else "tied_keep"
        return "agree" if bool(f>5)==y else "disagree"
    outcomes=Counter(choices(r) for r in rows)
    direct=masses(rows,(immediate(r) for r in rows))
    tie_switch=masses(rows,(rate(r,view)>=5 for r in rows))
    mismatch=sum(immediate(r)!=(rate(r,view)>5) for r in rows)
    return dict(status=dict(sorted(outcomes.items())),guarded_disagreement=mismatch,
                direct=direct,ties_switch=tie_switch,loss=str(loss(direct,F(1,2))),
                direct_invalid=sum(r[view+"_direct"] is None for r in rows))


def sample(rows):
    if not rows:
        return None
    curves={k:curve(rows,k) for k in RULES}
    return dict(n=len(rows),curves=curves,raw_minus_count=compare(curves["raw"],curves["count"]),
                menu={k:menu(rows,k) for k in TYPES})


def assess(rows):
    common=[r for r in rows if all(r[v] is not None for v in TYPES)]
    complete=sample(rows)
    return dict(n=len(rows),common_n=len(common),
                missing={v:sum(r[v] is None for r in rows) for v in TYPES},
                fallback=complete,common=complete if len(common)==len(rows) else sample(common))


def score(profile):
    rows=read(profile)
    base=json.loads((ROOT/"forecast/results.json").read_bytes())[profile]
    for view in TYPES:
        valid=[r for r in rows if r[view] is not None]
        rec=base["views"][view]["all"]
        check(len(valid)==rec["valid"] and len(rows)==rec["n"],"forecast coverage")
        if valid:
            curve_data=curve(valid,view)
            proof=rec["losses_hundredths"]
            check((curve_data["noise_hundredths"],curve_data["excess_hundredths"])==
                  (proof["irreducible"],proof["excess"]),"forecast total")
    result=assess(rows)
    result["projects"]={uid:assess([r for r in rows if r["uid"]==uid])
                        for uid in sorted({r["uid"] for r in rows})}
    return result


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("--sealed",action="store_true")
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    check(digest((HERE/"PROTOCOL.md").read_bytes())==SPEC,"secondary plan")
    check(args.sealed or not args.write,"only sealed data")
    print("Matched evidence prefixes", {k:2*len(questions(k)) for k in PROFILES_USED})
    if not args.sealed:
        return
    check(all((RUNS/(prefix+k)/"seal.json").is_file() for k in PROFILES_USED
              for prefix in ("forecast_","transfer_")),"all four waves required")
    result={k:score(k) for k in PROFILES_USED}
    dest=HERE/"results.json"
    blob=(dump(result)+"\n").encode()
    if args.write:
        create(dest,blob)
    check(dest.read_bytes()==blob,"comparison drift")
    for k,d in result.items():
        a=d["fallback"]["raw_minus_count"]
        print(k,d["n"],d["common_n"],a["lengths"],a["twice_area"],a["equal_price"])


if __name__=="__main__":
    main()
