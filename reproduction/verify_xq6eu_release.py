"""Build an XQ6EU review packet from committed blobs, then test it on macOS.

This optional author check uses the local Git object database. It never pushes,
downloads or records responses. Only the committed checksum list and the files
named there enter the temporary tree. The build and replay cannot read the
checkout, use the network or write to any project directory. The unpacked
packet is the sole study copy in the temporary folder at replay time.
No administrator rights are needed. Run the portable commands in
REPRODUCE.md on other systems.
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


def write_blob(source, oid, dest, expected):
    """Copy one cat-file response with a bounded buffer, verifying its framing."""
    header = re.fullmatch(re.escape(oid.encode("ascii")) + rb" blob ([0-9]{1,20})\n",
                          source.readline(128))
    require(header is not None, "missing or unexpected object: " + dest.name)
    remaining = int(header[1])
    state = hashlib.sha256()
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("xb") as out:
        while remaining:
            block = source.read(min(remaining, 256 * 1024))
            require(block, "truncated Git blob: " + dest.name)
            out.write(block)
            state.update(block)
            remaining -= len(block)
    require(source.read(1) == b"\n", "missing Git separator")
    require(state.hexdigest() == expected, "digest " + dest.name)


def export(root, revision):
    """Stream committed blobs only. No working-copy filters, links or submodules."""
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
            and len({x.casefold() for x in entries} | {SUMS.casefold()})==len(entries)+1,
            "manifest inventory")
    entries[SUMS]=hashlib.sha256(source).hexdigest()
    listing=git("ls-tree","-r","-z",revision,"--",*sorted(entries))
    items=listing.rstrip(b"\0").split(b"\0")
    require(len(items)==len(entries),"missing Git object")
    pending = set(entries)
    # A file holds only the small OID request list. Responses are
    # streamed to disk. A read or digest failure terminates the batch.
    jobs = []
    for item in items:
        attr, name=item.decode("ascii").split("\t",1)
        mode,kind,oid=attr.split()
        require(mode=="100644" and kind=="blob" and name in pending
                and re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?",oid),"non-file "+name)
        pending.remove(name)
        jobs.append((oid, name))
    require(not pending,"incomplete export")
    with tempfile.TemporaryFile(dir=root) as names:
        names.writelines((oid+"\n").encode("ascii") for oid, _ in jobs)
        names.seek(0)
        with subprocess.Popen(["git","cat-file","--batch"], cwd=ROOT, stdin=names,
                              stdout=subprocess.PIPE) as proc:
            try:
                for oid,name in jobs:
                    write_blob(proc.stdout,oid,root/name,entries[name])
                require(proc.stdout.read(1)==b"" and proc.wait(timeout=30)==0, "extra Git output or error")
            finally:
                if proc.poll() is None:
                    proc.kill()
    print("Exported",len(items),"committed files including the checkout checksum list.",flush=True)
    return entries


def macos(work, folder, cmd, *, quiet=False):
    args=["/usr/bin/sandbox-exec","-D","ORIGINAL="+str(ROOT),"-D","WORK="+str(work),
          "-p",POLICY,*cmd]
    env=dict(PATH=os.environ["PATH"], HOME=str(work/"home"), TMPDIR=str(work/"temporary"),
             LC_ALL="C", LANG="C", LC_CTYPE="C", PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    output=subprocess.run(args,cwd=folder,env=env,stdin=subprocess.DEVNULL,timeout=2400,
                          stdout=subprocess.PIPE if quiet else None,check=True)
    return output.stdout


def sums(work, cwd, name, count):
    result=macos(work,cwd,["/usr/bin/shasum","-a","256","-c",name],quiet=True)
    lines=result.splitlines()
    require(len(lines)==count and all(x.endswith(b": OK") for x in lines),"shasum results")
    print("shasum",name,len(lines),"verified.",flush=True)


def prepare(build, revision, expected, transfer):
    """Finish the first sandbox before the second one can open the archive."""
    tree=build/"Проверка статьи"
    for d in (tree,build/"home",build/"temporary"):
        d.mkdir()
    committed=export(tree,revision)
    python=[sys.executable,"-ISB"]
    probe=("import os,sys\ntry: os.stat(sys.argv[1])\n"
           "except PermissionError: pass\nelse: raise RuntimeError('checkout visible')\n")
    require((ROOT/SUMS).is_file(),"original file missing")
    macos(build,tree,[*python,"-c",probe,str(ROOT/SUMS)])
    print("Network denied. Original checkout inaccessible. Clean HOME and temporary path.",flush=True)
    macos(build,tree,[*python,DIR+"/bundle.py","--pack"])
    folder=tree/DIR/"output/review"
    current=digest(folder/ARCHIVE)
    require(current==expected,"ZIP bytes differ from supplied SHA-256")
    receipt=folder/(ARCHIVE+".sha256")
    require(receipt.read_text(encoding="ascii")==current+"  "+ARCHIVE+"\n","ZIP receipt")
    sums(build,folder,receipt.name,1)
    reader=DIR+"/output/review/Decisions.html"
    files=set(committed) | {reader}
    paths = list(tree.rglob("*"))
    require(not any(p.is_symlink() for p in paths), "linked build output")
    require({f.relative_to(tree).as_posix() for f in paths if f.is_file()
             and f not in (folder/ARCHIVE,receipt)} == files, "unexpected build output")
    require(not transfer.exists() and not transfer.is_symlink(), "nonempty transfer")
    source_bytes = sum((tree/name).stat().st_size for name in files)
    print("Releasing", source_bytes, "bytes of study files before extraction.", flush=True)
    (folder/ARCHIVE).rename(transfer)
    return {**committed, reader:digest(tree/reader)}


def extracted_inventory(extracted, expected):
    """Compare the unpacked bytes to original Git blobs and the generated viewer."""
    require(extracted.is_dir() and not extracted.is_symlink(), "missing extraction directory")
    paths=list(extracted.rglob("*"))
    require(not any(p.is_symlink() for p in paths), "linked item")
    files={p.relative_to(extracted).as_posix() for p in paths if p.is_file()}
    require(files==set(expected) | {"START_HERE.md","SHA256SUMS"},
            "unexpected or missing file in extraction")
    for name,h in expected.items():
        require(digest(extracted/name)==h, "extracted content differs: "+name)
    return files


def check(work, revision, expected, viewer):
    destination=work/"Пакет рецензента"
    for d in (work/"home",work/"temporary",destination):
        d.mkdir()
    with tempfile.TemporaryDirectory(dir=work,prefix="transfer-") as path:
        transport=Path(path)
        archive=transport/ARCHIVE
        with tempfile.TemporaryDirectory(dir=work,prefix="build-") as name:
            build=Path(name)
            pins=prepare(build,revision,expected,archive)
        require(not build.exists() and digest(archive)==expected, "build isolation or ZIP digest")
        print("Build copy removed before extraction.",flush=True)
        macos(work,destination,["/usr/bin/unzip","-q",str(archive)])
    require(not transport.exists(), "temporary archive retained")
    extracted=destination/Path(ARCHIVE).stem
    require(list(destination.iterdir())==[extracted],"unexpected extraction root")
    files=extracted_inventory(extracted,pins)
    before=digest(extracted/"SHA256SUMS")
    sums(work,extracted,"SHA256SUMS",len(files)-1)
    print("Only the extracted packet remains for replay.",
          sum((extracted/name).stat().st_size for name in files), "logical bytes.", flush=True)
    flags=["--portable","--rebuild","--original","--ledger"]
    if viewer:
        flags.append("--viewer")
    macos(work,extracted,[sys.executable,"-ISB",DIR+"/verify.py",*flags])
    require(digest(extracted/"SHA256SUMS")==before,"extracted checksum list changed")
    sums(work,extracted,"SHA256SUMS",len(files)-1)
    require(extracted_inventory(extracted,pins)==files, "extraction changed")
    print("Verified",len(files),"files in the extracted packet. SHA-256",expected,flush=True)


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
