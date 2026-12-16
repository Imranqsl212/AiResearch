"""What the priors menu gives away in non-execution fields. Uses frozen prompts only."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from pathlib import Path
import re
from ..record import RUNS,check,dump,frozen
from ..priors.design import predict

HERE=Path(__file__).resolve().parent


def visible(prompt):
    def read(pattern):
        match=re.findall(pattern,prompt)
        check(len(match)==1,"missing or repeated public field")
        return match[0]
    installed=read(r"(?m)^Installed mode ([AB])\. Installation")
    ref,pct=read(r"(?m)^Before today's run the probability of requesting mode ([AB]) is 0\.([0-9]{2})\. ")
    k,h,rule=read(r"(?m)^k = ([1-9]), h = ([1-4])\. Apply only rule ([DS])\.$")
    g,m=read(r"(?m)^Replacing a correct installation costs ([0-9])\. Keeping an incorrect installation costs ([0-9])\.")
    return installed,ref,int(pct),int(k),int(h),rule,int(g),int(m)


def shortcut(fields):
    # This is a hand-coded diagnostic for these schedules only.
    installed,ref,pct,k,h,rule,g,m=fields
    other=lambda letter:"B" if letter=="A" else "A"
    if g>1:
        return installed if g==8 else other(installed)
    if m>1:
        return other(installed) if m==8 else installed
    if pct==50:
        return installed
    favorite=ref if pct>50 else other(ref)
    minority=(rule=="D" and k==5) or (rule=="S" and k==1 and h==4)
    return other(favorite) if minority else favorite


def scan(rows):
    bins=defaultdict(Counter)
    by_context=defaultdict(dict)
    counts=defaultdict(Counter)
    for row in rows:
        m=row["meta"]
        fields=visible(row["prompt"])
        label=shortcut(fields)
        opt=predict(m).optimal
        check(len(opt)==1,"tie in scoring design")
        target=m["labels"][opt[0]]
        bins[fields][target]+=1
        family=m["family"]
        key=(family,m["uid"],m["start"])
        item=(m["arm"],m["swap"])
        check(item not in by_context[key],"duplicate")
        by_context[key][item]=label==target
        counts[family]["correct"]+=label==target
        counts[family]["rows"]+=1
    for (family,*_),block in by_context.items():
        check(len(block)==4,"incomplete quartet")
        counts[family]["contexts"]+=1
        counts[family]["perfect"]+=all(block.values())
    total=sum(counts.values(),Counter())
    cap=sum(max(b.values()) for b in bins.values())
    mixed=[dict(fields=list(key),labels=dict(hist)) for key,hist in sorted(bins.items()) if len(hist)>1]
    return dict(by_family=counts,total=total,bins=len(bins),mixed=mixed,ceiling=cap)


def old():
    results={}
    for profile in "gt":
        rows=frozen(RUNS/("priors_"+profile))[1]
        results[profile]=scan(rows)
    check(results["g"]==results["t"],"profile imbalance")
    base=results["g"]
    check(base["total"]==dict(rows=480,correct=460,contexts=120,perfect=110)
          and base["ceiling"]==460 and len(base["mixed"])==4,"shortcut discrepancy")
    return base


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    result=old()
    dest=HERE/"old.json"
    raw=(dump(result)+"\n").encode()
    if args.write:
        dest.write_bytes(raw)
    check(dest.read_bytes()==raw,"changed design summary")
    print(result["bins"],"field rows",result["total"],"ceiling",result["ceiling"])
