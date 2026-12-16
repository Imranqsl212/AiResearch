"""Export observed choices and the two switch directions per project for a local exercise."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

from ..record import ROOT, check, dump
from ..fee_value.study import choices, OFFERS

HERE = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT/(name+".json")).read_bytes())


def exact(x):
    check(int(x)==x,"non-integral probabilities or fees")
    return int(x)


def export(profile,source,projects,reference,weights):
    tickets = {(x["uid"],x["start"]):x for x in source["tickets"] if x["goal"]!=x["start"]}
    check(len(tickets)==20 and len(projects)==10 and len(weights["increments"])==20,"ticket keys")
    groups = {}
    for u,s,arm,menu,(fix,damage) in choices(profile,source["tickets"]):
        t = tickets[u,s]
        case = projects[u]
        fee,arrival = exact(menu.price*100),exact(menu.ontime*10)
        block = groups.setdefault(arm,dict(offer=arm,price=fee,arrival=arrival,items={}))
        check((block["price"],block["arrival"])==(fee,arrival),"offer drift")
        outcome = "repair" if fix else "neither" if damage else "retain"
        row = block["items"].setdefault((u,s),dict(uid=u,id=t["trial_id"],start=s,
             name=case["project"],entry=case["entry"],want=case["contracts"][1-s],
             achieved=outcome,choices=[]))
        check(menu.choice in ("A","L","S","K") and row["achieved"]==outcome,"invalid or changing ticket")
        row["choices"].append([exact(menu.fault*10),menu.choice])
    check(set(groups)==set(OFFERS),"offer set")
    for name,block in groups.items():
        items = block["items"] = [block["items"][i] for i in sorted(tickets)]
        for r in items:
            r["choices"].sort()
            check(Counter(v[0] for v in r["choices"])=={i:2 for i in (1,4,5,6,9)},"probabilities")
            if name=="standard":
                gap = {"repair":0,"neither":1,"retain":2}[r["achieved"]]
                gain = sum(b*(10-b)*block["arrival"]*gap for b,a in r["choices"] if a=="A")
                check(gain==weights["increments"][r["id"]],"threshold weights")
        tally = Counter(a for r in items for _,a in r["choices"])
        check(tally == reference[name]["implementation"]["actions"] and sum(tally.values())==200,
              "wrong actions")
    return groups


def render():
    source = load("ticket_audit/results")["profiles"]
    projects = {x["id"]:x for x in load("upstream/cases")}
    reference = load("fee_value/results")["profiles"]
    scores = load("fee_value/threshold")["profiles"]
    data = {p:export(p,source[p],projects,reference[p],scores[p]) for p in "tg"}
    text = dump(data).replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026")
    base = (HERE/"ask.html.in").read_text()
    check(base.count("@DATA@")==base.count("@CODE@")==1,"bad template")
    return base.replace("@CODE@",(HERE/"ask.js").read_text()).replace("@DATA@",text)


if __name__=="__main__":
    parser = ArgumentParser()
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    path = HERE/"ask.html"
    content = render()
    if args.write:
        path.write_text(content)
    check(path.read_bytes()==content.encode(),"wrong clarification demo")
    print("2,000 observed choices with 40 reusable changes. Offline clarification page matches data.")
