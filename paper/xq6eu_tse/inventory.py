"""Public sources used in this review, including the four ZIP files nested in S8."""
from __future__ import annotations

import argparse
import io
from pathlib import Path, PurePosixPath
import subprocess
import sys
from zipfile import ZipFile

if __name__ == "__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from context_audit import EARLIER
from history import ARCHIVES, checked_archive
from records import HEAD, HERE, OUT, PANEL, ROOT, SRC, decode, file_hash, pin, render, require, sha, tabulate

PUBLIC = (5,6,8,9)
DATA = HERE/"review/data_manifest.csv"
MANIFESTS = {5:"S5/SHA256SUMS",6:"SHA256SUMS",8:"SHA256SUMS.txt",9:"SHA256SUMS"}
CALLER = "paper/caller_study/"
REV = CALLER+"revision/"

# All external source mirrors must be both listed here and matched byte-for-byte
# with public archives. No local notebook directories, forms or download caches.
MIRRORS = {
    5: {REV+"extension/"+k+".py":"S5/extension/"+k+".py"
        for k in ("case","crosscheck","external","fetch_sources")},
    8: {SRC+k:SRC+k for k in (
        "LOADER.md","PROTOCOL.md","osf_answers.json","publication.json",
        "panel.py","schedule.py","packages.json","models.json",
        "run_clients.py","isolated.py","compat.py","resources.py","stats.py","score.py",
        "public_inputs.py","public_httpx.py","parse_again.py","toml_fixtures.py",
        "httpx_demo.py","kombu_replay.py","httpx_wheels.json","kombu_wheels.json","panel_checks.py")},
    9: {path:path for path in (
        CALLER+"__init__.py",CALLER+"operations.py",REV+"__init__.py",SRC+"__init__.py",
        REV+"extension/__init__.py",REV+"github_sample/__init__.py",
        *(REV+"github_sample/"+k+".py" for k in ("maccontrol","literal_calls","links","extract")))},
}
MIRRORS[8][(OUT/PANEL).relative_to(ROOT).as_posix()]=PANEL
PRIOR = tuple(name for key,name in EARLIER.items() if key!="fixed_700")
EARLY = ("article.md","supplement.md")
EDITION = "e70481f00d9a53ee1332f8fc4e466245ce69edd3"
EDITION_URL = "https://github.com/Imranqsl212/AiResearch/blob/"+EDITION+"/"+SRC


def check_edition(check_git=False):
    """Keep the earlier text available for assessing overlap, apart from study records."""
    data = decode((HERE/"evidence/predecessor.json").read_bytes())
    items = data["records"]
    require(data["commit"]==EDITION and tuple(r["name"] for r in items)==EARLY,
            "earlier edition roster")
    for r in items:
        path = SRC+r["name"]
        require(r["matches"] and r["url"]==EDITION_URL+r["name"] and
                file_hash(ROOT/path)==r["sha256"], "earlier edition "+path)
        if check_git:
            for ref in (EDITION,HEAD):
                key = ref+":"+path
                raw = subprocess.check_output(["git","show",key],cwd=ROOT,timeout=20)
                blob = subprocess.check_output(["git","rev-parse",key],cwd=ROOT,text=True,timeout=20)
                require(raw==(ROOT/path).read_bytes() and blob.strip()==r["blob"], "historical text "+path)


def inputs():
    return sorted([ARCHIVES[n][0].relative_to(ROOT).as_posix() for n in PUBLIC] +
                  [path for d in MIRRORS.values() for path in d] + list(PRIOR) + [SRC+k for k in EARLY])


def verify_members(archive, manifest, prefix=""):
    names = archive.namelist()
    require(len(names)==len({k.casefold() for k in names}), "duplicate or aliased member")
    expected = {}
    if manifest:
        for line in archive.read(manifest).decode().splitlines():
            code,key = line.split("  ",1)
            key = prefix+key
            require(key not in expected and key!=manifest, "overlapping checksum "+key)
            expected[key]=code
        require(set(names)==set(expected)|{manifest}, "member checksum coverage")
    for key in sorted(names):
        pure = PurePosixPath(key)
        require(pure.parts and key==str(pure) and ".." not in pure.parts and not pure.is_absolute()
                and "\\" not in key and not archive.getinfo(key).is_dir(), "member path "+key)
        data = archive.read(key)
        if key!=manifest and manifest:
            pin(data, expected[key],key)
        yield key,data


def role(key):
    key = key.removeprefix("S5/")
    if key.startswith("Inputs/Executions/"):
        return "attempts" if key.endswith("attempts.json") else "client-execution"
    if key.startswith("Inputs/Runs/"):
        return "response-chain" if key.endswith(".jsonl.gz") else "collection-record"
    if key.startswith("inputs/facts/"):
        return "extracted-repository-facts"
    if key.startswith("inputs/pages/"):
        return "selection-record"
    if key.startswith("inputs/choices/"):
        return "transfer-decisions"
    if key.startswith("Statistics/Panel/"):
        return "panel"
    if key.startswith("Statistics/Readback/"):
        return "reader-comparison"
    if key.startswith(("Statistics/","results/")):
        return "archived-result"
    if key.endswith(".zip"):
        return "embedded-archive"
    if key.endswith((".py",".cjs",".js")):
        return "archived-code"
    if key.endswith((".md",".html")):
        return "documentation"
    if "SHA256SUMS" in key:
        return "checksum-list"
    if key.endswith(".jsonl.gz") or key.endswith("responses.jsonl"):
        return "earlier-ledger"
    if key.endswith(("models.json","packages.json","osf_answers.json","publication.json")):
        return "design-record"
    return "other-study-material"


def entries(archive, label, manifest, prefix=""):
    for key,raw in verify_members(archive,manifest,prefix):
        verification = ("member" if manifest and key!=manifest else "container")
        yield dict(archive=label,member=key,role=role(key),bytes=len(raw),sha256=sha(raw),verified_by=verification)
        if key.endswith(".zip"):
            require(label=="S8" and key in {"Benchmark.zip","Inputs/check-7b.zip",
                    "Inputs/headline.zip","Inputs/witness-source.zip"}, "unexpected nested archive")
            with ZipFile(io.BytesIO(raw)) as inner:
                guide=None if key=="Inputs/witness-source.zip" else "SHA256SUMS"
                yield from entries(inner,label+"/"+key,guide)


def inventory():
    require(len(inputs())==len(set(inputs())), "duplicate public inputs")
    for n in PUBLIC:
        with checked_archive(n) as archive:
            for local,member in MIRRORS.get(n,{}).items():
                require((ROOT/local).read_bytes()==archive.read(member), "public mirror "+local)
            if n==8:
                prior=decode(archive.read("Statistics/Panel/public_frames.json"))
                by_id={r["source"]:r["sha256"] for r in prior}
                for k,p in EARLIER.items():
                    if p in PRIOR:
                        require(file_hash(ROOT/p)==by_id[k], "prior selection frame "+p)
            yield from entries(archive,"S"+str(n),MANIFESTS[n],"S5/" if n==5 else "")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    parser.add_argument("--git",action="store_true",help="also check the historical manuscript Git objects")
    args = parser.parse_args()
    check_edition(args.git)
    rows=list(inventory())
    render(DATA,tabulate(rows),args.write)
    print(len(inputs()),"public input files,",len(rows),"archive members including nested records.")
    for key in sorted({r["archive"] for r in rows}):
        matching=[r for r in rows if r["archive"]==key]
        print(key,len(matching),sum(r["bytes"] for r in matching),"uncompressed bytes")


if __name__=="__main__":
    main()
