"""SYNTHETIC DATA. Two-file, four-run observation audit. Local fixtures only."""
import argparse
from collections import Counter
import os
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import cases as c
from evidence import need, tagged, wire
from mutable_state import readout, replay
import run as base
from state_cases import CASES
sys.path.pop(0)


# Direct, independently specified values after one caller operation.
EXPECTED = {
    "return_input":([1,37],[1]), "nested":([37],[]), "through_tuple":([37],[]),
    "two_outputs":([37],[]), "two_inputs":([37],[]), "dict":({"probe":37},{}),
    "replace":([37],[]), "pop_and_change":([1],[]), "pop_and_return":([37],[]),
    "new_allocation":([1],[1]), "same_links":([37],[37]), "value":([1],[2]),
}
SNAPSHOT="3ac4adddd7eebe7c6c7a183a5ce3082d5ff33260dcac1f08ddc3a25904108ebc"


def check_readout(name, which, entry):
    lab=entry["lab"]
    old,x,y=replay(lab["graph"])
    need(entry["observation"]==dict(domain=c.DOMAIN,result=["return",tagged(y)],
                                    argument_after=tagged(x)), "typed projection")
    observed=readout(CASES[name].probe,old,x,y)
    want=tagged(EXPECTED[name][which=="merged"])
    need(observed==lab["caller"]==want, "direct, reconstructed and expected readouts")


def extended(o, locked, runs, view):
    need(view in ("after","retained"),"unknown synthetic view")
    projections=[]
    for file,record in zip(o.ORDER,runs,strict=True):
        payload=dict(domain=c.DOMAIN, value=record["observation"],
                     after=record["lab"]["graph"]["after"])
        if view=="retained":
            payload["all"]=record["lab"]["graph"]
        proof=record["proof"]|dict(observation_sha256=c.digest(wire(payload)))
        projections.append((file,record["status"],proof))
    return o.reduce_test(locked,projections)


def assess(o, name, runs):
    scene=CASES[name]
    decisions={"typed":base.reconcile(o,name,runs,sample=scene.pair)}
    need(runs[0]==runs[3] and runs[1]==runs[2],"unstable repeats")
    for file,row in zip(o.ORDER,runs,strict=True):
        check_readout(name,file,row)
    locked=scene.pair.locked(o)
    for view in ("after","retained"):
        decisions[view]=extended(o,locked,runs,view)
    primary=decisions["typed"]["outcomes"]
    need(primary[0]==primary[1] and None not in primary,"same file verdicts")
    need(all(r["outcomes"]==primary and not any(r["reasons"]) for r in decisions.values()),
         "changed verdicts")
    split=[]
    for key,row in decisions.items():
        a,b=row["traces"]
        need(a and b,"unverified synthetic traces")
        if a!=b:
            split.append(key)
    expected=["typed","after","retained","same"]
    need(split==expected[expected.index(scene.difference):-1],"observation comparison")
    need((runs[0]["lab"]["caller"]!=runs[1]["lab"]["caller"])==bool(split),"caller comparison")
    return dict(runs=runs, decisions=decisions, distinct=split)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--deps",type=Path,required=True)
    p.add_argument("--json",action="store_true")
    args=p.parse_args()
    need(sys.platform=="darwin" and sys.version_info[:3]==(3,11,18) and
         sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use CPython 3.11.18 -ISB on macOS")
    need(os.geteuid()!=0 and Path("/usr/bin/sandbox-exec").is_file(),"unprivileged sandbox required")
    source=args.deps.resolve(strict=True)
    need(source.is_dir() and not source.is_relative_to(HERE.parents[1]),"separate dependency folder")
    need(set(EXPECTED)==set(CASES),"missing direct reads")
    o=base.selector()
    results={}
    with TemporaryDirectory(prefix="synthetic-caller-") as tmp:
        scratch=Path(tmp).resolve()
        need(not scratch.is_relative_to(source),"cannot nest in input")
        base.stage(source,scratch)
        for module in ("mutable_state.py","state_cases.py"):
            shutil.copyfile(HERE/module,scratch/module)
        for name in CASES:
            runs=[base.invoke(scratch,"state-"+name,file) for file in o.ORDER]
            results[name]=assess(o,name,runs)
    bundle=dict(domain=c.DOMAIN,selector_sha256=c.SELECTOR,dependencies_sha256=base.DEPENDENCIES,
                cases=results,order=o.ORDER)
    need(c.digest(wire(bundle))==SNAPSHOT,"mutable-state synthetic receipts changed")
    if args.json:
        print(wire(bundle).decode())
    else:
        print(c.DOMAIN,"file pairs",len(results))
        print("Status",dict(Counter(r["status"] for e in results.values() for r in e["runs"])))
        print("Distinct",dict(Counter(k for e in results.values() for k in e["distinct"])))
        print(c.digest(wire(bundle)),"synthetic receipt digest")
        print("No project inputs or measurements. The caller runs after pytest.")


if __name__=="__main__":
    main()
