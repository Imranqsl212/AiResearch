"""Build the small grade-only replication. Requires a complete pilot and recount."""
import argparse
import gzip
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile,ZipInfo,ZIP_STORED

from ..record import ROOT,check,create
from . import reader as r

HERE = Path(__file__).resolve().parent
FILE = ROOT/"output/replication/table.zip"
PROFILES = {"t":"Qwen3","g":"Granite"}
NAMES = {v:k for k,v in PROFILES.items()}


def cells(items):
    def encode(n):
        if n is None:
            return ""
        check(type(n) is int,"invalid encoding")
        return str(n)
    rows = []
    for item in items:
        model = PROFILES[item["profile"]]
        s = item["start"]
        data = [model,item["uid"],item["mode"].title(),str(s),str(item["producer"]),
                item["view"].title(),encode(item["n"]),encode(item["confirmation"]),
                item["kind"],encode(item["joint"]),item["trial_id"]]
        check(item["valid"]==(item["kind"] not in ("invalid","rejected")),"receipt validity")
        check(item["guarded_joint"]==(item["joint"] if item["valid"] else s),"guard")
        w,f = r.masses(data,False)[5:7]
        check(item["goal_tenths"][s]==w and item["goal_tenths"][1-s]==f,"goal weights")
        rows.append(data)
    return r.write_csv([r.HEAD,*sorted(rows)])


def match(rows,records):
    # Compare integer numerator masses and all classifications before comparing percentages.
    for strict,key in ((False,"guarded"),(True,"strict")):
        summary,delta = r.summarize(rows,strict)
        for j in summary[1:]:
            m,a,v,t,invalid,ins,alt,none,follow,w,f,kept,repaired = j[:13]
            target = records[NAMES[m]]["interfaces"][a.lower()][key][v.lower()]
            wanted = [t,t-invalid,ins,t-none,follow,w,f,kept,repaired]
            fields = "rows valid retained identified follow working_mass faulty_mass kept_mass repaired_mass".split()
            check([target[k] for k in fields]==wanted,"different tallies "+m+a+v)
        if strict:
            continue
        for m,u,*vals in delta[1:]:
            arm = records[NAMES[m]]["interfaces"]["edit"]
            if u=="All":
                level = arm["guarded"]
                change = arm["raw_minus_masked"]
            else:
                level = arm["by_project"][u]
                change = arm["sensitivity"]["per_project"][u]
            expected = [f"{100*v[k]:.1f}" for v in (level["masked"],level["raw"],change)
                        for k in ("preservation","repair")]
            check(vals==expected,"different project values "+u+m)


def pack(grades):
    rows = r.load(grades)
    a,b = r.summarize(rows,False)
    inputs = {"__main__.py":Path(r.__file__).read_bytes(),"README.md":(HERE/"READ.md").read_bytes(),
              "grades.csv":grades,"reference.csv":r.write_csv(a),"changes.csv":r.write_csv(b)}
    inputs["SHA256SUMS"] = r.manifest(inputs)
    check(r.verify(inputs)==rows,"grade ZIP")
    output = BytesIO()
    with ZipFile(output,"w") as archive:
        for path,data in sorted(inputs.items()):
            z = ZipInfo(path,(2026,12,16,0,0,0))
            z.create_system = 3
            z.external_attr = 0o100644<<16
            archive.writestr(z,data,compress_type=ZIP_STORED)
    return output.getvalue()


def build():
    ledger = ROOT/"recount_transfer/ledger.jsonl.gz"
    grades = cells(map(json.loads,gzip.decompress(ledger.read_bytes()).splitlines()))
    match(r.load(grades),json.loads((ROOT/"transfer/results.json").read_bytes())["by_profile"])
    return pack(grades)


def exercise(raw):
    with TemporaryDirectory() as d:
        folder = Path(d)
        path = folder/"table.zip"
        path.write_bytes(raw)
        with ZipFile(path) as z:
            check(sorted(z.namelist())==sorted([*r.FILES,"SHA256SUMS"]) and z.testzip() is None,"members")
            z.extractall(folder)
        def run(name):
            return subprocess.check_output([sys.executable,"-I","-B","-S",name,"--all","--projects"],
                                           cwd=folder,timeout=30)
        a = run("table.zip")
        check(a==run("__main__.py") and b"4,320" in a,"archive differs from extraction")


def emit(write=False, output=None):
    raw = build()
    exercise(raw)
    if FILE.exists():
        check(FILE.read_bytes()==raw,"different minimal archive")
    target = output if output is not None else FILE
    if write or output is not None:
        target.parent.mkdir(parents=True,exist_ok=True)
        create(target,raw)
        check(target.read_bytes()==raw,"different archive after write")
    print(target.name,len(raw),sha256(raw).hexdigest())


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    location = p.add_mutually_exclusive_group()
    location.add_argument("--write",action="store_true",help="Create the release archive in the checkout")
    location.add_argument("--output",type=Path,help="Create a new archive at a separate path")
    args = p.parse_args()
    emit(args.write,args.output)
