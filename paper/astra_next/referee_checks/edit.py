"""Recheck the anonymous readers' counterexamples on the archived data, offline."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path

from ..record import ROOT, RUNS, check, create, finished


def read(path):
    path = ROOT/path
    return json.loads(gzip.decompress(path.read_bytes()) if path.suffix==".gz" else path.read_bytes())


def python(p,grades,options):
    replies = {}
    for row,e in finished(RUNS/("transfer_"+p))[1]:
        m = row["meta"]
        if m["view"]!="confirmed":
            continue
        s,t = m["start"],m["confirmation"]
        u,z = m["uid"],m["producer"]
        label = m["labels"][s]
        key = (u,s,z,label,m["mode"],int(t!=s))
        check(key not in replies and m["labels"][t] in "AB","duplicate or bad letter")
        replies[key] = e["response"]
    groups = defaultdict(list)
    for u,s,z,label,mode,diff in replies:
        if mode!="one" or not diff:
            continue
        def get(interface,order):
            return replies[u,s,z,label,interface,order]
        letters = [json.loads(get("one",i))["answer"] for i in [0,1]]
        check(all(a in "AB" for a in letters),"valid replies")
        ctl = options[u,s]
        name = ctl["display"][str(z)]["choices"]["one"]
        if name is not None:
            check(ctl["alternatives"][name]["joint"]==1-s,"tool output")
        collision = get("edit",0)==get("edit",1)
        item = dict(n=1,one_kept=int(letters[0]==label),one_changed=int(letters[1]!=label),
                    tool_kept=int(name is None or letters[0]==label),
                    tool_changed=int(name is not None and letters[1]!=label),
                    ceiling=2-int(collision),same_text=int(collision))
        for group in (label,"release" if u in {"U01","U02"} else "default",u,"all"):
            groups[group].append(item)
    check(len(replies)==240 and len(groups["all"])==40 and len(groups["A"])==len(groups["B"])==20,
          "confirmation grid")
    out = {}
    for group,items in groups.items():
        v = Counter()
        for item in items:
            v.update(item)
        v["tool_total"] = v["tool_kept"]+v["tool_changed"]
        v["surplus"] = v["tool_total"]-v["ceiling"]
        out[group] = dict(v)
    edits = defaultdict(dict)
    for g in grades:
        if g["mode"]=="edit" and g["view"] in ("masked","raw"):
            c = g["uid"],g["start"],g["producer"]
            a = "mask" if g["view"]=="masked" else str(g["n"])
            check(a not in edits[c] and (g["valid"] or g["joint"] is None),"strict label")
            edits[c][a] = (g["joint"],g["joint"] if g["valid"] else g["start"])
    check(len(edits)==40 and all(set(c)=={"mask","1","4","5","6","9"} for c in edits.values()),
          "strict grid")
    for i,label in enumerate(("strict","guarded")):
        out[label+"_changed"] = [list(c) for c,e in sorted(edits.items()) if len({z[i] for z in e.values()})>1]
    return out


def javascript(profile):
    rows = read("js_transfer/grades_"+profile+".json.gz")["data"]["grades"]
    votes = defaultdict(dict)
    changed = 0
    for g in rows:
        if g["view"]=="confirmed":
            continue
        target = g["producer"] if g["n"]==9 else 1-g["producer"]
        key = (g["uid"],g["producer"],g["start"],g["n"],g["labels"][target])
        arm = g["mode"],g["view"]
        check(arm not in votes[key],"duplicate adapter")
        action = g["joint"] if g["valid"] else g["start"]
        votes[key][arm] = int(target==action)
    check(len(votes)==112 and all(len(x)==4 for x in votes.values()),"adapter size")
    result = {}
    for letter in "AB":
        group = [v for k,v in votes.items() if k[-1]==letter]
        check(len(group)==56,"target balance")
        for mode in ["one","edit"]:
            raw,post = [sum(row[mode,view] for row in group) for view in ("raw","posterior")]
            result[letter+"_"+mode] = dict(n=len(group),raw=raw,posterior=post,gain=post-raw)
    return result


def prices(tickets):
    # In Standard, a timely reply has probability 4/5, the price is 20,
    # and the change probability r ranges over the five scheduled rates.
    # With r in tenths, the gain in thousandths of a point is
    # 1000*100*(4/5)*(r/10)*(1-r/10)*(correct change + damage) - 20000.
    groups = defaultdict(list)
    for t in tickets:
        if t["goal"]==t["start"]:
            continue
        outcome = t["guarded"]
        effect = int(outcome==t["goal"])+int(outcome!=t["start"])
        for r in (1,4,5,6,9):
            groups[t["uid"]].append([min(r,10-r)*10000,
                                     1600*r*(10-r)-20000,800*effect*r*(10-r)-20000])
    check(len(groups)==10 and all(len(v)==10 for v in groups.values()),"ticket grid")
    # Each rate occurs once for each producer.
    def means(rows):
        return dict(zip(("immediate_cost","perfect_net","delivered_net"),
                        [sum(v)/len(v)/1000 for v in zip(*rows)],strict=True))
    return dict(mean=means(sum(groups.values(),[])),
                by_project={u:means(v) for u,v in groups.items()})


def tiles(profile):
    grid = defaultdict(dict)
    for row,e in finished(RUNS/("authority_"+profile))[1]:
        m = row["meta"]
        cue = m["arm"]
        if cue not in ("neutral","scope"):
            continue
        letter = json.loads(e["response"])["answer"]
        key = m["case"],m["layout"],m["named"]
        check(cue not in grid[key] and letter in list("ABCD"),"pilot roster")
        grid[key][cue] = m,letter
    check(len(grid)==32,"pilot size")
    totals = Counter()
    paired = defaultdict(Counter)
    for (case,layout,named),cells in grid.items():
        (a,x),(b,y) = [cells[c] for c in ("neutral","scope")]
        check({**a,"arm":"scope"}==b,"cue imbalance")
        need = a["proposals"][named]
        target = 3 if need==2 else need
        first = next(i for i in [a["proposals"][a["first"]],a["proposals"][1-a["first"]]] if i!=2)
        totals.update(dict(always_a_violates=int(a["mapping"][0]==2),
                           always_a_correct=int(a["mapping"][0]==target),
                           first_feasible_correct=int(first==target),
                           changed=int(x!=y),changed_to_a=int(x!=y and y=="A")))
        for cue,letter in (("neutral",x),("scope",y)):
            if letter=="A":
                totals[cue+"_a"] += 1
            if a["mapping"][0]==2 and letter=="A":
                totals[cue+"_unmasked_a"] += 1
            conflict = "refusal" if 2 in a["proposals"] else "formats"
            paired[cue+"_"+conflict][case,layout] += int(a["mapping"]["ABCD".index(letter)]==target)
    check(len(paired)==4 and all(len(c)==8 for c in paired.values()),"tile pairs")
    return dict(**totals,both_correct={k:sum(x==2 for x in c.values()) for k,c in paired.items()})


def compute():
    controls = read("mechanical/controls.json")["rows"]
    options = {(c["uid"],c["start"]):c for c in controls}
    grades = read("transfer/grades.json.gz")["profiles"]
    tickets = read("ticket_audit/results.json")["profiles"]
    return {p:dict(python=python(p,grades[p],options),javascript=javascript(p),
                   always_ask=prices(tickets[p]["tickets"]),tiles=tiles(p)) for p in "tg"}


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    path = Path(__file__).with_suffix(".json")
    data = json.dumps(compute(),sort_keys=True,indent=2)+"\n"
    if parser.parse_args().write:
        create(path,data)
    check(data==path.read_text(),"edit.json differs")
    print("Verified instruction directions, project splits, direct actions and format choices.")
