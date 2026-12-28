"""Run fixed SYNTHETIC DATA fixtures in fresh, locally restricted processes.

No live acquisition, user fixture, model, candidate or test path is accepted.
Use an existing, dedicated dependency directory. No installer runs here.
"""
import argparse
from collections import Counter
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import cases as c
from evidence import need,wire
sys.path.pop(0)

DEPENDENCIES="4ef61880eab3890cff85e0bc543d9f45ee28c9a57982712f4d3d50298a0c6796"
VERSIONS={"pytest":"9.2.0","packaging":"26.4","pluggy":"1.7.0","iniconfig":"2.3.1","pygments":"2.21.1"}
SNAPSHOT="bc5def8d381abefda808adefd4f73fba684e900b2deca9ff307e4dbc52569b0c"
POLICY="""(version 1)
(allow default)
(deny network*)
(deny file-read* (subpath (param "REPO")) (subpath (param "PERSONAL")))
(deny file-write* (require-all (require-not (subpath (param "OUT")))
                              (require-not (literal "/dev/null"))))
"""


def stage(directory, scratch):
    roots=set(VERSIONS)|{"py.py","_pytest"}|{n+"-"+v+".dist-info" for n,v in VERSIONS.items()}
    names={f.name for f in directory.iterdir()}
    need(roots<=names and names<=roots|{".lock","bin"},"use only the dedicated dependency directory")
    files=[]
    left=6651539
    for f in directory.rglob("*"):
        need(not f.is_symlink(),"link in dependency directory")
        if not f.is_file() or not (f.suffix==".py" or f.name in ("entry_points.txt","METADATA","WHEEL")):
            continue
        left-=f.stat().st_size
        need(left>=0 and len(files)<476,"dependency size")
        rel=str(f.relative_to(directory))
        dest=scratch/"deps"/rel
        dest.parent.mkdir(parents=True,exist_ok=True)
        with dest.open("xb") as output:
            output.write(f.read_bytes())
        files.append((rel,c.digest(dest.read_bytes())))
    need(left==0 and len(files)==476 and c.digest(wire(sorted(files)))==DEPENDENCIES,"dependency snapshot")
    for name in ("worker.py","cases.py","evidence.py"):
        shutil.copyfile(HERE/name,scratch/name)
    shutil.copyfile(HERE.parent/"v2"/"oracles.py",scratch/"oracles.py")
    need(c.digest((scratch/"oracles.py").read_bytes())==c.SELECTOR,"selector changed")


def selector():
    source=HERE.parent/"v2"/"oracles.py"
    need(c.digest(source.read_bytes())==c.SELECTOR,"selector identity")
    spec=importlib.util.spec_from_file_location("lab_selector",source)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def invoke(base,name,which,fault="none"):
    with TemporaryDirectory(dir=base,prefix="fixture-") as w:
        env=dict(HOME=w,TMPDIR=w,LC_ALL="C",LANG="C",TZ="UTC",PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
                 PYTHONDONTWRITEBYTECODE="1",PATH="/usr/bin:/bin",OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
        args=["/usr/bin/sandbox-exec","-D","REPO="+str(HERE.parents[1]),
              "-D","PERSONAL="+str(Path.home().resolve()),"-D","OUT="+w,"-p",POLICY,
              sys.executable,"-ISB",str(base/"worker.py"),name,which,fault]
        p=subprocess.run(args,cwd=w,env=env,stdin=subprocess.DEVNULL,capture_output=True,timeout=20)
        if p.returncode or p.stderr or len(p.stdout)>32768:
            raise ValueError(f"{name}/{which}/{fault}: {p.returncode} {p.stderr[-2400:].decode(errors='replace')}")
        data=json.loads(p.stdout)
        need(wire(data)+b"\n"==p.stdout and data["domain"]==c.DOMAIN,"single synthetic receipt")
        return data


def reconcile(selector, name, runs, *, sample=None):
    if sample is None:
        sample=c.CASES[name]
    locked=sample.locked(selector)
    need(len(runs)==4 and locked["row"]==sample.index,"schedule or static node")
    projected=[]
    for which,entry in zip(selector.ORDER,runs,strict=True):
        need(entry["domain"]==c.DOMAIN,"wrong domain")
        status=entry["status"]
        need(status==sample.expected[which=="merged"],"unexpected terminal")
        need(entry["chosen"] in entry["items"],"selected node")
        if sample.index is not None:
            need(entry["chosen"]==entry["items"][sample.index],"expected synthetic index")
        if status in selector.ORIGIN:
            need(entry["observation"]["domain"]==c.DOMAIN and type(entry["hits"]) is int
                 and entry["hits"]==1 and entry["proof"]["observation_sha256"]==
                 c.digest(wire(entry["observation"])),"synthetic observation")
        else:
            need(entry["proof"] is entry["observation"] is None,"proof on unresolved")
        projected.append((which,status,entry["proof"]))
    result=selector.reduce_test(locked,projected)
    expected={"assertion":1,"exception":1,"pass":0,"uncertain":None,"resource":None}
    need(result["outcomes"]==tuple(expected[x] for x in sample.expected),"different verdicts")
    return result


def check_receipts(bundle):
    runs,controls=bundle["runs"],bundle["controls"]
    need(set(runs)==set(c.CASES) and set(controls)==set(c.CONTROLS),"incomplete rehearsal")
    data=[entry for pair in runs.values() for entry in pair["runs"]]
    need(len(data)==48 and sum(r["exit"]==0 and r["proof"] is None for r in data)==4,
         "silent evidence losses")
    need(sum(r["exit"]==1 and r["proof"] is None for r in data)==4,"unattributable failures")
    need(controls["entry_type"]["hits"]==1 and controls["collected_type"]["hits"]==0 and
         controls["teardown"]["hits"]==1 and controls["skip"]["hits"]==0,"phase accounting")
    a,b=runs["mutating"]["runs"][:2]
    need(a["status"]==b["status"]=="pass" and a["observation"]["result"]==b["observation"]["result"]
         and a["observation"]["argument_after"]!=b["observation"]["argument_after"],"poststate")
    need(c.digest(wire(bundle))==SNAPSHOT,"synthetic receipts changed")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deps",required=True,type=Path)
    parser.add_argument("--json",action="store_true",help="print the synthetic receipts on stdout")
    args=parser.parse_args()
    need(sys.platform=="darwin" and sys.version_info[:3]==(3,11,18) and
         sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"use CPython 3.11.18 -ISB on macOS")
    need(os.geteuid()!=0 and Path("/usr/bin/sandbox-exec").is_file(),"unprivileged sandbox required")
    source=args.deps.resolve(strict=True)
    need(source.is_dir() and not source.is_relative_to(HERE.parents[1]),"separate dependency folder")
    o=selector()
    results,controls={},{}
    with TemporaryDirectory(prefix="a-kg-fabricated-") as tmp:
        base=Path(tmp).resolve()
        need(not base.is_relative_to(source),"cannot nest in input")
        stage(source,base)
        for name in c.CASES:
            runs=[invoke(base,name,file) for file in o.ORDER]
            verdicts=reconcile(o,name,runs)
            need(runs[0]==runs[3] and runs[1]==runs[2], "unstable synthetic repeats")
            results[name]=dict(runs=runs,verdicts=verdicts)
        for fault,reason in c.CONTROLS.items():
            entry=invoke(base,"equal_types","merged",fault)
            need(entry["reason"]==reason and entry["proof"] is None and entry["status"] in o.UNKNOWN,
                 f"accepted or misidentified {fault}: {entry}")
            controls[fault]=entry
    counts=Counter(record["status"] for run in results.values() for record in run["runs"])
    bundle=dict(domain=c.DOMAIN,selector_sha256=c.SELECTOR,dependencies_sha256=DEPENDENCIES,
                runs=results,controls=controls,statuses=counts,order=o.ORDER)
    check_receipts(bundle)
    if args.json:
        print(wire(bundle).decode())
    else:
        print(c.DOMAIN,len(results),"four-position fixtures",len(controls),"unscored controls")
        print(dict(counts))
        print(c.digest(wire(bundle)), "synthetic receipt digest")
        print("No study inputs. Local macOS development check only.")


if __name__=="__main__":
    main()
