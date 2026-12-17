"""Fewest targeted corrections to match each explicit count. No edits to the replies."""
from argparse import ArgumentParser
from itertools import accumulate, product

from .archive import COMPLETE, SIDS, check
from .display import OUT, read
from .produce import csv_bytes, json_bytes


def curve(penalties, target, width):
    check(0<=target<=len(penalties) and all(type(p) is int and 0<=p<=width for p in penalties),
          "replacement parameters")
    path = list(accumulate(sorted(penalties),initial=0))
    histogram = [penalties.count(i) for i in range(width+1)]
    return dict(histogram=histogram,baseline=histogram[0],target=target,minimum=path[target],path=path)


def margin(keep,change,total):
    check(total>0 and total%4==0 and 0<=keep<=total and 0<=change<=total,"direct margins")
    threshold = total*3//4
    return dict(keep=keep,change=change,required=threshold,
                to_fail=max(0,min(keep,change)-threshold+1))


def compare(rows):
    labels = {(r["case"],r["mode_A"]):r for r in rows}
    ids = {c for c,_ in labels}
    check(len({r["series"] for r in rows})==1,"mixed profiles")
    check(len(rows)==len(labels)==120 and len(ids)==60 and set(labels)==set(product(ids,SIDS)),
          "need exactly two labelings")
    correct = []
    table = []
    penalties = []
    for c in sorted(ids):
        check(len({(labels[c,m]["project"],labels[c,m]["base"],labels[c,m]["shown"]) for m in SIDS})==1,
              "mismatched context")
        orders = inference = 0
        for s in SIDS:
            r = labels[c,s]
            same = r["base"]==r["shown"]
            check(r["aligned"]==str(int(same)) and r["base"] in SIDS and r["shown"] in SIDS and
                  all(r[k] in ("K","S","X") for k in ("keep","change","high","low")),"invalid menu")
            direct = (int(r["keep"]=="K"),int(r["change"]=="S"))
            hit = int(r["high"]==("K" if same else "S"))+int(r["low"]==("S" if same else "K"))
            correct.append(direct)
            penalties.append(2-hit)
            orders += sum(direct)
            inference += hit
        table.append(dict(series=r["series"],case=c,project=r["project"],orders=orders,
                          inferences=inference,cost=4-inference))
    table.sort(key=lambda v:(v["cost"],v["case"]))
    sites = curve([row["cost"] for row in table],sum(v["orders"]==4 for v in table),4)
    for index,row in enumerate(table,1):
        row.update(rank=index,cumulative=sites["path"][index])
    pairs = curve(penalties, sum(a*b for a,b in correct),2)
    failures = sum(penalties)
    prompts = curve([1]*failures+[0]*(240-failures),sum(a+b for a,b in correct),1)
    control = margin(sum(a for a,_ in correct),sum(b for _,b in correct),len(correct))
    check(sites["path"][-1]==pairs["path"][-1]==prompts["path"][-1],"error count")
    return table,dict(prompts=prompts,pairs=pairs,sites=sites,control=control)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    raw = read("display")
    check(len(raw)==480 and {r["series"] for r in raw}==set(COMPLETE),"complete primary series")
    rows,estimates = [],{}
    for series in COMPLETE:
        units,estimates[series] = compare([r for r in raw if r["series"]==series])
        rows.extend(units)
    for filename,data in (("replacements.csv",csv_bytes(rows)),("replacements.json",json_bytes(estimates))):
        if args.write:
            (OUT/filename).write_bytes(data)
        check((OUT/filename).read_bytes()==data,filename)
    print("Built minimum correction curves for 240 installations, 480 pairs and 960 unmasked inferences.")


if __name__=="__main__":
    main()
