"""Partition intact supplementary members for the journal's 20 MB file limit."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED,ZIP_STORED
from .manuscript import OUTPUT,HERE,WORK
from .restore_archives import restore,digest,require
from ..package import inspect_zip

BASE=OUTPUT.parent/"Combined"
TARGET=OUTPUT/"PLOS_ONE/Supporting"
AUX={"READ_FIRST_PLOS.md":"PLOS_ARCHIVES.md","restore_archives.py":"restore_archives.py"}
KIT=(*AUX,"original_members.json")

def classify(k,member):
    if not member.startswith("followup-data/"):
        return k
    group=member.split("/")[1]
    if k==2:
        if group in ("seven","small","budget"):
            return 2
        if group in ("cross","large"):
            return 10
        if group in ("other","repeat"):
            return 11
    if k==3 and group.startswith(("length-","prior-")):
        short=group.split("-")[1]
        if short in ("seven","large","matched","twelve"):
            return 3
        if short in ("diverse","compact","tiny"):
            return 12
    raise ValueError("Unassigned data stream "+member)

def materialize(dest):
    dest.mkdir(parents=True,exist_ok=True)
    groups=defaultdict(list)
    info={}
    for k in (2,3):
        name=f"S{k}_File.zip"
        src=BASE/name
        inspect_zip(src,f"S{k}_SHA256SUMS")
        details=[]
        with ZipFile(src) as z:
            for member in z.infolist():
                b=z.read(member)
                record=(member.filename,member.compress_type,sha256(b).hexdigest())
                groups[classify(k,member.filename)].append((name,*record))
                details.append(record)
        info[name]=dict(entries=details,sha256=digest(src))
    require(set(groups)=={2,3,10,11,12},"Unexpected uploads")
    for key,group in sorted(groups.items()):
        name=f"S{key}_File.zip"
        target=dest/name
        with ZipFile(target,"x",allowZip64=False) as z, ZipFile(BASE/group[0][0]) as inp:
            require(len({t[0] for t in group})==1,"Mixed ledger origins")
            if key==2:
                for a,b in AUX.items():
                    z.writestr(ZipInfo(a),(HERE/b).read_bytes(),compress_type=ZIP_DEFLATED)
                z.writestr(ZipInfo("original_members.json"),json.dumps(info,indent=2)+"\n",
                           compress_type=ZIP_DEFLATED)
            for _,member,code,h in group:
                raw=inp.read(member)
                require(h==sha256(raw).hexdigest(),"Record changed")
                z.writestr(ZipInfo(member),raw,compress_type=code,
                           compresslevel=9 if code!=ZIP_STORED else None)
        size=target.stat().st_size
        require(size<19_500_000,"Repartition "+name)
        print(name,size,"bytes",len(group),"original entries")

def build():
    with TemporaryDirectory(dir=WORK,prefix="journal-parts-") as stage:
        materialize(Path(stage))
        TARGET.mkdir(parents=True,exist_ok=True)
        for path in sorted(Path(stage).iterdir()):
            dest=TARGET/path.name
            if dest.exists():
                require(digest(path)==digest(dest),"Prior journal file differs "+dest.name)
            else:
                path.replace(dest)

def verify():
    with TemporaryDirectory(dir=WORK,prefix="reassemble-") as stage:
        merged=Path(stage)/"members"
        seen=set()
        for key in (1,2,3,10,11,12):
            name=f"S{key}_File.zip"
            src=(OUTPUT.parent if key==1 else TARGET)/name
            require(src.stat().st_size<20_000_000,"Upload size")
            with ZipFile(src) as z:
                for member in z.infolist():
                    path=merged/member.filename
                    require(path.resolve().is_relative_to(merged) and member.filename not in seen
                            and not member.is_dir() and member.file_size<20_000_000,"Duplicate or unsafe source")
                    seen.add(member.filename)
                    path.parent.mkdir(parents=True,exist_ok=True)
                    path.write_bytes(z.read(member))
        for original,guide in AUX.items():
            require(digest(merged/original)==digest(HERE/guide),"Kit difference")
        initial=set()
        for src in (OUTPUT.parent/"S1_File.zip",BASE/"S2_File.zip",BASE/"S3_File.zip"):
            with ZipFile(src) as z:
                for name in z.namelist():
                    checkname=merged/name
                    require(checkname.is_file() and digest(checkname)==sha256(z.read(name)).hexdigest(),
                            "File differs "+name)
                    initial.add(name)
        require(seen==initial.union(KIT),"Lost file or new entry")
        dest=Path(stage)/"original"
        restore(merged,dest)
        for path in dest.iterdir():
            require(digest(path)==digest(BASE/path.name),"Original archive not reconstructed")
        print(len(initial),"files identical. Both full archives reconstructed byte for byte.")

if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("action",choices=("build","verify"))
    (build if ap.parse_args().action=="build" else verify)()
