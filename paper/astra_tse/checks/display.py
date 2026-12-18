"""Recover allocation groups and all masked comparisons directly from raw prompt text."""
from collections import Counter
import csv
from itertools import product
import json

from .combined import prompts, RESULT, SERIES


def reconstruct(series):
    # The reader obtains base, option, display and reply from the prompt and event
    # streams. In particular, no row from pairs.csv or installations.csv is read.
    raw = list(prompts(series))
    assert len(raw)==600
    menus = {}
    for lo in range(0,600,10):
        rows = raw[lo:lo+10]
        identities = {(r["uid"],r["name"],r["base"],r["display"]) for r in rows}
        assert len(identities)==1
        site,package,b,d = identities.pop()
        for opt in ("old","new"):
            key = (series,site,opt)
            runs = [r for r in rows if r["option"]==opt]
            assert len(runs)==5 and {r["arm"] for r in runs}=={"high","low","mask","keep","change"}
            assert key not in menus
            menus[key] = dict(series=series,case=site,mode_A=opt,project=package,base=b,shown=d,
                              aligned=str(int(b==d)),position=str(1+lo//10),group=str(1+lo//40))
            for test in runs:
                value = test["action"]
                menus[key][test["arm"]] = ("X" if value=="X" else "S" if value!=b else "K")
    return menus


def comparison(records,condition):
    # Match the two sites with the same allocated base. Count valid and invalid
    # replies separately in each of the 30 strata, then remove whole groups.
    counts = {"aligned":Counter(),"different":Counter()}
    effects = {}
    followers = 0
    for label,base in product(map(str,range(1,16)),("old","new")):
        data = [r for r in records if r["group"]==label and r["base"]==base]
        assert len(data)==4
        delta = 0
        for key in counts:
            target = "K" if key=="aligned" else "S"
            sides = [r for r in data if (r["base"]==r["shown"])==(target=="K")]
            assert len(sides)==2 and sides[0]["case"]==sides[1]["case"]
            assert sides[0]["mode_A"]!=sides[1]["mode_A"]
            values = [r[condition] for r in sides]
            counts[key].update(values)
            followers += values.count(target)
            delta += values.count("K")*(1 if target=="K" else -1)
        effects[label,base] = delta
    deletions = [sum(v for (i,_),v in effects.items() if i!=k) for k in map(str,range(1,16))]
    signs = Counter((n>0)-(n<0) for n in effects.values())
    return dict(**{k:{x:c[x] for x in "KSX"} for k,c in counts.items()},
                follow=followers,keep_difference=sum(effects.values()),
                base_differences={b:sum(v for (_,z),v in effects.items() if z==b)
                                  for b in ("old","new")},
                positive=signs[1],negative=signs[-1],zero=signs[0],
                delete_min=min(deletions),delete_max=max(deletions))


def mask_summary(records):
    status = dict(unchanged=0,high_only=0,low_only=0,twice=0,incomplete=0)
    fields = ["better","worse","tenths"]
    details = {a:dict.fromkeys([x+y for x in "SKX" for y in "SKX"]+fields,0)
               for a in ("low","high")}
    for r in records:
        h,l,m = r["high"],r["low"],r["mask"]
        if "X" in (m,h,l):
            status["incomplete"] += 1
        elif l==h:
            status["unchanged" if l==m else "twice"] += 1
        elif h==m:
            status["low_only"] += 1
        else:
            assert l==m
            status["high_only"] += 1
        for arm,series in details.items():
            series[m+r[arm]] += 1
            # Enumerate the ten equally probable posterior cases conditional on
            # the display. A failed parse never matches either client's request.
            following = "K" if r["base"]==r["shown"] else "S"
            opposing = "S" if following=="K" else "K"
            n = 1 if arm=="low" else 9
            wishes = [following]*n+[opposing]*(10-n)
            delta = wishes.count(r[arm])-wishes.count(m)
            series["tenths"] += delta
            series["better"] += int(delta>0)
            series["worse"] += int(delta<0)
    return {**status,**details,**{f:sum(rec[f] for rec in details.values()) for f in fields}}


def verify():
    all_rows = {}
    published = json.loads((RESULT/"summary.json").read_bytes())
    fresh = {}
    for code in SERIES:
        records = reconstruct(code)
        items = list(records.values())
        assert len(items)==120
        all_rows.update(records)
        tests = {name:comparison(items,name) for name in ("keep","change","mask","low","high")}
        summary = mask_summary(items)
        fresh[code] = dict(conditions=tests,mask=summary)
        previous = published["profiles"][code]["all"]["evidence"]
        assert previous["difference"]==summary["tenths"]
        assert previous["constant"]==summary["unchanged"]
        assert previous["follows"]==tests["high"]["follow"]+tests["low"]["follow"]
    with (RESULT/"display.csv").open("r",encoding="utf-8",newline="") as table:
        assert list(csv.DictReader(table))==[all_rows[key] for key in sorted(all_rows)]
    assert fresh==json.loads((RESULT/"display.json").read_bytes())
    print("Reconciled 2,400 prompts, 480 menus, 600 allocation contrasts and 960 mask comparisons.")


if __name__=="__main__":
    verify()
