"""Rehearse a literal editor on the pinned authored JavaScript fixtures only."""
import argparse
import gzip
from pathlib import Path
import re

from .. import js_grading
from ..js_compat.reference import build_binary, verified
from ..js_grading.verify import same
from ..js_transfer.grade import Bank, seal, unseal
from ..js_transfer.plan import corpus
from ..record import check, create, digest


HERE = Path(__file__).parent
PAIR = re.compile(r":[ \t]+(true|false)(?=[ \t]*[},])")


def toggle(source):
    choices = list(PAIR.finditer(source))
    if len(choices)!=1:
        return None
    x = choices[0]
    other = "true" if x[1]=="false" else "false"
    return source[:x.start(1)]+other+source[x.end(1):]


def plan():
    manifest = {}
    for uid,case in corpus().items():
        for j,source in enumerate(case["files"]):
            other = toggle(source)
            manifest[f"{uid}/{j}"] = dict(installed=digest(source), proposed=digest(other) if other else None,
                                         reference=other==case["files"][1-j])
    a = [key for key,r in manifest.items() if r["proposed"] and not r["reference"]]
    check(len(manifest)==28 and sum(e["reference"] for e in manifest.values())==22
          and a==["C09/1"],"different Boolean edit controls")
    return manifest


def analyze(bank,probes,manifest):
    results = {}
    for uid,case in corpus().items():
        extra = probes[uid]
        inputs = [*case["examples"],dict(input=extra["input"],outputs=extra["reference"])]
        for j,source in enumerate(case["files"]):
            key = f"{uid}/{j}"
            patch = toggle(source)
            if patch is None:
                results[key] = dict(primary=j,ninth=j,declined=True)
                continue
            got = [bank(uid,patch,x["input"]) for x in inputs]
            check(len(got)==9,"eight plus one")
            matches = [[r["status"]=="ok" and same(r["output"],item["outputs"][s])
                        for r,item in zip(got,inputs,strict=True)] for s in (0,1)]
            def outcome(n):
                target = [s for s,v in enumerate(matches) if all(v[:n])]
                check(len(target)<=1,"two targets")
                return target[0] if target else None
            a,b = outcome(8),outcome(9)
            if manifest[key]["reference"]:
                check(a==b==1-j,"authored switch failed")
            results[key] = dict(primary=a,ninth=b,declined=False)
    check(set(bank.entries)==bank.used and len(bank.used)==207,"all edited modules")
    return results


def run(build=None):
    target = HERE/"controls.json.gz"
    manifest = plan()
    probes = verified()
    protocol = digest((HERE/"PROTOCOL.md").read_bytes())
    if build is not None:
        check(not target.exists(),"refusing to replace existing control grades")
        binary = build_binary(build)
        bank = Bank(binary,build_dir=build)
        labels = analyze(bank,probes,manifest)
        create(target, gzip.compress(seal(dict(protocol=protocol,runner=bank.runner,binary=binary,
              manifest=manifest,entries=bank.entries,results=labels)), mtime=0))
    data = unseal(gzip.decompress(target.read_bytes()))
    bank = Bank(data["binary"],entries=data["entries"])
    check(bank.runner==data["runner"]==js_grading.runner_digest() and data["protocol"]==protocol
          and data["manifest"]==manifest, "control provenance")
    check(data["results"]==analyze(bank,probes,manifest),"control outcomes")
    return data


if __name__=="__main__":
    p = argparse.ArgumentParser()
    flag = p.add_mutually_exclusive_group()
    flag.add_argument("--design",action="store_true")
    flag.add_argument("--execute-in",type=Path)
    opts = p.parse_args()
    if opts.design:
        m = plan()
        print(len(m),"directions,",sum(bool(r["proposed"]) for r in m.values()),"proposals")
    else:
        d = run(opts.execute_in)
        print(len(d["entries"]),"executions",d["results"]["C09/1"])
