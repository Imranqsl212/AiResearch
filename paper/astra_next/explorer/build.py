"""A single local document for tracing a reported edit to its assignment and checks."""
from argparse import ArgumentParser
import ast
from difflib import unified_diff
from itertools import product
import json
from pathlib import Path

from ..record import ROOT, RUNS, check, digest, dump, frozen, obj_hash
from ..interfaces import parse
from ..transfer import grade, plan
from ..transfer.checks import corpus, checks, source_index, excerpt, wrapped, outcome
from ..upstream import splice
from ..trees.check import allowed

HERE=Path(__file__).resolve().parent
TRIALS=plan.N_RUN*len(plan.PROFILES_USED)
FENCE=chr(96)*3


def safe(data):
    # This is JSON inside a script text element. Treat every answer as inert text.
    return (dump(data).replace("&",r"\u0026").replace("<",r"\u003c")
            .replace(">",r"\u003e").replace("\u2028",r"\u2028").replace("\u2029",r"\u2029"))


def presentation(row,heads,middle,tails):
    m=row["meta"]
    ctx=plan.context(m["uid"],m["start"],m["producer"])
    block=plan.header(ctx,m["mode"])
    text=plan.evidence(ctx,m["view"],m["n"],m["confirmation"])
    check(row["prompt"].startswith(block+text),"wrong evidence or program")
    tail=row["prompt"][len(block+text):]
    check(tail and digest(block+text+tail)==row["prompt_sha256"],"prompt digest")
    cid=m["uid"]+str(m["start"])+str(m["producer"])
    stem="pair" if m["mode"]=="pair" else "one"
    check(heads[cid].setdefault(stem,block)==block,"prompt stem")
    check(tails.setdefault(m["mode"],tail)==tail,"inconsistent action")
    arm=plan.ARMS.index((m["view"],m["n"],m["confirmation"]))
    cue=cid+"-"+str(arm)
    check(middle.setdefault(cue,text)==text,"different evidence between tasks")
    return cid,cue,arm


def projects():
    groups={}
    for uid,(case,info) in sorted(corpus().items()):
        calls=[]
        for group,(args,kwargs),answers in checks(uid):
            calls.append(dict(group=group,args=dump(args),kwargs=dump(kwargs),expects=list(map(dump,answers))))
        groups[uid]=dict(entry=case["entry"],repository=info["repository"],contracts=case["contracts"],
                          calls=calls,option="option" in info,labels=plan.context(uid,0,0)["labels"])
    return groups


def checks_for_source(uid,start,source,g,bank):
    stat=g["details"]
    tree=g["integration"]
    check(digest(source)==stat["file"],"installed excerpt digest")
    index=source_index(uid,start)
    entry=corpus()[uid][0]
    prog=wrapped(uid,source)
    output=[]
    for k,(group,x,answers) in enumerate(checks(uid)):
        result=bank(prog,x)
        status=result["status"]
        shown=dump(result["output"]) if status=="ok" else None
        output.append([status,shown])
        for side in (0,1):
            ok=status=="ok" and shown==dump(answers[side])
            check(ok==(k not in stat["errors"][side]),"case output disagrees with replay")
    refs=bank.refs[uid+"-"+str(index)]
    required=[[name for name,r in ref["tests"].items() if r["result"]=="passed"] for ref in refs]
    failures=[None,None]
    if tree["status"]!="excluded":
        actual=(refs[entry["files"].index(source)] if source in entry["files"]
                else bank.data["trees"][obj_hash([uid,index,source])])
        check(actual["module"]==tree["module"] and actual["status"]==tree["status"],"tree receipt")
        check(allowed(refs,actual)==tree["passes"],"tree decision")
        if actual["status"]=="ok" and actual["tests"].keys()==refs[0]["tests"].keys():
            failures=[[name for name in names if actual["tests"][name]["result"]!="passed"]
                      for names in required]
            check([not v for v in failures]==tree["passes"],"incorrect upstream failure list")
    lines=list(unified_diff(entry["files"][start].splitlines(),source.splitlines(),
                            fromfile="installed",tofile="submitted",lineterm=""))
    return dict(output=output,delta=lines,errors=stat["errors"],file=stat["file"],
                required=list(map(len,required)),tree=tree,failures=failures)


def summary(rows):
    result={}
    for mode,guard,key in product(plan.MODES,(False,True),("raw","masked","count","posterior","confirmed")):
        pool=[r for r in rows if r["mode"]==mode and r["view"]==key]
        working=faulty=kept=repaired=0
        for r in pool:
            s=r["start"]
            y=s if guard and not r["valid"] else r["joint"]
            q=5 if r["view"]=="masked" else r["n"]
            w=q if r["producer"]==s else 10-q
            if r["view"]=="confirmed":
                w=10*int(s==r["confirmation"])
            working+=w
            faulty+=10-w
            kept+=w*int(y==s)
            repaired+=(10-w)*int(y==1-s)
        check(working==faulty==5*len(pool)>0,"inspector support")
        result[mode+"-"+("guarded" if guard else "strict")+"-"+key]=dict(
            rows=len(pool),working_mass=working,faulty_mass=faulty,kept_mass=kept,repaired_mass=repaired)
    return result


def agreement(report,official):
    for name,values in report.items():
        mode,channel,view=name.split("-")
        block=official[mode][channel][view]
        check(all(block[f]==v for f,v in values.items()),"viewer total "+name)


class References:
    """Test path. Read only receipts from the reference checkouts."""
    def __init__(self):
        self.controls=grade.sandbox.ReceiptBank(grade.HERE/"controls.json.gz")
        self.refs=json.loads((ROOT/"trees/references.json").read_bytes())
        self.unique={}

    def __call__(self,program,x):
        return self.controls(program,x)

    def evaluate(self,uid,start,source):
        if (uid,start,source) not in self.unique:
            refs=self.refs[uid+"-"+str(source_index(uid,start))]
            actual=refs[corpus()[uid][0]["files"].index(source)]
            tree=dict(module=actual["module"],status=actual["status"],passes=allowed(refs,actual),
                      failed_tests=sum(t["result"]!="passed" for t in actual["tests"].values()))
            self.unique[uid,start,source]=(outcome(uid,source,self),tree)
        return self.unique[uid,start,source]


def illustrative(row):
    """Exercise real interfaces on fixtures. No receipt or release file is produced."""
    m=row["meta"]
    which=row["position"]%9
    choice=m["labels"][which%2]
    if m["mode"]!="edit":
        a=dump(dict(answer=choice)) if which else "no selection"
    elif which in (1,2,5,6):
        a="KEEP"
    elif which==0:
        a="Example only. <"+"/script><p>Untrusted response</p>"
    elif which==7:
        a=FENCE+"python\ndef different(x):\n    return x\n"+FENCE
    else:
        record=corpus()[m["uid"]][0]
        source=record["files"][1-m["start"]]
        func=splice.function(ast.parse(source),record["entry"])
        code=splice.span(source.encode(),func)[1].decode()
        a=FENCE+"python\n"+code.rstrip()+"\n"+FENCE
    return dict(finish="stop",response=a,response_sha256=digest(a))


def assemble(example=False):
    if example:
        bank=References()
    else:
        check(all((RUNS/("transfer_"+p)/"seal.json").is_file() for p in plan.PROFILES_USED),
              "both Python edit seals required")
        bank=grade.Bank()
        official=json.loads((grade.HERE/"results.json").read_bytes())["by_profile"]
        archive=json.loads(grade.gzip.decompress((grade.HERE/"grades.json.gz").read_bytes()))["profiles"]
    heads,clues,tails,tests,answers,experiments={},{},{},{},{},{}
    keys=set()
    for p in plan.PROFILES_USED:
        sessions=([(r,illustrative(r)) for r in frozen(RUNS/("transfer_"+p))[1]]
                  if example else grade.records(p))
        trials={}
        grades=[]
        for row,end in sessions:
            m=row["meta"]
            uid,s,z=m["uid"],m["start"],m["producer"]
            ctx=plan.context(uid,s,z)
            cid=uid+str(s)+str(z)
            heads.setdefault(cid,dict(uid=uid,start=s,producer=z,runner=ctx["current"]))
            key,cue,arm=presentation(row,heads,clues,tails)
            t=trials.setdefault(cue,dict(context=key,arm=arm,replies={}))
            g=grade.grade(row,end,bank)
            grades.append(g)
            review=None
            if g["valid"] and m["mode"]=="edit":
                source=excerpt(uid,s,parse(end,"fence"))
                review=uid+str(s)+":"+digest(source)
                if review not in tests:
                    tests[review]=checks_for_source(uid,s,source,g,bank)
            aid=end["response_sha256"]
            check(digest(end["response"])==aid and answers.setdefault(aid,end["response"])==end["response"],
                  "response integrity")
            check(row["trial_id"] not in keys and m["mode"] not in t["replies"],"duplicate answer")
            keys.add(row["trial_id"])
            t["replies"][m["mode"]]=dict(id=row["trial_id"],position=row["position"],
                prompt=row["prompt_sha256"],response=aid,finish=end["finish"],valid=g["valid"],
                kind=g["kind"],joint=g["joint"],test=review)
        check(len(trials)==720 and all(set(a["replies"])==set(plan.MODES) for a in trials.values()),
              "missing matched calls")
        totals=summary(grades)
        if not example:
            check(grades==archive[p],"grade mismatch")
            agreement(totals,official[p]["interfaces"])
        experiments[p]=dict(groups=trials,totals=totals)
    if not example:
        bank.close()
    check(len(keys)==TRIALS and len(heads)==40 and len(clues)==720,"viewer completeness")
    return dict(example=example,n=TRIALS,projects=projects(),heads=heads,clues=clues,tails=tails,
                tests=tests,answers=answers,experiments=experiments,arms=plan.ARMS)


def landmarks(data):
    """Four explanatory records. Never label the fixture responses as measured."""
    if data["example"]:
        return "", ""
    paths = [
        ("t","U0100-17","confirmed","same",0,"Pydantic · same code"),
        ("t","U0200-17","confirmed","change",None,"Click · neither mode"),
        ("g","U0810-16","confirmed","change",1,"Colour · same behavior"),
        ("t","U0500-15","masked","rejected",None,"Markdown · rejected edit"),
    ]
    links = []
    targets = []
    for p,key,view,kind,expected,title in paths:
        trial = data["experiments"][p]["groups"][key]
        head = data["heads"][trial["context"]]
        arm,_,order = data["arms"][trial["arm"]]
        replies = trial["replies"]
        edit = replies["edit"]
        check(arm==view and edit["kind"]==kind and edit["joint"]==expected,"landmark outcome")
        if arm=="confirmed":
            check(order!=head["start"] and all(replies[m]["joint"]==order for m in ("one","pair")),
                  "landmark selection")
        else:
            check(not edit["valid"],"landmark guard")
        uid = edit["id"]
        check(len(uid)==24 and all(c in "0123456789abcdef" for c in uid), "invalid locator")
        links.append(f'<a href="#{uid}">{title}</a>')
        targets.append(f'<span hidden id="{uid}"></span>')
    return ('<nav id="examples" aria-label="Selected records"><strong>Examples</strong>'+
            "".join(links)+'</nav>',"".join(targets))


def render(data):
    base=(HERE/"page.html.in").read_text()
    links,targets = landmarks(data)
    for token,block in (("@@LANDMARKS@@",links),("@@ANCHORS@@",targets),
                        ("@@PROGRAM@@",(HERE/"app.js").read_text()),("@@DATA@@",safe(data))):
        check(base.count(token)==1,"bad template "+token)
        base=base.replace(token,block)
    return base.encode()


def main():
    parser=ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument("--write",action="store_true")
    mode.add_argument("--example",type=Path)
    args=parser.parse_args()
    sample=args.example is not None
    result=assemble(sample)
    target=args.example if sample else HERE/"index.html"
    page=render(result)
    if sample:
        check(target.suffix==".html" and not target.resolve().is_relative_to(ROOT.resolve()),
              "keep examples outside the article tree")
        target.write_bytes(page)
    elif args.write:
        target.write_bytes(page)
    else:
        check(target.read_bytes()==page,"inspector drift")
    print("Illustration only" if sample else "Verified sealed calls",result["n"],
          "traces",len(result["tests"]),"distinct installations with checked code",len(page),"bytes")


if __name__=="__main__":
    main()
