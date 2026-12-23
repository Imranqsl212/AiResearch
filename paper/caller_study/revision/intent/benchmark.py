"""Build a local, portable benchmark with no model answers or repository excerpts."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import tempfile
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from . import evaluate, schedule
from .panel_checks import read,equivalent
from .run_clients import verify,receipts
from .stats import check

HERE=Path(__file__).resolve().parent

def encode(x):
    return json.dumps(x,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode()+b"\n"

def dataset(folder):
    values=dict(receipts(folder))
    cal={p:r["calls"][0]["selected"] for p,r in values.items()}
    for q,msg in schedule.plan(cal):
        task={"id":schedule.digest(msg),"prompt":msg}
        key=dict(id=task["id"],project=q.pid,arm=q.arm,a_file=q.flip,menu=q.menu,
                 observation=q.obs,rate_tenths=q.rate,row_first=q.first)
        if q.arm in schedule.CONTROLS:
            key.update(letter=q.letter(q.truth()),file=q.truth())
        else:
            calls=values[q.pid]["calls"]
            key.update(changed_inputs=sum(not equivalent(*a["selected"]) for a in calls[2:]),
                 both_pass=equivalent(*calls[1]["selected"]),
                 p0_tenths=5 if q.arm=="hidden" else q.posterior0(q.rate))
        yield encode(task),encode(key)

def contents(source):
    verify()
    a,b=zip(*dataset(source))
    check(len(a)==len(b)==2076,"benchmark size")
    files={"tasks.jsonl":b"".join(a),"scoring.jsonl":b"".join(b),
           "README.md":(HERE/"BENCHMARK.md").read_bytes(),"evaluate.py":(HERE/"evaluate.py").read_bytes()}
    files["SHA256SUMS"]="".join(sha256(b).hexdigest()+"  "+n+"\n" for n,b in sorted(files.items())).encode()
    return files

def validate(src,work):
    data=evaluate.inputs(work)
    ledger=read(src/"main_ledger.csv")
    estimates=read(src/"risks.csv")
    contrast=read(src/"contrasts.csv")
    margins=read(src/"controls.csv")
    groups=list(schedule.PROFILES)+["A","B","keep","switch","rate_rule","observe","opposite"]
    for p in groups:
        if p in schedule.PROFILES:
            selected=[r for r in ledger if r["profile"]==p]
            check([r["prompt_sha256"] for r in selected]==[r["id"] for r in data],"benchmark coverage")
            replies={r["prompt_sha256"]:r["letter"] for r in selected}
        else:
            replies={r["id"]:evaluate.rule(r,dict(rate_rule="modal",observe="observed",keep="file0",switch="file1").get(p,p)) for r in data}
        res=evaluate.evaluate(data,replies)
        if p in schedule.PROFILES:
            v,=[r for r in contrast if r["profile"]==p and r["left"]=="hidden"]
            for i,n in enumerate(("lower_bound_pp","upper_bound_pp")):
                check(abs(res["hidden_minus_stated_bounds_pp"][i]-float(v[n]))<1e-8,"benchmark bounds")
            for r in margins:
                if r["profile"]!=p:
                    continue
                name=r["arm"]+"_"+("file" if r["margin"]=="setting" else "letter")+"_"+r["target"]
                x=res["controls"][name]
                check((x["hits"],x["missing"])==(int(r["correct"]),int(r["missing"])),"benchmark control")
            # Compare exact group membership consequences to the study analyzer.
            peer=src.parent/"Diagnostics"
            for arm,first in (("stated","-1"),("posterior","2")):
                rate,=[r for r in read(peer/"rate_pairs_totals.csv") if r["profile"]==p and
                       r["shared"]=="0" and r["arm"]==arm]
                tasks,=[r for r in read(peer/"layouts_totals.csv") if r["profile"]==p and
                        r["shared"]=="0" and r["first"]==first]
                rev=res["paired"][arm+"_reversal"]
                layout=res["paired"][arm+"_all"]
                check((rev["valid"],rev["unchanged"],rev["all_correct"])==
                      tuple(int(rate[t]) for t in ("valid_pairs","same","both_correct")),"benchmark reversals")
                check((layout["unchanged"],layout["all_correct"])==
                      tuple(int(tasks[t]) for t in ("invariant","all_correct")),"benchmark presentations")
            tr,=[r for r in read(peer/"transitions_summary.csv") if r["profile"]==p and
                 r["axis"]=="row" and r["scope"]=="all"]
            z=res["paired"]["probability_order"]
            check((z["valid"],z["changed"])==(int(tr["valid"]),int(tr["switched"])),"probability lines")
        for a in schedule.ARMS:
            v,=[r for r in estimates if r["profile"]==p and r["arm"]==a]
            if not v["risk_pct"]:
                check("loss_pct" not in res["arms"][a],"incomplete")
                continue
            for k,t in (("risk_pct","loss_pct"),("check_pass_pct","check_pass_pct"),
                        ("false_pass_pct","false_pass_pct"),("conditional_pct","false_given_pass_pct")):
                check(abs(res["arms"][a][t]-float(v[k]))<1e-8,"benchmark "+k)
    print("Standalone evaluator matches 10 procedures, all arms, bounds, controls, presentation groups and reversals.")

def build(source,main,dest):
    files=contents(source)
    with tempfile.TemporaryDirectory() as d:
        for k,b in files.items():
            check(not any(s in b for s in (b'/Use'+b'rs/',b'KGAT_',b'ghp_',b'@gmail.com')),'review inputs')
            (Path(d)/k).write_bytes(b)
        validate(main,Path(d))
    dest.parent.mkdir(exist_ok=True,parents=True)
    with ZipFile(dest,"w") as z:
        for k,b in files.items():
            info=ZipInfo(k,(2026,12,22,0,0,0))
            info.external_attr=0o100644<<16
            z.writestr(info,b,compress_type=ZIP_DEFLATED,compresslevel=6)
    with ZipFile(dest) as z:
        check(z.testzip() is None and all(z.read(n)==b for n,b in files.items()),"reader")
    print("Portable benchmark",dest.stat().st_size,"bytes",sha256(dest.read_bytes()).hexdigest())

if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("receipts",type=Path)
    ap.add_argument("main",type=Path)
    ap.add_argument("dest",type=Path)
    opt=ap.parse_args()
    build(opt.receipts,opt.main,opt.dest)
