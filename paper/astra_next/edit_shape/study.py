"""Secondary edit analysis. Default mode opens only the reference texts and study code."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path

from ..record import ROOT, RUNS, check, create, digest, dump
from ..transfer.checks import corpus
from ..transfer.plan import ARMS, N_RUN, PROFILES_USED, verify_times
from ..transfer.score import by_condition
from .controls import controls
from .shapes import SHAPES, SIGNS, inspect

HERE = Path(__file__).resolve().parent
FAMILIES = {"releases":("U01","U02"),"recursive":("U03",),
            "seven_options":tuple(f"U{i:02d}" for i in range(4,11))}
VIEWS = ("raw","masked","count","posterior","confirmed")
COUNT = ("rows","valid","working","faulty","preserved","guarded_preserved","repaired",
         "start_pass","other_pass","neither")


def entry(row, end, grade):
    m = row["meta"]
    check(m["mode"]=="edit" and row["trial_id"]==grade["trial_id"] and grade["finish"]==end["finish"]
          and all(grade[k]==v for k,v in m.items()), "response assignment mismatch")
    uid, s = m["uid"],m["start"]
    shape, signs, h, kind = inspect(uid,s,end)
    valid = kind not in ("invalid","rejected")
    y = grade["joint"]
    check(grade["valid"] is valid and grade["kind"]==kind, "response type drift")
    check(y is None or (type(y) is int and y in (0,1) and valid),"invalid joint grade")
    if valid:
        check(h==grade["details"]["file"],"insertion digest drift")
        if kind in ("keep","same"):
            check(y==s,"installed behavior drift")
    else:
        check("details" not in grade,"unexpected file details")
    if m["view"]=="confirmed":
        b = 10*int(s!=m["confirmation"])
    elif m["view"]=="masked":
        b = 5
    else:
        b = m["n"] if s!=m["producer"] else 10-m["n"]
    return dict(trial_id=row["trial_id"],uid=uid,view=m["view"],start=s,producer=m["producer"],
                n=m["n"],confirmation=m["confirmation"],shape=shape,signs=list(signs),
                valid=valid,faulty=b,pass_class="invalid" if not valid else
                "neither" if y is None else "start_pass" if y==s else "other_pass")


def tally(rows):
    out = Counter(dict.fromkeys(COUNT,0))
    for r in rows:
        b = r["faulty"]
        passed = r["pass_class"]
        out.update(dict(rows=1,valid=int(r["valid"]),working=10-b,faulty=b,
                        preserved=(10-b)*int(passed=="start_pass"),
                        guarded_preserved=(10-b)*int(passed in ("invalid","start_pass")),
                        repaired=b*int(passed=="other_pass")))
        if r["valid"]:
            out[passed]+=1
    check(out["valid"]==sum(out[k] for k in ("start_pass","other_pass","neither")) and
          0<=out["preserved"]<=out["guarded_preserved"]<=out["working"] and
          0<=out["repaired"]<=out["faulty"] and out["working"]+out["faulty"]==10*len(rows),"mass")
    return dict(out)


def group(rows):
    cells = {s:tally([r for r in rows if r["shape"]==s]) for s in SHAPES}
    total = tally(rows)
    check(all(total[k]==sum(v[k] for v in cells.values()) for k in COUNT),"partition drift")
    signs = {s:tally([r for r in rows if s in r["signs"]]) for s in SIGNS}
    return dict(total=total,shapes=cells,signs=signs)


def compare(cell, scores, guard):
    t = cell["total"]
    names = dict(rows="rows",valid="valid",working="working_mass",faulty="faulty_mass",
                 repaired="repaired_mass")
    names["guarded_preserved" if guard else "preserved"]="kept_mass"
    check(all(t[k]==scores[v] for k,v in names.items()),"primary score mismatch")


def analyze(rows, guarded, strict):
    check(len(rows)==len({r["trial_id"] for r in rows})==720,"edit denominator")
    key = {(r["uid"],r["start"],r["producer"],r["view"],r["n"],r["confirmation"]) for r in rows}
    expected = {(uid,s,p,*arm) for uid,s,p,arm in product(corpus(),(0,1),(0,1),ARMS)}
    check(key==expected,"missing edit cell")
    data = {}
    for v in VIEWS:
        items = [r for r in rows if r["view"]==v]
        result = group(items)
        compare(result,guarded[v],True)
        compare(result,strict[v],False)
        if v!="masked":
            for label,a in (("switch",1), ("retain",-1), ("tie",0)):
                part = [r for r in items if (r["faulty"]>5)-(r["faulty"]<5)==a]
                if part:
                    result[label]=group(part)
        data[v]=result
    # Preserve project membership and distinguish unequal evidence across the three strata.
    subsets = {uid:(uid,) for uid in corpus()}
    subsets.update(FAMILIES)
    cuts = {}
    for name,uids in subsets.items():
        cut = {}
        for view in ("raw","masked","confirmed"):
            part = [r for r in rows if r["uid"] in uids and r["view"]==view]
            if view=="confirmed":
                cut["switch"]=group([r for r in part if r["faulty"]==10])
                cut["retain"]=group([r for r in part if r["faulty"]==0])
            else:
                cut[view]=group(part)
        cuts[name]=cut
    return dict(views=data,subsets=cuts,ledger=rows)


def sealed():
    check(all((RUNS/("transfer_"+k)/"seal.json").is_file() for k in PROFILES_USED),
          "both complete Python transfer archives required")
    # score_all() without an execution root is a strict replay of the stored data.
    from ..transfer.grade import records, score_all
    report = ROOT/"transfer/results.json"
    primary = json.loads(report.read_bytes())
    check(primary["blocks"]==len(verify_times())==20,"transfer chronology")
    frozen = score_all()
    check(frozen["executions"]==primary["executions"],"different grading inputs")
    out = {}
    for k in PROFILES_USED:
        rows = records(k)
        grades = frozen["profiles"][k]
        check(len(rows)==len(grades)==N_RUN,"missing grades")
        entries = [entry(r,e,g) for (r,e),g in zip(rows,grades,strict=True) if r["meta"]["mode"]=="edit"]
        edits = [g for g in grades if g["mode"]=="edit"]
        p = primary["by_profile"][k]["interfaces"]["edit"]
        for guard,label in ((True,"guarded"),(False,"strict")):
            check(by_condition(edits,guard=guard)==p[label],"saved primary mismatch")
        out[k] = analyze(entries,p["guarded"],p["strict"])
    return dict(profiles=out,reference_controls=digest((HERE/"controls.json").read_bytes()),
                primary=digest(report.read_bytes()))


def table(header,rows):
    sep = ["---"]+["---:"]*(len(header)-1)
    return "\n".join("| "+" | ".join(map(str,row))+" |" for row in (header,sep,*rows))


def format_results(study):
    names = {"t":"Qwen3 4B Instruct 2507", "g":"Granite 4.0 Micro"}
    lines = ["# What arrived as an Edit response?",
             "Secondary diagnostic of the two Python profiles. [Definitions and controls](README.md) · "
             "[All cells and assignment labels](results.json)",
             "Classes describe the inserted function. Only the recorded joint tests determine which "
             "contract it satisfied. Each row below counts assigned responses, including repeated files. "
             "The two confirmed rows split 80 decisions by whether a client asked to retain or change. "
             "An option-only change can also update a docstring."]
    for k,profile in study["profiles"].items():
        views, subsets = profile["views"], profile["subsets"]
        groups = [(v.title(),views[v]) for v in VIEWS[:-1]]
        groups += [("Confirm "+a,views["confirmed"][a]) for a in ("retain","switch")]
        lines.extend(["## "+names[k], "### Disjoint counts",
                      table(["View","n","Format","Rejected","KEEP","Identical","Same AST",
                             "Doc","Option","Other header","Body"],
                            [[name,cell["total"]["rows"],*[cell["shapes"][s]["rows"] for s in SHAPES]]
                             for name,cell in groups]),
                      "### Raw and Masked contributions",
                      "The entries in each view give strict preserved, guarded preserved and repaired "
                      "mass in tenths. Repair is the same under both rules. Contributions use the "
                      "full denominator of 1,000 per Raw endpoint and 200 per Masked endpoint. "
                      "The last two columns multiply Masked contributions by five before subtraction. "
                      "Each net unit is 0.1 percentage point of the corresponding guarded endpoint."])
        rows = []
        for shape in (*SHAPES,"Total"):
            a,b = [views[v]["total"] if shape=="Total" else views[v]["shapes"][shape] for v in ("raw","masked")]
            triples = [" / ".join(str(g[f]) for f in ("preserved","guarded_preserved","repaired")) for g in (a,b)]
            rows.append([shape,*triples,a["guarded_preserved"]-5*b["guarded_preserved"],a["repaired"]-5*b["repaired"]])
        lines += [table(["Shape","Raw","Masked","Net preserved","Net repaired"],rows),
                  "### Choices where switching is strictly preferred",
                  "Every entry after n counts assignments out of n. Option and Body are exclusive. "
                  "One token is a subset of Option. Target AST ignores the top-level docstring. "
                  "The last three columns count admitted files meeting only the alternative, "
                  "only the installation or neither. KEEP is admitted. Invalids include failed splices."]
        rows = []
        for v in ("raw","count","posterior","confirmed"):
            cell = views[v]["switch"]
            t = cell["total"]
            rows.append([v,t["rows"],t["rows"]-t["valid"],cell["shapes"]["option_only"]["rows"],
                         cell["signs"]["one_token_option"]["rows"],cell["shapes"]["body"]["rows"],
                         cell["signs"]["opposite_without_doc"]["rows"],t["other_pass"],t["start_pass"],t["neither"]])
        lines += [table(["View","n","Invalid","Option","One token","Body","Target AST",
                         "Alternative","Installed","Neither"],rows),
                  "### Project counts",
                  "Each project has 20 Raw responses and four confirmed requests in each direction. "
                  "Raw outcomes are guarded masses in tenths per endpoint. Confirmed counts use the "
                  "number of actual instructions. The last three rows regroup the same decisions."]
        rows = []
        for uid,z in subsets.items():
            raw = z["raw"]
            t = raw["total"]
            s,h = z["switch"],z["retain"]
            rows.append([uid,t["rows"],raw["shapes"]["option_only"]["rows"],
                         raw["shapes"]["body"]["rows"],f'{t["guarded_preserved"]}/{t["working"]}',
                         f'{t["repaired"]}/{t["faulty"]}',s["shapes"]["body"]["rows"],
                         f'{s["total"]["other_pass"]}/{s["total"]["rows"]}',
                         f'{h["total"]["guarded_preserved"]//10}/{h["total"]["rows"]}'])
        lines += [table(["Project","Raw n","Option","Body","Preserve","Repair","Switch body",
                         "Switch success","Retain success"],rows)]
    return "\n\n".join(lines)+"\n"


def save_or_check(name,text,write):
    path = HERE/name
    if write:
        create(path,text)
    check(path.read_bytes()==text.encode(),"output drift "+name)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--sealed",action="store_true")
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    data = dict(controls(),sources={name:digest((HERE/name).read_bytes()) for name in
                                  ("README.md","controls.py","shapes.py","study.py","test_shape.py")})
    save_or_check("controls.json",json.dumps(data,sort_keys=True,indent=2)+"\n",args.write and not args.sealed)
    print("Static controls",data["opposite_counts"],"across",data["self_copies"],"directions")
    if args.sealed:
        result = sealed()
        save_or_check("results.json",dump(result)+"\n",args.write)
        save_or_check("readout.md",format_results(result),args.write)
        for k,report in result["profiles"].items():
            print(k,"Raw", {s:z["rows"] for s,z in report["views"]["raw"]["shapes"].items()})


if __name__=="__main__":
    main()
