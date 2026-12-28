"""Run the public reanalysis with CPython 3.11, serially and offline.

This entry point never requests a model, executes downloaded package code, uses
an API or refreshes a public receipt. The rebuild path copies allowlisted inputs
into a clean temporary tree. It never regenerates tables in the source checkout.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
import os
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from records import HERE, ROOT, decode, file_hash, require

SUB = HERE.relative_to(ROOT)

# A generated file must be recreated without using a preexisting copy. Order
# these stages by data dependencies. Public receipts are always inputs.
STAGES = (
    "inventory", "recount", "mechanism", "design_scenarios", "token_lengths", "repeat_effects", "sequence", "loader",
    "loader_endpoint", "forward", "transitions", "input_mix", "context_audit", "exposure",
    "casebook", "factorial", "check_design", "upstream", "assertions", "cap", "consumers",
    "display_order", "observers", "conventions", "review_budget", "response_maps",
    "coordinate_audit", "history", "chronology",
    "selection", "file_effects", "locations", "sample_audit", "source_replay", "applications", "body_contracts",
    "plotdata", "bibliography", "registry",
    "protocol_audit", "dispatch", "claims", "statements", "print_map", "doc_links", "supplement_tables",
)
INPUT_CHECKS = (("check_mechanism",),("application_replay",),("application_replay","--public"),("references_check",),("link_followup",),("trace_value",),
                ("model_metadata",),("gguf_read",),("check_display",),("check_observers",),
                ("check_conventions",),("check_bodies",),("check_budget",),("check_endpoint",))


def call(command, cwd, verbose=False):
    env = {k:os.environ[k] for k in ("PATH","TMPDIR","TEMP","TMP","SYSTEMROOT") if k in os.environ}
    env.update(LC_ALL="C",LANG="C",LC_CTYPE="C",PYTHONUTF8="1",PYTHONDONTWRITEBYTECODE="1")
    result = subprocess.run(command,cwd=cwd,env=env,timeout=2400,capture_output=True,
                            stdin=subprocess.DEVNULL,encoding="utf8",errors="replace")
    output = result.stdout + result.stderr
    if verbose or result.returncode:
        print(output.rstrip(),flush=True)
    require(not result.returncode, "stage failed "+" ".join(map(str,command)))
    return output


def python(root, name, *args, verbose=False):
    return call([sys.executable,"-ISB",str(SUB/(name+".py")),*args],root,verbose)


def generated(name):
    p = Path(name)
    return (p.is_relative_to("results") or (p.is_relative_to("figures") and p.suffix==".csv")
            or name in {"references.bib","RELATED_WORK.md","review/data_manifest.csv",
                         "output/review/Decisions.html"})


def run_stages(root,write,verbose):
    for stage in STAGES:
        print(("Build" if write else "Check"),stage,flush=True)
        python(root,stage,*(["--write"] if write else []),verbose=verbose)


def rebuild(verbose,viewer):
    from bundle import catalog, checked_path
    from reviewer import PAGE
    with TemporaryDirectory(prefix="xq6eu-derive-") as tmp:
        target=Path(tmp)
        require(shutil.disk_usage(target).free>=2**30,"less than one GiB of scratch space")
        expected={}
        for name,digest in catalog().items():
            src=checked_path(ROOT,name)
            p=Path(name)
            if p.is_relative_to(SUB) and generated(p.relative_to(SUB).as_posix()):
                expected[name]=digest
                continue
            dest=target/name
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(src,dest)
        require(expected and not (target/SUB/"results").exists(), "nonempty rebuild target")
        run_stages(target,True,verbose)
        python(target,"doc_links",verbose=True)
        for name,digest in expected.items():
            require(file_hash(target/name)==digest, "rebuilt file differs "+name)
        result_folder=target/SUB/"results"
        new={q.relative_to(target).as_posix() for q in result_folder.rglob("*") if q.is_file()}
        require(new=={p for p in expected if Path(p).is_relative_to(SUB/"results")}, "result inventory")
        print("Compared",len(expected),"files generated from missing outputs.",flush=True)
        python(target,"reviewer","--write",verbose=verbose)
        other=target/PAGE.relative_to(ROOT)
        if PAGE.exists():
            require(file_hash(other)==file_hash(PAGE), "stale supplied HTML")
        if viewer:
            node(target,other)
        print("Rebuilt the HTML from archived responses.",flush=True)


def node(root,filename):
    binary=shutil.which("node")
    require(binary is not None, "Node.js required with --viewer")
    print(call([binary,str(SUB/"reader/test_decisions.cjs"),str(filename)],root).strip(),flush=True)


def bridge(path):
    """Check that all requests can be reached by a unique external lookup."""
    seen=set()
    positions=set()
    counts={}
    with path.open(encoding="utf8",newline="") as f:
        for row in csv.DictReader(f):
            k=(row["mode"],row["profile"])
            identity=k+(row["uid"],)
            place=k+(int(row["sequence"]),)
            require(identity not in seen and place not in positions,"duplicate bridge entry")
            require(row["state"] in ("valid","invalid") and row["start"] and row["terminal"],
                    "non-terminal row in released data")
            require((row["state"]=="valid")==(row["choice"] in ("0","1")),"response classification")
            seen.add(identity)
            positions.add(place)
            counts[k]=counts.get(k,0)+1
    require(sum(counts.values())==14534 and len(counts)==13, "event lanes")
    for k,size in counts.items():
        require(all(k+(i,) in positions for i in range(1,size+1)),"event gap")
    print("Verified",len(seen),"unique (mode, profile, UID) links on",len(counts),"lanes.",flush=True)


def headline():
    r=decode((HERE/"results/summary.json").read_bytes())
    h=r["primary"]
    print("Main hidden minus stated:",h["delta_pp"],"pp, 95% interval",h["low_pp"],h["high_pp"])
    print("Wins, losses, ties:",h["wins"],h["losses"],h["ties"])
    print("H1 lacks support in the implemented panel. The unadjusted Rnj arm remains unknown.")
    print("No inference calls or new external measurements.")


def run(args):
    from bundle import check
    from reviewer import PAGE
    require(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,11), "use CPython 3.11")
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
            "start with python3.11 -ISB")
    require(not (args.portable and args.deep), "--deep requires the complete checkout")
    require(not (args.portable and args.author_records), "author evidence requires complete checkout")
    print("Verification on",sys.version.split()[0],"portable" if args.portable else "checkout",flush=True)
    check(portable=args.portable)
    if args.rebuild:
        from statements import check_register
        check_register()
        print("Statement sources and literal index agree before rebuild.",flush=True)
    opt=["--portable"] if args.portable else []
    if args.author_records:
        opt.extend(["--author-records",str(args.author_records.resolve())])
    python(ROOT,"provenance",*opt,verbose=True)
    if args.author_records:
        python(ROOT,"history","--author-continuation",str(args.author_records.resolve()/"continuation"),verbose=args.verbose)
        python(ROOT,"chronology","--git",verbose=True)
        python(ROOT,"dispatch","--author-records",str(args.author_records.resolve()),verbose=True)
    if args.rebuild:
        rebuild(args.verbose,args.viewer)
    else:
        run_stages(ROOT,False,args.verbose)
        if PAGE.exists():
            python(ROOT,"reviewer",verbose=args.verbose)
        if args.viewer:
            if PAGE.exists():
                node(ROOT,PAGE)
            else:
                with TemporaryDirectory(prefix="xq6eu-reader-") as w:
                    path=Path(w)/"Decisions.html"
                    python(ROOT,"reviewer","--write","--file",str(path),verbose=args.verbose)
                    node(ROOT,path)
    for name,*flags in INPUT_CHECKS:
        print("Evidence",name,*flags,flush=True)
        python(ROOT,name,*flags,verbose=(args.verbose or name=="references_check"))
    print("Unit and integration tests",flush=True)
    call([sys.executable,"-ISB","-m","unittest","discover","-s",str(SUB),"-p","test_*.py","-q"],ROOT,True)
    if args.ledger:
        with TemporaryDirectory(prefix="xq6eu-map-") as w:
            path=Path(w)/"decisions.csv"
            python(ROOT,"recount","--ledger",str(path),verbose=args.verbose)
            bridge(path)
    if args.deep:
        python(ROOT,"file_effects","--exhaustive",verbose=True)
    if args.original or args.deep:
        flags=["--deep"] if args.deep else []
        if args.viewer:
            flags.append("--viewer")
        print("Archive replays in separate temporary trees",flush=True)
        output=python(ROOT,"replicate",*flags,verbose=args.verbose)
        for number in (5,6,8,9):
            require(f"Verified S{number} in a clean extraction." in output,"archive replay "+str(number))
        print("Verified original S5, S6, S8 and S9 software.",flush=True)
    check(portable=args.portable)
    headline()


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--portable",action="store_true",help="extracted review ZIP with START_HERE.md and SHA256SUMS")
    ap.add_argument("--original",action="store_true",help="also run the original public archive software")
    ap.add_argument("--deep",action="store_true",help="also check the larger S1 to S4 inputs in the full checkout")
    ap.add_argument("--viewer",action="store_true",help="Node.js checks of HTML and matched choices")
    ap.add_argument("--ledger",action="store_true",help="also export and verify every record in a temporary CSV")
    ap.add_argument("--rebuild",action="store_true",help="regenerate outputs in a clean tree, then compare hashes")
    ap.add_argument("--author-records",type=Path,help="compare local originals, never included in the ZIP")
    ap.add_argument("--verbose",action="store_true")
    run(ap.parse_args())
