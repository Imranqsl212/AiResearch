"""Assemble and verify the local XQ6EU reviewer ZIP. No publication step.

The file list is deliberate. This program never discovers inputs by copying a
directory, following a symlink, reading a notebook workspace or invoking Git.
It validates all payload hashes before running code in a temporary extraction.
"""
from __future__ import annotations

import argparse
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from inventory import inputs
from records import HERE, ROOT, file_hash, require, sha
from replicate import extract
from reviewer import PAGE, build

SUB=HERE.relative_to(ROOT)
LIST=HERE/"review/public-files.txt"
SUMS=HERE/"SHA256SUMS"
OUTPUT=PAGE.parent
TITLE="XQ6EU-review"
ARCHIVE=OUTPUT/(TITLE+".zip")
SIDECAR=OUTPUT/(TITLE+".zip.sha256")
PREFIX=TITLE+"/"
WELCOME="""# Choosing Python Defaults from Noisy Examples with Language Models

XQ6EU • Local package for scientific review • No submission or authorship approval implied

* [Read the article](paper/xq6eu_tse/output/pdf/manuscript.pdf) and [technical appendix](paper/xq6eu_tse/output/pdf/appendix.pdf).
* [Read Transparent Changes](paper/xq6eu_tse/TRANSPARENT_CHANGES.md) and [check the author review scope](paper/xq6eu_tse/AUTHOR_REVIEW.md).
* [Inspect the 14,534 recorded answers](paper/xq6eu_tse/output/review/Decisions.html) offline. The paper example links OLMo decisions 1686 and 1689.
* In **Projects**, open **What if the larger probability appears first?** and choose **Check P09 · idna**. With the slider at 50%, compare **Selected mix** and **Setting B first** against **Rate only**. Follow any switch to its two replies and the baseline. This post hoc view reweights the archived decisions.
* In **Projects**, open the breakdown of the negative contrast. Read [the exploratory arithmetic](paper/xq6eu_tse/H1_MECHANISM_ANALYSIS.md), [false-pass transitions](paper/xq6eu_tse/PRESENTATION.md) and [maintenance cases](paper/xq6eu_tse/MAINTENANCE_CASES.md).
* For a main inference choice open **Execution records**, then **Direct replay of the selected file**. See [the post-study execution check](paper/xq6eu_tse/DISPATCH.md) for the data and limits.
* Select **Readbacks** to trace a coordinate through both encoders and decoders. See [three downstream comparisons](paper/xq6eu_tse/CONSUMERS.md) and [call frequency bounds](paper/xq6eu_tse/INPUT_MIX.md).
* [Compare the earlier draft and supplement](paper/xq6eu_tse/VERSIONS.md). The two drafts share one registered experiment.
* Check [probability order](paper/xq6eu_tse/DISPLAY_ORDER.md), [conditional balance](paper/xq6eu_tse/CONVENTIONS.md) and [reader sensitivity](paper/xq6eu_tse/OBSERVERS.md). These are post hoc analyses.
* Inspect the [historical JSON audit](paper/xq6eu_tse/BODY_CONTRACTS.md) to distinguish observed arguments from inputs reconstructed from expected responses.
* Search [printed values by page](paper/xq6eu_tse/results/printed.csv) with ~python3.11 -ISB paper/xq6eu_tse/trace_value.py --value=-0.75~. For a single hit add ~--pdf manuscript --page 1~.
* [Check the claims in context](paper/xq6eu_tse/CLAIMS.md), including source lines, numerical literals and the limits of each result.
* [Follow the reproduction guide](paper/xq6eu_tse/REPRODUCE.md), [deviation log](paper/xq6eu_tse/DEVIATIONS.md), [claim ledger](paper/xq6eu_tse/results/claims.csv) and [archive inventory](paper/xq6eu_tse/review/data_manifest.csv).

The mean hidden minus stated contrast is negative with the implemented profiles. Rnj required a loader change. The unchanged-loader comparison is incomplete. No missing result was inferred or retried. The earlier studies and supplementary measurements are separate.

From this extracted directory, using CPython 3.11, run

~~~sh
python3.11 -ISB paper/xq6eu_tse/verify.py --portable --rebuild --original --ledger
~~~

For the additional offline JavaScript checks, append ~--viewer~ if Node.js is installed. The supplied PDFs need no build tools to read. This package contains public or prior study records including URLs, so it is not a double-anonymous artifact.
""".replace("~",chr(96)).encode()

# Source paths, not user-supplied destinations. POSIX names are also used in ZIPs.
def safe(name):
    p=PurePosixPath(name)
    require(p.parts and str(p)==name and not p.is_absolute() and
            all(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*|__init__\.py",k) for k in p.parts),
            "ambiguous path "+str(name))
    return name


def checked_path(root,name):
    p=root/safe(name)
    require(p.is_file() and not p.is_symlink() and p.resolve()==root.resolve()/name, "missing or linked "+name)
    return p


def order(names):
    seq=list(names)
    require(len(seq)==len({s.casefold() for s in seq}) and sorted(seq)==seq, "duplicate or unsorted path")
    return seq


def public_paths():
    subset=order(checked_path(ROOT,LIST.relative_to(ROOT).as_posix()).read_text(encoding="utf8").splitlines())
    require(LIST.relative_to(HERE).as_posix() in subset,"missing public list")
    for name in subset:
        safe(name)
        p=PurePosixPath(name)
        require(p.parts[0] in {"results","reader","review","evidence","figures","output"}
                or len(p.parts)==1, "unexpected subdirectory "+name)
        require(p.suffix.lower() in {".md",".py",".tex",".bib",".csv",".json",".jsonl",
                ".pdf",".tsv",".txt",".html",".js",".css",".cjs"} and
                not (p.parts[0]=="output" and p.parts[:2]!=("output","pdf")), "not public "+name)
    names=inputs()+[(SUB/k).as_posix() for k in subset]
    return order(sorted(names))


def checksum_bytes(digests):
    return "".join(str(h)+"  "+safe(k)+"\n" for k,h in sorted(digests.items())).encode("ascii")


def read_sums(data):
    entries={}
    for row in data.decode("ascii").splitlines():
        h,key=row.split("  ",1)
        require(re.fullmatch("[0-9a-f]{64}",h) and key not in entries,"invalid digest row")
        entries[safe(key)]=h
    require(entries and checksum_bytes(entries)==data,"noncanonical checksum file")
    order(entries)
    return entries


def catalog():
    result=read_sums(checked_path(ROOT,SUMS.relative_to(ROOT).as_posix()).read_bytes())
    require(list(result)==public_paths(), "allowlist mismatch")
    return result


def checkout_digests():
    return {name:file_hash(checked_path(ROOT,name)) for name in public_paths()}


def extended(base,reader_sha):
    return dict(base, **{SUMS.relative_to(ROOT).as_posix():file_hash(SUMS),
                         "START_HERE.md":sha(WELCOME),PAGE.relative_to(ROOT).as_posix():reader_sha})


def check(portable=False):
    manifest=catalog()
    if portable:
        outside=read_sums(checked_path(ROOT,"SHA256SUMS").read_bytes())
        path=PAGE.relative_to(ROOT).as_posix()
        require(extended(manifest,outside[path])==outside,"packet checksum list differs")
        manifest=outside
    for key,expected in manifest.items():
        require(file_hash(checked_path(ROOT,key))==expected,"file hash "+key)
    print(len(manifest),"public SHA-256 values match.",flush=True)


def store(target,key,data,compress=True):
    entry=ZipInfo(PREFIX+safe(key),date_time=(2026,12,26,0,0,0))
    entry.create_system=3
    entry.external_attr=(stat.S_IFREG|0o644)<<16
    method=ZIP_DEFLATED if compress else ZIP_STORED
    target.writestr(entry,data,compress_type=method,compresslevel=9 if compress else None)


def make(path):
    check()
    manifest=catalog()
    verify_size_limit(OUTPUT)
    document=build()
    if PAGE.exists():
        require(not PAGE.is_symlink() and file_hash(PAGE)==sha(document),"regenerate Decisions.html")
    else:
        with PAGE.open("xb") as out:
            out.write(document)
    manifest=extended(manifest,sha(document))
    del document
    with ZipFile(path,"x") as archive:
        for name,digest in sorted(manifest.items()):
            raw=WELCOME if name=="START_HERE.md" else checked_path(ROOT,name).read_bytes()
            require(sha(raw)==digest,"file changed during packaging "+name)
            store(archive,name,raw,not name.endswith((".zip",".pdf")))
        store(archive,"SHA256SUMS",checksum_bytes(manifest))


def validate_archive(path):
    manifest=catalog()
    with ZipFile(path) as archive:
        entries=archive.infolist()
        names=archive.namelist()
        expected=extended(manifest,file_hash(checked_path(ROOT,PAGE.relative_to(ROOT).as_posix())))
        require(names==[PREFIX+k for k in sorted(expected)]+[PREFIX+"SHA256SUMS"],
                "ZIP member set or order")
        require(sum(i.file_size for i in entries)<100_000_000 and all(
                stat.S_ISREG(i.external_attr>>16) and i.date_time==(2026,12,26,0,0,0)
                for i in entries), "ZIP structure")
        require(read_sums(archive.read(PREFIX+"SHA256SUMS"))==expected,"ZIP checksum inventory")
        for name,digest in expected.items():
            require(sha(archive.read(PREFIX+name))==digest,"ZIP member "+name)
        print("Verified",len(entries),"members,",path.stat().st_size,"compressed bytes.",flush=True)


def verify_size_limit(path):
    require(shutil.disk_usage(path).free>=2**30,"less than one GiB available")
    require(not path.is_symlink() and path.resolve()==path,"unexpected output location")


def sidecar():
    return checksum_bytes({ARCHIVE.name:file_hash(ARCHIVE)})


def pack():
    OUTPUT.mkdir(parents=True,exist_ok=True)
    verify_size_limit(OUTPUT)
    require(not ARCHIVE.is_symlink() and not SIDECAR.is_symlink(),"linked output")
    if ARCHIVE.exists():
        require(SIDECAR.is_file() and sidecar()==SIDECAR.read_bytes(),"unrecognized existing ZIP")
    else:
        require(not SIDECAR.exists(),"unmatched ZIP checksum")
    with TemporaryDirectory(dir=OUTPUT,prefix="pack-") as tmp:
        path=Path(tmp)/ARCHIVE.name
        make(path)
        validate_archive(path)
        path.replace(ARCHIVE)
        dest=Path(tmp)/SIDECAR.name
        dest.write_bytes(sidecar())
        dest.replace(SIDECAR)
    print(sidecar().decode().strip())


def replay(viewer,verbose):
    from verify import call
    with TemporaryDirectory(prefix="xq6eu-review-check-") as tmp:
        work=Path(tmp).resolve()
        verify_size_limit(work)
        with ZipFile(ARCHIVE) as source:
            extract(source,work)
        root=work/TITLE
        flags=["--portable","--rebuild","--original","--ledger"]
        if viewer:
            flags.append("--viewer")
        if verbose:
            flags.append("--verbose")
        print("Starting the clean extracted replay.",flush=True)
        command=[sys.executable,"-ISB",str(SUB/"verify.py"),*flags]
        call(command,root,verbose=True)
        print("Extracted review tree passed. Temporary directories removed.",flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    action=p.add_mutually_exclusive_group()
    action.add_argument("--manifest",action="store_true",help="update the tracked checksums after reviewing changed files")
    action.add_argument("--pack",action="store_true",help="create the local review ZIP and sidecar")
    action.add_argument("--zip",action="store_true",help="verify the sidecar and all ZIP member bytes")
    action.add_argument("--replay",action="store_true",help="verify, unpack and run the full portable workflow")
    action.add_argument("--repeat",action="store_true",help="test byte reproducibility with a second temporary build")
    p.add_argument("--viewer",action="store_true",help="include Node.js in --replay")
    p.add_argument("--verbose",action="store_true")
    a=p.parse_args()
    require(not a.viewer or a.replay,"--viewer needs --replay")
    if a.manifest:
        require(not SUMS.is_symlink(),"linked checksum list")
        from statements import check_register
        check_register()
        SUMS.write_bytes(checksum_bytes(checkout_digests()))
        check()
    elif a.pack:
        pack()
    elif a.zip or a.replay or a.repeat:
        check()
        require(not ARCHIVE.is_symlink() and not SIDECAR.is_symlink() and
                SIDECAR.read_bytes()==sidecar(),"ZIP digest")
        validate_archive(ARCHIVE)
        if a.repeat:
            with TemporaryDirectory(prefix="xq6eu-repeat-") as tmp:
                other=Path(tmp)/ARCHIVE.name
                make(other)
                require(file_hash(other)==file_hash(ARCHIVE),"different bytes on second build")
                print("The repeated package has identical bytes.")
        if a.replay:
            replay(a.viewer,a.verbose)
    else:
        check()


if __name__=="__main__":
    main()
