"""Compute response-only bounds and score the decisions of a literal deployment tool."""
from collections import defaultdict
from itertools import product
import argparse
import gzip
import json

from .tool import run, HERE
from ..js_grading.libraries import PACKAGES, BY_CASE
from ..js_transfer import grade, plan, score
from ..record import ROOT, RUNS, check, create, digest


def outcomes(items,controls):
    """One point per shared assignment. Labels are physical states 0/1 or None."""
    pairs = defaultdict(dict)
    for g,response in items:
        key = g["uid"],g["start"],g["producer"],g["view"],g["n"]
        check(g["mode"] not in pairs[key],"duplicate interface")
        pairs[key][g["mode"]] = g,response
    rows = []
    for (uid,s,p,view,n),a in pairs.items():
        check(set(a)=={"one","edit"},"unpaired delivery")
        one,_ = a["one"]
        edit,text = a["edit"]
        check(all(one[k]==edit[k] for k in ("labels","confirmation")),"orders differ")
        x = score.effective(one)
        y = score.effective(edit)
        target = edit["confirmation"]
        w,f = score.weights(one)
        tool = controls[f"{uid}/{s}"]
        check(x in (0,1) and isinstance(text,str) and w+f==10,"bad decision or response")
        check((n==5 and target in (0,1)) if view=="confirmed"
              else (n in (1,9) and target is None),"view and target")
        def serve(decision,kind):
            return s if decision==s else tool[kind]
        d = dict(context=(uid,s,p),package=BY_CASE[uid],start=s,view=view,n=n,w=w,f=f,
                 one=x,edit=y,text=text,finish=edit["finish"],
                 tool=serve(x,"primary"),tool_ninth=serve(x,"ninth"),
                 order=x!=s,declined=x!=s and tool["declined"])
        if view=="confirmed":
            d.update(direct=serve(target,"primary"),direct_ninth=serve(target,"ninth"))
        rows.append(d)
    return rows


def ceiling(rows):
    buckets = defaultdict(dict)
    for r in rows:
        cell = buckets[r["context"]]
        check(r["n"] not in cell,"duplicate evidence")
        cell[r["n"]] = r
    same = same_finish = diff = 0
    for cell in buckets.values():
        check(set(cell)=={1,9},"incomplete pair")
        a,b = cell[1],cell[9]
        check({a["w"],b["w"]}=={1,9},"not opposite evidence")
        if a["text"]==b["text"]:
            same += 1
            diff += a["edit"]!=b["edit"]
            if a["finish"]==b["finish"]:
                same_finish += 1
                check(a["edit"]==b["edit"],"different execution of same message")
    n = len(rows)
    return dict(pairs=len(buckets),same=same,same_finish=same_finish,different_delivery=diff,
                text_cap=9*n-8*same,finish_cap=9*n-8*same_finish)


def cell(rows):
    check(rows and len({r["view"] for r in rows})==1,"mixed views")
    confirmed = rows[0]["view"]=="confirmed"
    n = len(rows)
    box = dict(calls=n,working=sum(r["w"] for r in rows),faulty=sum(r["f"] for r in rows),
               switch_orders=sum(r["order"] for r in rows),declined=sum(r["declined"] for r in rows))
    check(box["working"]==box["faulty"]==5*n,"unbalanced evidence")
    for k in ["one","edit","tool","tool_ninth"]+(["direct","direct_ninth"] if confirmed else []):
        box[k] = [sum(r["w"] for r in rows if r[k]==r["start"]),
                  sum(r["f"] for r in rows if r[k]==1-r["start"])]
    if not confirmed:
        bound = ceiling(rows)
        cap = bound["finish_cap"] if bound["different_delivery"] else bound["text_cap"]
        bound.update(gap=sum(box["tool"])-bound["text_cap"],
                     gap_ninth=sum(box["tool_ninth"])-bound["text_cap"],
                     intrinsic=n,ambiguity=9*n-cap,delivery=cap-sum(box["edit"]))
        check(0<=bound["delivery"] and sum(bound[k] for k in ("intrinsic","ambiguity","delivery"))
              ==10*n-sum(box["edit"]),"decoder decomposition")
        box["bound"] = bound
    return box


def report(rows):
    check(len(rows)==len({(r["view"],r["context"],r["n"]) for r in rows})==280,
          "assignment count")
    contexts = set(product(plan.corpus(),(0,1),(0,1)))
    summaries = {}
    for v in ("raw","posterior","confirmed"):
        group = [r for r in rows if r["view"]==v]
        check(len(group)==(56 if v=="confirmed" else 112) and
              {r["context"] for r in group}==contexts,"incomplete contexts")
        summaries[v] = dict(all=cell(group),
             by_package={p:cell([r for r in group if r["package"]==p]) for p in PACKAGES},
             leave_out={p:cell([r for r in group if r["package"]!=p]) for p in PACKAGES})
    return summaries


def one_profile(k,controls):
    _,pairs = grade.records(k,ROOT)
    data = grade.score_all(k)
    grades = data["grades"]
    archive = grade.unseal(gzip.decompress((ROOT/"js_transfer"/f"grades_{k}.json.gz").read_bytes()))
    check(archive["binary"]==controls["binary"] and
          archive["binding"]["runner"]==controls["runner"],"different grader")
    items = []
    for (r,end),g in zip(pairs,grades,strict=True):
        check(r["trial_id"]==g["trial_id"]==end["trial_id"],"different decision")
        items.append((g,end["response"]))
    summaries = report(outcomes(items,controls["results"]))
    base = score.score(grades)
    for mode in ("one","edit"):
        for v,d in summaries.items():
            ref = base["interfaces"][mode]["guarded"][v]
            check(d["all"][mode]==[ref["kept_mass"],ref["repaired_mass"]],"original marginal")
    return summaries


def sealed():
    profiles = plan.PROFILES_USED
    check(all((RUNS/plan.wave(k)/"seal.json").is_file() and
              (ROOT/"js_transfer"/f"grades_{k}.json.gz").is_file() for k in profiles),
          "missing JavaScript grades")
    controls = run()
    return dict(protocol=controls["protocol"],controls=digest((HERE/"controls.json.gz").read_bytes()),
                profiles={k:one_profile(k,controls) for k in profiles})


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    path = HERE/"results.json"
    output = sealed()
    source = json.dumps(output,indent=2,sort_keys=True)+"\n"
    if parser.parse_args().write:
        create(path,source)
    check(path.read_text()==source,"transfer comparison mismatch")
    for profile,d in output["profiles"].items():
        for v,b in d.items():
            print(profile,v,b["all"])
