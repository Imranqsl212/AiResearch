"""Build an XQ6EU review packet from committed blobs, then test it on macOS.

This optional author check uses the local Git object database. It never pushes,
downloads or records responses. Only the committed checksum list and the files
named there enter the temporary tree. The build and replay cannot read the
checkout, use the network or write to any project directory. No administrator
rights are needed. Run the portable commands in REPRODUCE.md on other systems.
"""
from __future__ import annotations
import argparse
import hashlib
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parents[1]
DIR="paper/xq6eu_tse"
SUMS=DIR+"/SHA256SUMS"
ARCHIVE="XQ6EU-review.zip"
POLICY="""(version 1)
(allow default)
(deny network*)
(deny file-read* (subpath (param "ORIGINAL")))
(deny file-write* (require-all
    (require-not (subpath (param "WORK")))
    (require-not (literal "/dev/null"))))
"""


def require(ok, note):
    if not ok:
        raise ValueError(str(note))


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT,stdin=subprocess.DEVNULL,timeout=30)


def digest(file):
    with file.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def export(root, revision):
    """Export ordinary blobs only. No symlinks, working-copy filters or submodules."""
    source=git("cat-file","blob",revision+":"+SUMS)
    entries={}
    for row in source.decode("ascii").splitlines():
        h,name=row.split("  ",1)
        path=PurePosixPath(name)
        require(re.fullmatch("[0-9a-f]{64}",h) and re.fullmatch(r"paper/[A-Za-z0-9._/-]+",name)
                and path.as_posix()==name and all(not x.startswith(".") for x in path.parts)
                and name!=SUMS and name not in entries,"unexpected manifest entry")
        entries[name]=h
    require(sorted(entries)==list(entries) and DIR+"/bundle.py" in entries
            and len({x.casefold() for x in entries})==len(entries),"manifest inventory")
    entries[SUMS]=hashlib.sha256(source).hexdigest()
    listing=git("ls-tree","-r","-z",revision,"--",*sorted(entries))
    items=listing.rstrip(b"\0").split(b"\0")
    require(len(items)==len(entries),"missing Git object")
    for item in items:
        attr, name=item.decode("ascii").split("\t",1)
        mode,kind,oid=attr.split()
        require(mode=="100644" and kind=="blob" and name in entries,"non-file "+name)
        raw=git("cat-file","blob",oid)
        require(hashlib.sha256(raw).hexdigest()==entries.pop(name),"digest "+name)
        dest=root/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        with dest.open("xb") as out:
            out.write(raw)
    require(not entries,"incomplete export")
    print("Exported",len(items),"committed files including the checkout checksum list.",flush=True)


def macos(work, folder, cmd, *, quiet=False):
    args=["/usr/bin/sandbox-exec","-D","ORIGINAL="+str(ROOT),"-D","WORK="+str(work),
          "-p",POLICY,*cmd]
    env=dict(PATH=os.environ["PATH"], HOME=str(work/"home"), TMPDIR=str(work/"temporary"),
             LC_ALL="C", LANG="C", LC_CTYPE="C", PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    output=subprocess.run(args,cwd=folder,env=env,stdin=subprocess.DEVNULL,timeout=2400,
                          stdout=subprocess.PIPE if quiet else None,check=True)
    return output.stdout


def check(work, revision, expected, viewer):
    tree=work/"Проверка статьи"
    destination=work/"Пакет рецензента"
    for d in (tree,work/"home",work/"temporary",destination):
        d.mkdir()
    export(tree,revision)
    python=[sys.executable,"-ISB"]
    # Confirm that an existing, public file in the original checkout is
    # inaccessible from the test process. The parent only reads Git blobs.
    probe=("import os,sys\ntry: os.stat(sys.argv[1])\n"
           "except PermissionError: pass\nelse: raise RuntimeError('checkout visible')\n")
    require((ROOT/SUMS).is_file(),"original file missing")
    macos(work,tree,[*python,"-c",probe,str(ROOT/SUMS)])
    print("Network denied. Original checkout inaccessible. Clean HOME and temporary path.",flush=True)
    macos(work,tree,[*python,DIR+"/bundle.py","--pack"])
    folder=tree/DIR/"output/review"
    current=digest(folder/ARCHIVE)
    require(current==expected,"ZIP bytes differ from supplied SHA-256")
    def sums(cwd, name, count):
        result=macos(work,cwd,["/usr/bin/shasum","-a","256","-c",name],quiet=True)
        lines=result.splitlines()
        require(len(lines)==count and all(x.endswith(b": OK") for x in lines),"shasum results")
        print("shasum",name,len(lines),"verified.",flush=True)
    receipt=folder/(ARCHIVE+".sha256")
    require(receipt.read_text(encoding="ascii")==current+"  "+ARCHIVE+"\n","ZIP receipt")
    sums(folder,receipt.name,1)
    macos(work,destination,["/usr/bin/unzip","-q",str(folder/ARCHIVE)])
    extracted=destination/Path(ARCHIVE).stem
    require(list(destination.iterdir())==[extracted],"unexpected extraction root")
    before=digest(extracted/"SHA256SUMS")
    paths=list(extracted.rglob("*"))
    require(not any(p.is_symlink() for p in paths),"linked item")
    files={p.relative_to(extracted).as_posix() for p in paths if p.is_file()}
    require(files=={f.relative_to(tree).as_posix() for f in tree.rglob("*") if f.is_file()
                    and f not in (folder/ARCHIVE,receipt)} | {"START_HERE.md","SHA256SUMS"},
            "unexpected or missing file in extraction")
    sums(extracted,"SHA256SUMS",len(files)-1)
    flags=["--portable","--rebuild","--original","--ledger"]
    if viewer:
        flags.append("--viewer")
    macos(work,extracted,[*python,DIR+"/verify.py",*flags])
    require(digest(extracted/"SHA256SUMS")==before,"extracted checksum list changed")
    sums(extracted,"SHA256SUMS",len(files)-1)
    require(not any(p.is_symlink() for p in extracted.rglob("*")) and
            {p.relative_to(extracted).as_posix() for p in extracted.rglob("*") if p.is_file()}==files,
            "extraction changed")
    print("Verified",len(files),"files in the extracted packet. SHA-256",current,flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--expected",required=True,help="trusted lowercase SHA-256 of the reviewer ZIP")
    p.add_argument("--viewer",action="store_true",help="also check the offline reader with Node.js")
    a=p.parse_args()
    require(sys.platform=="darwin" and Path("/usr/bin/sandbox-exec").is_file(),"macOS tool unavailable")
    require(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,11)
            and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"use CPython 3.11 -ISB")
    require(re.fullmatch("[0-9a-f]{64}",a.expected),"expected digest")
    revision=git("rev-parse","--verify","HEAD").decode().strip()
    print("Revision",revision,flush=True)
    start=time.monotonic()
    with tempfile.TemporaryDirectory(prefix="xq6eu-git-check-") as name:
        temp=Path(name).resolve()
        require(shutil.disk_usage(temp).free>=2*2**30 and not temp.is_relative_to(ROOT),
                "need 2 GiB of free space outside the checkout")
        check(temp,revision,a.expected,a.viewer)
    require(not temp.exists(),"temporary directory retained")
    print("Temporary tree removed after",round(time.monotonic()-start,1),"seconds.")
