"""Offline reviewer entry point. Does not execute candidate files, launch a service or call a model."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from .audit import HERE, PANELS, read, require
from .tables import NAMES, generate


def inputs():
    paths=set(map(Path,read(HERE/"earlier.json")["inputs"]))
    for suffix in PANELS.values():
        directory=Path("analysis/runner_history"+suffix)
        paths.update(directory/k for k in ("plan.json","responses.jsonl","freeze.json","protocol.md"))
    paths.add(Path("experiments/runner_history_tasks.py"))
    return paths


def check_manifest(root):
    manifest=root/"SHA256SUMS"
    if not manifest.exists():
        require((root/"paper/c5/verify_feedback.py").exists(),"missing archive manifest")
        return
    expected={}
    for line in manifest.read_text().splitlines():
        h,k=line.split("  ",1)
        require(k not in expected and not Path(k).is_absolute() and ".." not in Path(k).parts,"invalid path")
        expected[k]=h
    files={p.relative_to(root).as_posix():p for p in root.rglob("*") if p.is_file() and p!=manifest and "__pycache__" not in p.parts}
    require(set(files)==set(expected),"archive file set")
    for k,p in files.items():
        require(not p.is_symlink() and sha256(p.read_bytes()).hexdigest()==expected[k],k)
    print("Verified",len(files),"archive hashes")


def check_counts(a,s):
    require(a["v1"]["planned"]==2592 and a["v1"]["statuses"]["ok"]==1919,"screen coverage")
    require(a["v2"]["planned"]==s["provenance"]["decisions"]==3072,"denominator")
    for label,key in zip(NAMES,["gpt-6-luna low","gpt-6-luna high","gpt-6.2-sol low","gpt-6.2-sol high"]):
        group=a["v2"]["configs"][key]
        require(group["n"]==768 and group["groups"]==128,"setting count")
        require(group["delta_pp"]==s["planned"]["contrasts"][label]["D_pp"],"contrast")
        for cell,counts in group["cells"].items():
            k=cell.replace("unrelated","other").replace("relevant","current")
            obs=s["outcomes"]["overall"][label][k]
            require(counts["n"]==obs["n"]==128,"cell denominator")
            require((counts["follow"],counts["keep"],counts["preserved"],counts["repaired"])==
                    (obs["follow"],obs["keep"],obs["preservation"][0],obs["repair"][0]),"cell disagreement")


def command(where,*args):
    subprocess.run([sys.executable,"-B","-S",*args],cwd=where,check=True,
                   env={"LC_ALL":"C","PYTHONUTF8":"1","PYTHONNOUSERSITE":"1"})


def run(full=False):
    root=HERE.parents[1]
    check_manifest(root)
    for src in HERE.glob("*.src"):
        require(generate(src)==src.with_suffix(".md").read_text(),f"outdated {src.stem}")
    with tempfile.TemporaryDirectory() as tmp:
        stage=Path(tmp)
        base=stage/"paper/astra"
        paths=inputs()|{p.relative_to(root) for p in HERE.rglob("*") if p.is_file() and
              p.suffix in {".py",".json",".jsonl",".md",".html",".csv"} and
              not {"review","communication","talk","history","dist"}.intersection(p.relative_to(HERE).parts)}
        for rel in paths:
            (stage/rel).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(root/rel,stage/rel)
        command(stage,"-m","paper.astra.behavior")
        command(stage,"-m","paper.astra.sensitivity")
        for script in ("stat","audit","earlier"):
            command(stage,f"paper/astra/{script}.py")
        command(stage,"-m","paper.astra.lab.score")
        for out in ("stat.json","audit.json","earlier.json","sensitivity.json","lab/results.json"):
            require(read(base/out)==read(HERE/out),"recount mismatch "+out)
        check_counts(read(base/"audit.json"),read(base/"stat.json"))
        command(stage,"paper/astra/demo/build.py","--check")
        if full:
            for name in ("design/policy","design/power","corpus/registry","corpus/authority"):
                command(stage,"paper/astra/"+name+".py","--check")
            command(stage,"-m","paper.astra.lab.factorial","--check")
            command(stage,"-m","paper.astra.lab.conflicts","--check")
            command(stage,"-m","unittest","paper.astra.lab.test_factorial","paper.astra.test_replay","paper.astra.corpus.test_controls")
    print("Reproduced V2, V1, Astra, migration, earlier series, pilot receipts and manuscript tables.")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--full",action="store_true")
    run(parser.parse_args().full)
