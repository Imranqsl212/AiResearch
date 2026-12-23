"""Rebuild the five earlier manuscript tables directly from S4 and S5."""
from __future__ import annotations
import argparse
import csv
import io
from pathlib import Path
from zipfile import ZipFile
from .report import table


def rows(z,name):
    return list(csv.DictReader(io.StringIO(z.read(name+".csv").decode("utf8"))))


def stage(name,data):
    return [name, len({r["group"] for r in data}),
            *(f'{sum(int(r[col]) for r in data):,}' for col in ("assigned","received","missing"))]


def coverage(data):
    stages=[[] for _ in range(4)]
    for r in data:
        key=r["group"]
        j=(0 if key=="original" else 2 if key.startswith("prior-") else
           3 if key.startswith("length-") else 1)
        stages[j].append(r)
        if (int(r["received"])+int(r["missing"])!=int(r["assigned"]) or
                sum(int(r[k]) for k in ("valid","length","other_invalid"))!=int(r["received"])):
            raise ValueError("batch counts")
    names=("Initial study","Original tasks and new panels","Information displays","Format and length")
    return table(["Stage","Batches","Assigned","Received","Missing"],
                 [stage(n,d) for n,d in zip(names,stages,strict=True)]+[stage("Total",data)])


def original(data):
    names={"s":"SmolLM2 360M","g":"Granite 4.0 350M","q":"Qwen2.5-Coder 1.5B"}
    out=[]
    for r in data:
        if r["id"] in names:
            gap=int(r["keep"])+int(r["change"])-int(r["inference"])
            passed=min(int(r["keep"]),int(r["change"]))>=90 and gap>=48 and int(r["inference_same"])>=90
            if r["criteria"]!=str(passed) or gap!=int(r["gap"]):
                raise ValueError("original criteria")
            out.append([names[r["id"]],r["keep"],r["change"],r["inference"],f"{100*gap/240:.1f}",
                        r["inference_same"],"Yes" if passed else "No"])
    labels=["Profile","Retain","Change","Inferred","Gap (pp)","Same letter","Met"]
    return table(labels,out).replace("| ---: |\n","| --- |\n",1)


def strong_weak(data):
    index={(r["id"],r["form"],r["high_out_of_ten"]):r for r in data}
    out=[]
    for k,name in (("a7","Instruct"),("c7","Coder")):
        for mode,display in (("cards","Cards"),("numbers","Numerical"),("posterior","Posterior")):
            pair=[index[k,mode,rate] for rate in ("9","6")]
            if any((r["n"],r["block_n"],r["missing"])!=("960","240","0") for r in pair):
                raise ValueError("strength denominators")
            out.append([name,display,*(r[x] for r in pair for x in ("correct","block_correct"))])
    return table(["Profile","Display","Strong decisions","Strong blocks","Weak decisions","Weak blocks"],
                 out).replace("| --- | ---: |","| --- | --- |",1)


def formats(data,profiles):
    include={p["id"] for p in profiles if int(p["format_triplets"])==1920}
    if len(include)!=13:
        raise ValueError("complete format profiles")
    out=[]
    for arm,name,cap in (("baseline24","Original JSON",24),("long128","Original JSON",128),
                         ("json32","One-line JSON",32),("bare32","Bare letter",32)):
        records=[r for r in data if r["arm"]==arm and r["form"]=="all" and r["id"] in include]
        def total(col,rule):
            rows=[r for r in records if r["contract"]==rule]
            if (len(rows)!=13 or {r["id"] for r in rows}!=include or
                    any(int(r["n"])!=1920 or int(r["missing"]) for r in rows)):
                raise ValueError("format denominator")
            return f'{sum(int(r[col]) for r in rows):,}'
        out.append([name,cap,*(total(k,"strict") for k in ("length","valid","correct")),
                    total("correct","either")])
    return table(["Instruction","Limit","Length stops","Valid","Correct","Either correct"],out)


def pilot(data):
    names={"flask":"Flask","httpx":"HTTPX","litestar":"Litestar","respx":"RESPX",
           "sanic":"Sanic","starlette":"Starlette","tornado":"Tornado"}
    eligible={r["repo"].split("/")[1]:r for r in data if r["eligible"]=="True"}
    if set(eligible)!=set(names):
        raise ValueError("pilot repositories")
    keys=("n","L_errors","C_errors","adaptive_errors")
    out=[[names[k],*(int(eligible[k][x]) for x in keys)] for k in names]
    out.append(["Total",*(sum(row[j] for row in out) for j in range(1,5))])
    return table(["Project","Fixtures","Legacy","Compact","Selected"],out)


def rebuild(s4,s5):
    with ZipFile(s4) as a, ZipFile(s5) as b:
        return (coverage(rows(a,"coverage")),original(rows(a,"release")),
                strong_weak(rows(a,"strength")),formats(rows(a,"format"),rows(a,"profiles")),
                pilot(rows(b,"S5/Statistics/external/A_projects")))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("s4",type=Path)
    p.add_argument("s5",type=Path)
    args=p.parse_args()
    print("\n\n".join(rebuild(args.s4,args.s5)))
