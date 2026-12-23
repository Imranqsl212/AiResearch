"""Assemble the self-contained offline replication and hash the review edition."""
from __future__ import annotations
from hashlib import sha256
import argparse
from pathlib import Path
import json
import os
import re
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from . import acquire,analyze,choices,select_projects as sp
from .maccontrol import check_space


HERE=Path(__file__).resolve().parent
STUDY=HERE.parents[1]
ROOT=STUDY.parents[1]
STATE=ROOT/".research-state"/"github-sample-v2"
OUTPUT=STUDY/"output"/"Expanded"
STATS=OUTPUT/"Statistics"
FILES="""__init__.py PROTOCOL.md EXTRA.md ATTRITION.md publication.json discover.py select_projects.py extract.py
literal_calls.py links.py maccontrol.py acquire.py layout.py transport_scores.py
choices.py analyze.py validate.py raw_verify.py audit_snapshots.py report.py compatible.py resume.py pause_on_disk.py
test_discovery.py test_extract.py test_scores.py test_compatibility.py retry_once.py smoke.py
paper_tables.py previous_tables.py""".split()


def hashlist(manifest):
    return "".join(f"{manifest[name]}  {name}\n" for name in sorted(manifest)).encode()


def paths():
    for name in FILES:
        path=HERE/name
        yield str(path.relative_to(ROOT)),path
    for path in (STUDY/"__init__.py", STUDY/"operations.py", HERE.parent/"__init__.py",
             *(HERE.parent/"extension"/name for name in ("__init__.py","PROTOCOL.md",
             "external.py","crosscheck.py"))):
        yield str(path.relative_to(ROOT)),path
    yield "README.md",HERE/"REPLAY.md"
    yield "check_files.py",HERE/"check_files.py"
    for name in ("roster.csv","selection.csv","search.csv","screen.json","lock.sha","lock.utc",
                 "extraction.json","transport.json","operational.json","prior_a.csv","cutoff.json"):
        yield "inputs/"+name,STATE/name
    for path in sorted((STATE/"pages").glob("*.json")):
        if not re.fullmatch("[RET][0-9]{2}-[1-5].json",path.name):
            raise ValueError("page path")
        page=json.loads(path.read_bytes())
        for row in page["rows"]:
            if set(row)-{"id","repo","blob","test","strong","weak","literal","excerpt"}:
                raise ValueError("unexpected page content")
        yield "inputs/pages/"+path.name,path
    for row in analyze.prefix(STATE,sp.load_roster(STATE/"roster.csv")):
        path=STATE/"facts"/(row["repo_id"]+".json.gz")
        yield "inputs/facts/"+path.name,path
    for path in sorted((STATE/"choices").glob("*.csv")):
        yield "inputs/choices/"+path.name,path
    for path in sorted(STATS.iterdir()):
        if path.is_file() and (path.suffix==".csv" or path.name in ("summary.json","FINDINGS.md")):
            yield "results/"+path.name,path


def add(z,name,b):
    info=ZipInfo(name)
    info.external_attr=0o644<<16
    z.writestr(info,b,compress_type=ZIP_DEFLATED,compresslevel=6)


def build():
    check_space(STATE)
    roster=analyze.verify_source(STATE)
    total=json.loads((STATS/"summary.json").read_bytes())
    if total["roster"]!=len(roster) or not (STATS/"audit_targets.csv").is_file():
        raise ValueError("run analysis and export replay targets first")
    publication=json.loads((HERE/"publication.json").read_bytes())
    protocol=(HERE/"PROTOCOL.md").read_bytes()
    published=publication["time_utc"]
    earlier=sum(bool(row["finished"]) and row["finished"]<published for row in choices.rows(STATS/"inventory.csv"))
    if (len(protocol)!=publication["bytes"] or sha256(protocol).hexdigest()!=publication["sha256"]
            or earlier!=publication["acquisition_records_before_publication"]
            or len(roster)!=publication["roster"]):
        raise ValueError("protocol or chronology differs")
    file=OUTPUT/"S6_File.zip"
    tmp=file.with_suffix(".part")
    archive={}
    with ZipFile(tmp,"w") as z:
        add(z,"paper/__init__.py",b"")
        archive["paper/__init__.py"]=sha256(b"").hexdigest()
        for name,path in paths():
            if name in archive or path.is_symlink() or not path.is_file():
                raise ValueError("wrong source entry "+name)
            content=path.read_bytes()
            if any(x in content for x in (b"/Users/",b"/private/var/",b"BEGIN PRIVATE KEY",b"ghp_")):
                raise ValueError("local or private content "+name)
            archive[name]=sha256(content).hexdigest()
            add(z,name,content)
        add(z,"SHA256SUMS",hashlist(archive))
    with ZipFile(tmp) as z:
        if len(z.namelist())!=len(archive)+1 or z.testzip():
            raise ValueError("ZIP integrity")
        for name,expected in archive.items():
            if sha256(z.read(name)).hexdigest()!=expected:
                raise ValueError("ZIP verification")
    os.replace(tmp,file)
    print("S6",len(archive),"files plus checksums",file.stat().st_size,"bytes")


def manifest():
    for name in ("Study.pdf","PLOS_ONE/Manuscript.docx","PLOS_ONE/Cover_letter.md",
                  "Vector/Manuscript_Vector.docx","Vector/Cover_letter.md",
                  "Vector/Graphical_entry.docx","Vector/Graphical_abstract.tif","S6_File.zip",
                  "figures/Fig4.tif"):
        if not (OUTPUT/name).is_file():
            raise ValueError(name)
    # Reuse the first five review archives without making another local copy.
    paths=["output/S1_File.zip",*(f"output/Combined/S{i}_File.zip" for i in (2,3,4)),
           "output/Extended/S5_File.zip","output/Expanded/S6_File.zip"]
    known={}
    for rel in ("output/Combined","output/Extended"):
        for line in (STUDY/rel/"REVIEW_SHA256SUMS").read_text().splitlines():
            sha,name=line.split("  ",1)
            if name.endswith("_File.zip"):
                known[name if name.startswith("output/") else rel+"/"+name]=sha
    hashes={name:acquire.ex.file_hash(STUDY/name) for name in paths}
    if any(known.get(name)!=hashes[name] for name in paths[:-1]):
        raise ValueError("changed legacy supplement")
    with ZipFile(STUDY/paths[3]) as s4, ZipFile(STUDY/paths[4]) as s5, ZipFile(STUDY/paths[5]) as s6:
        if (s4.read("transfer.csv")!=s6.read("inputs/choices/transfer.csv")
                or s5.read("S5/Statistics/external/A_scores.csv")!=s6.read("inputs/prior_a.csv")):
            raise ValueError("supplements do not share the same input records")
    (OUTPUT/"SUPPORT_SHA256SUMS").write_bytes(hashlist(hashes))
    files=[p for p in OUTPUT.rglob("*") if p.is_file() and not p.name.startswith(".")
           and p.name!="REVIEW_SHA256SUMS"]
    body=hashlist({str(p.relative_to(OUTPUT)):acquire.ex.file_hash(p) for p in files})
    (OUTPUT/"REVIEW_SHA256SUMS").write_bytes(body)
    print("Review inventory",len(files))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest",action="store_true")
    if p.parse_args().manifest:
        manifest()
    else:
        build()
