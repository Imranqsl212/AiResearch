"""Tool-generated controls on single visible calls. No model answers or pilot caches."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path

from ..deploy.rules import read
from ..record import check, create, digest, dump, frozen, RUNS
from ..transfer.checks import checks, corpus, wrapped, excerpt
from ..transfer.grade import Bank, grade
from .rule import installed, propose, same, eligible, select

HERE = Path(__file__).resolve().parent
EXECUTIONS = HERE/"executions.json.gz"
CONTROL = HERE/"controls.json"
METHODS = ("named","literal","one","first","last")


def contexts():
    found = {}
    for row in frozen(RUNS/"transfer_g")[1]:
        m = row["meta"]
        if m["mode"]!="one":
            continue
        prompt = row["prompt"]
        uid,s = m["uid"],m["start"]
        src = installed(prompt)
        e = read(prompt,None)
        a,b,outs = found.setdefault((uid,s),(src,e.arguments,{}))
        check(src==a and same(e.arguments,b),"unstable excerpt")
        j = m["producer"]
        check(j not in outs or same(outs[j],e.actual),"inconsistent shown result")
        outs[j] = e.actual
    for uid,s in product(corpus(),(0,1)):
        src,args,outs = found[uid,s]
        first = checks(uid)[0]
        check(src==corpus()[uid][0]["files"][s] and same(first[1],[args,{}])
              and all(same(outs[i],first[2][i]) for i in (0,1)),"source and example")
    check(len(found)==20,"missing installation")
    return found


def catalog():
    return {(u,s,guard):propose(text,len(args),guard)
            for (u,s),(text,args,_) in contexts().items() for guard in (False,True)}


def fence(text):
    delim = chr(96)*3
    return dict(response=delim+"python\n"+text.rstrip()+"\n"+delim,finish="stop")


def evaluate(uid,s,candidate,bank):
    row = dict(trial_id=digest(candidate.source)[:24],meta=dict(uid=uid,start=s,mode="edit"))
    check(excerpt(uid,s,candidate.source)==candidate.source,"unexpected splice")
    result = grade(row,fence(candidate.source),bank)
    check(result["kind"]=="change","expected admissible change")
    return dict(sha256=digest(candidate.source),parameter=candidate.parameter,
                old=candidate.old,new=candidate.new,pinned=candidate.calls_preserved,
                joint=result["joint"],complete=result["complete"],
                errors=[len(x) for x in result["details"]["errors"]],
                statuses=result["details"]["status"],tree=result["integration"])


def at_one(uid,x,observed,source,options,bank):
    check(x[1]=={},"default calls only")
    r = bank(wrapped(uid,source),x)
    check(r["status"]=="ok","original call failed")
    answers = {v.parameter:bank(wrapped(uid,v.source),x) for v in options}
    return eligible(observed,r["output"],answers)


def table(uid,s,setup,bank):
    source,args,displayed = setup
    option = corpus()[uid][1].get("option",{}).get("name")
    changes = propose(source,len(args),True)
    names = [v.parameter for v in changes]
    check(len(set(names))==len(names),"duplicate parameter")
    check((option in names) if option is not None else (not names),"unexpected support")
    naive = propose(source,len(args),False)
    literal = next((v for v in naive if v.parameter==option),None)
    decisions,probes = {},[]
    for index,(kind,x,truth) in enumerate(checks(uid)):
        if x[1] or same(*truth):
            continue
        check(len(x[0])==len(args),"different arity")
        for p in (0,1):
            shown = displayed[p] if index==0 else truth[p]
            allowed = at_one(uid,x,shown,source,changes,bank)
            if index==0:
                selected = {m:select(m,names,allowed,option if m=="named" else None)
                            for m in METHODS if m!="literal"}
                selected["literal"] = option
                decisions[str(p)] = dict(eligible=allowed,choices=selected)
            probes.append(dict(index=index,kind=kind,producer=p,eligible=allowed))
    check(len(decisions)==2,"displayed call is not diagnostic")
    repaired = {v.parameter:evaluate(uid,s,v,bank) for v in changes}
    return dict(uid=uid,start=s,source_sha256=digest(source),option=option,
                literal=evaluate(uid,s,literal,bank) if literal else None,alternatives=repaired,
                order=names,display=decisions,probes=probes)


def assignments(item,p,method):
    selected = item["display"][str(p)]["choices"][method]
    if selected is None:
        return None
    return item["literal"] if method=="literal" else item["alternatives"][selected]


def decisions(item,method,other=False):
    s = item["start"]
    r = Counter(cases=0,accepted=0,repaired=0,wrong=0,unidentified=0,ambiguous=0)
    for case in item["probes"]:
        if not other and case["index"]!=0:
            continue
        r["cases"] += 1
        if len(case["eligible"])>1:
            r["ambiguous"] += 1
        if method in ("literal","named"):
            choice = assignments(item,case["producer"],method)
        else:
            name = select(method,item["order"],case["eligible"])
            choice = item["alternatives"].get(name)
        if choice is not None:
            r["accepted"] += 1
            y = choice["joint"]
            r["repaired" if y==1-s else "wrong" if y==s else "unidentified"] += 1
    return r


def totals(data):
    out = {}
    for subset,items in [("all",data),("options",[i for i in data if i["option"] is not None])]:
        for mode in ("shown","diagnostic"):
            result = {}
            for method in METHODS:
                row = Counter()
                for item in items:
                    row.update(decisions(item,method,mode=="diagnostic"))
                check(row["accepted"]==sum(row[x] for x in ("repaired","unidentified","wrong")),
                      "denominator")
                result[method] = dict(row)
            out[subset+"_"+mode] = result
    return out


def collect(root=None):
    bank = Bank(root,EXECUTIONS)
    if root:
        # This cache contains only the reviewed automatic transformations.
        bank.storage = root/"mechanical-cache"/bank.identity/bank.storage.name
        bank.storage.mkdir(parents=True,exist_ok=True)
    data = [table(u,s,c,bank) for (u,s),c in sorted(contexts().items())]
    report = dict(rows=data,summary=totals(data),executions=bank.close())
    report.update(receipt=digest(EXECUTIONS.read_bytes()))
    return report


def verify(root=None,write=False):
    if root or write:
        check(not CONTROL.exists(),"control table already present")
    report = collect(root)
    text = json.dumps(report,ensure_ascii=False,indent=2,sort_keys=True)+"\n"
    if root or write:
        create(CONTROL,text)
    check(CONTROL.read_bytes()==text.encode(),"control data drift")
    return report


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--execute-in",type=Path,help="Execute reviewed control sources in isolation")
    group.add_argument("--write",action="store_true",help="Build a missing table using existing receipts")
    args = parser.parse_args()
    result = verify(args.execute_in,args.write)
    print(result["executions"])
    for k,v in result["summary"].items():
        print(k,dump(v))
