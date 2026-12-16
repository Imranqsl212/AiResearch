"""Descriptive allocation contrasts and visible decisions relative to their own mask."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from itertools import product

from .archive import EDITION, COMPLETE, SIDS, PARTIAL, check
from .produce import csv_bytes, json_bytes

OUT = EDITION/"results"
ARMS = ("high","low","mask","keep","change")
EXPECTED = dict(evidence=("high","low","mask"),direct=("keep","change"))
RESPONSES = "KSX"
CELLS = ("unchanged","high_only","low_only","twice","incomplete")


def read(name):
    with (OUT/(name+".csv")).open("r",encoding="utf-8",newline="") as file:
        return list(csv.DictReader(file))


def allocate(records):
    meta = {}
    seen = set()
    cells = set()
    for row in records:
        case = row["case"]
        position = int(row["block"])
        b,d = row["base"],row["shown"]
        check(case not in meta and position not in seen and b in SIDS and d in SIDS,
              "repeated site or invalid base")
        seen.add(position)
        group = 1+(position-1)//4
        same = int(b==d)
        check((group,b,same) not in cells,"unbalanced assignment")
        cells.add((group,b,same))
        meta[case] = dict(group=group, position=position, case=case, project=row["project"],
                          base=b, shown=d, aligned=same)
    check(seen==set(range(1,61)) and len(cells)==60,"allocation groups")
    return meta


def menus(meta, records):
    table = defaultdict(dict)
    seen = defaultdict(set)
    for row in records:
        code = row["series"]
        if code == PARTIAL:
            continue
        check(code in COMPLETE and row["scoring"]=="primary","complete primary series")
        c,m = row["case"],row["mode_A"]
        p = meta[c]
        check((row["project"],row["installed"],row["shown"])==(p["project"],p["base"],p["shown"]),
              "allocation differs from paired data")
        for column,arm in zip(("left","right","masked"),EXPECTED[row["task"]]):
            check(row[column+"_arm"]==arm and arm not in table[code,c,m],"unexpected arm")
            place = int(row[column+"_position"])
            check(place not in seen[code] and (place-1)//10+1==p["position"], "order within block")
            seen[code].add(place)
            value = row[column+"_binding"]
            check(value in (*SIDS,"invalid"),"missing or unknown binding")
            table[code,c,m][arm] = "X" if value=="invalid" else "K" if value==p["base"] else "S"
    check(set(table)==set(product(COMPLETE,meta,SIDS)) and
          all(set(t)==set(ARMS) for t in table.values()),"primary roster")
    check(all(seen[code]==set(range(1,601)) for code in COMPLETE),"position roster")
    return [dict(series=code,**meta[case],mode_A=m,**table[code,case,m])
            for code,case,m in sorted(table)]


def contrast(rows,arm):
    sums = Counter()
    strata = Counter()
    for r in rows:
        g,b,a = r["group"],r["base"],r["aligned"]
        action = r[arm]
        sums[a,action] += 1
        strata[g,b] += (2*a-1)*int(action=="K")
    check(len(rows)==120 and len(strata)==30 and sum(sums[1,y] for y in RESPONSES)==60,
          "balance")
    effect = sums[1,"K"]-sums[0,"K"]
    follow = sums[1,"K"]+sums[0,"S"]
    check(effect==sum(strata.values())==follow-(60-sums[0,"X"]), "balance identity")
    by_base = {b:sum(v for (_,v0),v in strata.items() if v0==b) for b in SIDS}
    drop = [effect-strata[g,"old"]-strata[g,"new"] for g in range(1,16)]
    out = {name:{x:sums[i,x] for x in RESPONSES} for i,name in enumerate(("different","aligned"))}
    return dict(**out, follow=follow, keep_difference=effect, base_differences=by_base,
                positive=sum(x>0 for x in strata.values()), zero=sum(x==0 for x in strata.values()),
                negative=sum(x<0 for x in strata.values()), delete_min=min(drop), delete_max=max(drop))


def credit(action, target):
    return 0 if action=="X" else 9 if action==target else 1


def masked(rows):
    types = Counter()
    arms = {x:Counter() for x in ("high","low")}
    for row in rows:
        h,l,m = (row[k] for k in ("high","low","mask"))
        if "X" in (h,l,m):
            types["incomplete"] += 1
        else:
            types[CELLS[int(h!=m)+2*int(l!=m)]] += 1
        for arm in arms:
            y = row[arm]
            goal = "K" if (arm=="high")==bool(row["aligned"]) else "S"
            s = arms[arm]
            s[m+y] += 1
            delta = credit(y,goal)-credit(m,goal)
            s["tenths"] += delta
            if delta:
                s["better" if delta>0 else "worse"] += 1
    keys = ["".join(x) for x in product(RESPONSES,repeat=2)]
    check(sum(types.values())==len(rows)==120,"triple count")
    check(all(sum(c[k] for k in keys)==120 for c in arms.values()), "transition count")
    output = {k:types[k] for k in CELLS}
    for arm,c in arms.items():
        output[arm] = {k:c[k] for k in keys+["tenths","better","worse"]}
    for k in ("better","worse","tenths"):
        output[k] = sum(c[k] for c in arms.values())
    if not types["incomplete"]:
        check(output["tenths"]==8*(output["better"]-output["worse"]),"credit balance")
        check(output["better"]+output["worse"]==types["high_only"]+types["low_only"]+2*types["twice"],
              "two comparisons per triple")
    return output


def analyze(records):
    result = {}
    for name in COMPLETE:
        group = [r for r in records if r["series"]==name]
        result[name] = dict(conditions={k:contrast(group,k) for k in ARMS}, mask=masked(group))
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    write = parser.parse_args().write
    entries = menus(allocate(read("installations")),read("pairs"))
    summary = analyze(entries)
    for name,content in (("display.csv",csv_bytes(entries)),("display.json",json_bytes(summary))):
        if write:
            (OUT/name).write_bytes(content)
        check((OUT/name).read_bytes()==content,name)
    print("Rebuilt",len(entries),"menus from 15 four-package allocation groups in each complete series.")


if __name__=="__main__":
    main()
