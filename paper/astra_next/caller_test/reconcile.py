"""Compare independent mathematics, assignment decoding and layout totals."""
import argparse
from collections import defaultdict
import json

from ..caller_check import verify as reader
from ..cube_audit import verify as proof
from ..record import check
from . import study


def proofs():
    items = json.loads((study.HERE/"limits.json").read_bytes())["classes"]
    n = 0
    for r in items:
        d = r["bits"]
        orbits = list(proof.orbits(d))
        for k in range(d+1):
            b = proof.distances(d,k,orbits)
            f = r["families"][str(k)]
            check(len(b)==r["labelings"] and f["distance_sha256"]==study.digest(b),"distance digest")
            check(f["maximum"]==(1<<d)-b[r["target"]] and
                  f["distribution"]==[b.count(i) for i in range(max(b)+1)],"threshold maximum")
            n += len(b)
    check(n==328752,"number of degree and labeling combinations")
    return n


def possible_shifts(pairs):
    """Independent bound by assigning either polarity to fully missing decisions."""
    largest = [0,0]
    sure = [0,0]
    flexible = 0
    for a,b in pairs:
        opts = {v-u for u in range(2) for v in range(2) if a in (None,u) and b in (None,v)}
        if len(opts)==3:
            flexible += 1
        else:
            for i,x in enumerate((-1,1)):
                largest[i] += int(x in opts)
                sure[i] += int(opts=={x})
    return dict(changes=[min(sure),max(min(largest[0]+j,largest[1]+flexible-j)
                                       for j in range(flexible+1))],rise=sure[1],fall=sure[0])


def shift_check(rows,answers,arm):
    by_rule = {name:defaultdict(dict) for name in ("letter","physical","invert")}
    for r,a in zip(rows,answers,strict=True):
        m = r["meta"]
        if m["arm"]!=arm or m["iris"]==m["opal"]:
            continue
        key = r["prompt"].replace("Today Iris","Today Opal")
        for name,code in (("letter","AB"),("physical",m["labels"]),("invert",m["labels"][::-1] if m["producer"] else m["labels"])):
            by_rule[name][key][m["current"]] = None if a is None else code.index(a)
    out = {}
    for name,index in by_rule.items():
        check(len(index)==256,"unmatched literal pairs")
        out[name] = possible_shifts([(x[0],x[1]) for x in index.values()])
    return out


def compare(rows,answers,item):
    external = reader.score(rows,answers)
    for view,a in item["views"].items():
        b = external[view]
        c,u = a["caller"],b["caller"]
        check(a["correct_including_agreement"]==b["all_eight"],"all eight")
        check([c[j] for j in ("pairs","forward","reverse","net","invalid")]==
              [u[j] for j in ("pairs","up","down","net","invalid")],"caller table")
        for key,values in shift_check(rows,answers,view).items():
            check(all(a["common_shift"][key][j]==v for j,v in values.items()),"common shift")
        for d,z in b["dimensions"].items():
            own = a["conflict"][str(d)]
            observed = own["observed"]
            check(observed["target"]==b["conflict"]["correct"] and
                  observed["valid"]==512-b["conflict"]["invalid"],"policy")
            check([observed[j] for j in ("groups","correct","opposite","possible","possible_opposite")]==
                  [z[j] for j in ("groups","perfect","opposite","possible_perfect","possible_opposite")],
                  "nested groups")
            for task,part in z["by_task"].items():
                v = own["tasks"][task]
                check((v["correct"],v["opposite"])==(part["perfect"],part["opposite"]),"tasks")
            for name,kind in (("omission","ignore_one"),(str(d-1),"degree_d_minus_1")):
                fit,other = own["fit"][name],z[kind]
                check(all(fit[key]==other[key] for key in ("changes","exact")),"corrections")
                for edge in ("best","worst"):
                    hist = fit[edge+"_histogram"]
                    check(sum(hist)==sum(other[edge].values()) and
                          hist==[other[edge][i] for i in range(len(hist))],"histogram")
        if view!="raw":
            a1,b1 = item["paired"][view],external["raw_to"][view]
            check([a1[j] for j in ("both","gain","loss","neither")]==
                  [b1[j] for j in ("both","gained","lost","neither")],"transition")


def main(sealed=False):
    plans = {k:reader.frozen(k) for k in reader.FROZEN}
    if sealed:
        logs = reader.sealed(plans)
        result = json.loads((study.HERE/"results.json").read_bytes())
        for k,events in logs.items():
            compare(plans[k][2],[reader.answer(event) for event in events],result[k])
        print("Two sealed profiles, three arms, three dimensions and all pairings agree.")
    else:
        print(proofs(),"distances agree with the independent orbit certificates.")
        rows = plans["g"][2]
        reader.synthetic(rows)
        synthetic = study.synthetic(rows,lambda m,a:(m["start"]^m["current"]) if m["arm"]=="raw"
                                    else m["producer"]^int(a==1))
        # Also include invalid labels and a complete missing pair.
        for m in synthetic:
            if m["order"] and m["swap"] and m["iris"]==9 and (m["current"] or m["producer"]):
                m.update(mode=None,follow=None,match=False)
        it = iter(synthetic)
        replies = [next(it) if r["meta"]["arm"] in reader.ARMS else None for r in rows]
        answers = [None if r is None or r["mode"] is None else r["labels"][r["mode"]] for r in replies]
        compare(rows,answers,study.audit(synthetic))
        print("Frozen plans and synthetic outcomes agree.")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sealed",action="store_true")
    main(parser.parse_args().sealed)
