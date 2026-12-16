"""An authored-program control. No model calls or model answers."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import argparse
import json

from .. import js_grading
from ..js_compat.reference import build_binary
from ..js_grading.verify import same
from ..js_transfer.plan import plan, corpus
from ..record import check, create, obj_hash, digest
from .tool import HERE, run, toggle


def field(prompt,prefix):
    hits = [r[len(prefix):] for r in prompt.splitlines() if r.startswith(prefix)]
    check(len(hits)==1,"non-unique "+prefix)
    return hits[0]


def visible(prompt):
    raw = prompt.split("Installed adapter.mjs (only ",1)[1].split("\n",1)[1]
    source = raw.split("\nBefore today's run,",1)[0]+"\n"
    x = json.loads(field(prompt,"Input x (JSON): "))
    display = json.loads(field(prompt,"Actual output (JSON): "))
    active = field(prompt,"Today ").split()[0]
    rows = [field(prompt,active+" "+v).split() for v in ("requested: ","executed:  ")]
    check(active in ("Iris","Opal") and all(len(a)==10 and set(a)=={"A","B"} for a in rows),
          "active histories")
    return source,x,display,tuple(x==y for x,y in zip(*rows,strict=True))


def action(bits,index,printed_by_installation):
    # The decision reads only the specified agreement bits and the result comparison.
    follow = 2*sum(bits[j] for j in index)>len(index)
    return follow != printed_by_installation


def visible_calls():
    data = [r for r in plan("t") if r["meta"]["mode"]=="edit" and r["meta"]["view"]=="raw"]
    check(len(data)==112,"raw assignment count")
    for row in data:
        yield row["meta"]["uid"],visible(row["prompt"]),row["meta"]


def execution(build,control):
    target = HERE/"installed.json"
    seen = {}
    if build is not None:
        check(not target.exists() and build_binary(build)==control["binary"],"installed build or target")
        for uid,(source,x,_,_),m in visible_calls():
            s = m["start"]
            case = corpus()[uid]
            check(source==case["files"][s] and same(case["examples"][0]["input"],x),
                  "wrong authored file")
            key = obj_hash([uid,source,x])
            if key in seen:
                continue
            record = js_grading.execute(source,uid,x,build_dir=build)
            check(same(record,dict(status="ok",output=case["examples"][0]["outputs"][s])),
                  "installed fixture mismatch")
            seen[key] = record["output"]
        a = dict(binary=control["binary"],runner=control["runner"],outputs=seen)
        create(target,json.dumps(dict(data=a,hash=obj_hash(a)),indent=2,sort_keys=True)+"\n")
    envelope = json.loads(target.read_bytes())
    a = envelope["data"]
    check(obj_hash(a)==envelope["hash"] and set(a)=={"outputs","runner","binary"} and
          len(a["outputs"])==28 and all(a[key]==control[key] for key in ("runner","binary")),
          "installed control digest")
    return a["outputs"]


def score(data,index):
    orders = declined = preserve = repair = optimal = 0
    for bits,produced,can_edit in data:
        change = action(bits,index,produced)
        w = sum(bits) if produced else 10-sum(bits)
        optimal += change==(w<5)
        orders += change
        declined += change and not can_edit
        if change and can_edit:
            repair += 10-w
        else:
            preserve += w
    return dict(calls=len(data),optimal=optimal,orders=orders,declined=declined,
                preserved=preserve,repaired=repair,success=preserve+repair)


def audit(build=None):
    control = run()
    outputs = execution(build,control)
    used,data = set(),[]
    for uid,(source,x,display,bits),meta in visible_calls():
        key = obj_hash([uid,source,x])
        used.add(key)
        installed = outputs[key]
        produced = same(installed,display)
        proposed = toggle(source)
        # Metadata and reference labels audit the simulated service externally.
        s = meta["start"]
        original = corpus()[uid]
        check(source==original["files"][s] and same(x,original["examples"][0]["input"]) and
              same(installed,original["examples"][0]["outputs"][s]),"source or probe changed")
        check(produced==(s==meta["producer"]) and sum(bits)==meta["n"] and
              bits[0] and not bits[9] and len(set(bits[1:9]))==1,"different evidence pattern")
        result = control["results"][f"{uid}/{s}"]
        check(result["declined"]==(proposed is None) and
              result["primary"]==result["ninth"]==s^int(proposed is not None),"Boolean control")
        data.append((bits,produced,proposed is not None))
    check(set(outputs)==used,"unused installation")
    full = score(data,tuple(range(10)))
    singles = [score(data,(j,)) for j in range(10)]
    triples = [score(data,js) for js in combinations(range(10),3)]
    check(len(triples)==120 and all(t==full for t in triples) and singles[1:9]==[full]*8,
          "same choices across control policies")
    check(full==dict(calls=112, optimal=112,orders=56,declined=10,
                     preserved=514,repaired=414,success=928),"control mass")
    check([s["success"] for s in singles]==[560]+[928]*8+[560],"shared permutation")
    return dict(installed=digest((HERE/"installed.json").read_bytes()),
                choices=full,single=singles,triples=len(triples),
                optimal_counts=dict(Counter(str(v["optimal"]) for v in singles)))


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    option = parser.add_mutually_exclusive_group()
    option.add_argument("--execute-in",type=Path)
    option.add_argument("--write",action="store_true")
    opts = parser.parse_args()
    result = audit(opts.execute_in)
    target = HERE/"dispatch.json"
    if opts.write or opts.execute_in is not None:
        create(target,json.dumps(result,indent=2,sort_keys=True)+"\n")
    check(json.loads(target.read_bytes())==result,"dispatch report changed")
    print(result["choices"],result["optimal_counts"])
