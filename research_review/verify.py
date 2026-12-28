"""Offline checks of preserved evidence, design, synthetic analysis and V2 distribution.

No retrieval, target execution, inference, approval, submission or archive updates.
Run with Python 3.11.18, a local C++17 compiler and SDK.
"""
import csv
from hashlib import file_digest,sha256
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
PUBLIC=HERE/"v2"
OLD=ROOT/"author_review"
GH=OLD/"github"
XQ=ROOT/"paper/xq6eu_tse"
sys.path.insert(0,str(PUBLIC))
import build
import approval
import check_public as c


def require(ok,why):
    if not ok:
        raise ValueError(why)


def digest(path):
    with path.open("rb") as f:
        return file_digest(f,"sha256").hexdigest()


def rows(path):
    with path.open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))


def run(path,*args,cwd=ROOT):
    path=Path(path)
    print(">",path.relative_to(ROOT) if path.is_relative_to(ROOT) else path.name,*args,
          flush=True)
    subprocess.run([sys.executable,"-ISB",str(path),*map(str,args)],cwd=cwd,check=True)


def preserved():
    entries=(OLD/"SHA256SUMS").read_text().splitlines()
    accounted=set()
    for row in entries:
        sha,name=row.split("  ",1)
        require(name not in accounted and digest(OLD/name)==sha,"historical author file "+name)
        accounted.add(name)
    require(len(accounted)==120,"author review inventory")
    print("PASS 120 earlier author files")
    legacy={
        "OSF-A-Executable-v2":"927b491941896e88e8c8ceb7e71accc22467d203d5e9c2bb5b64977ae95aa874",
        "GitHub-2027-UNFILED":"2c07eb839d9d9c4f74c388c037af0ba5298a0b39d8262fdf530c5175488e2387",
        "GitHub-OSF-UNFILED":"08ee0a10dcac017b70ac9a08cdeb4bf907959eff0fdc1ab7ddcdacfc9c96f66e",
        "OSF-A":"071520f8f692b3c9779a40899f1297f5e63b46d54a6a16de672a322cb19cd208",
        "OSF-A-Executable":"a5555bc77328facf219ffc52dade8cde080b6a4d37840a9ca3593873ff3edd82"}
    for name,sha in legacy.items():
        parent=ROOT/"output/review"
        path=parent/(name+".zip")
        if not path.exists():
            print("Optional previous local archive absent",path.name)
            continue
        require(digest(path)==sha,"changed earlier archive "+name)
        with ZipFile(path) as z:
            require(z.testzip() is None,"broken earlier archive "+name)
            if name in ("OSF-A","OSF-A-Executable","OSF-A-Executable-v2") and (parent/name).is_dir():
                require(all(p.startswith(name+"/") and (parent/p).read_bytes()==z.read(p)
                            for p in z.namelist()),"previous extracted file "+name)
        print("PASS preserved",path.name)
    run(XQ/"bundle.py")
    if (XQ/"output/review/XQ6EU-review.zip").exists():
        run(XQ/"bundle.py","--zip")
    run(XQ/"recount.py")
    res=XQ/"results"
    main=[r for r in rows(res/"coverage.csv") if r["mode"]=="main"]
    require(len(main)==3 and {r["profile"] for r in main}=={"olmo","rnj","gemma"} and
            all(r["completed"]==r["valid"]==r["planned"]=="2076" for r in main),"XQ coverage")
    primary=c.read((res/"summary.json").read_bytes())["primary"]
    for k,v in dict(n=30,exact_delta="-3/400",exact_low="-21/1600",exact_high="-7/3600",
                    wins=7,losses=14,ties=9,left="hidden",right="stated").items():
        require(primary[k]==v,"XQ primary "+k)
    panel={r["arm"]:float(r["risk_pct"]) for r in rows(res/"risks.csv") if r["profile"]=="panel"}
    require(abs(panel["hidden"]-205/6)<1e-8 and abs(panel["stated"]-419/12)<1e-8,"XQ risks")
    controls=[r for r in rows(res/"controls.csv") if (r["profile"],r["arm"],r["margin"],
              r["target"])==("rnj","copy","letter","B")]
    require(len(controls)==1 and (controls[0]["correct"],controls[0]["scheduled"],
            controls[0]["at_threshold"])==("81","120","False"),"Rnj control")
    print("PASS historical 6228, negative contrast and Rnj failed control")


def check_context_record(record,row,bib):
    """Check all bylines, pages and publication types against retained registry fields."""
    fields=record["fields"]
    doi=row["doi"]
    if row["key"]=="collapse":
        authors=[r["name"] for r in fields["creators"]]
        require(fields["doi"].casefold()==doi.casefold()
                and record["source"]=="https://api.datacite.org/dois/"+doi
                and row["primary_url"]==fields["url"]+"v1"
                and fields["titles"]==[{"title":row["title"]}]
                and fields["publicationYear"]==int(row["year"])
                and fields["publisher"]==bib["archivePrefix"]=="arXiv"
                and doi.endswith(bib["eprint"]) and "booktitle" not in bib and "pages" not in bib,
                "arXiv identity")
    else:
        authors=[a["family"]+", "+a["given"] for a in fields["author"]]
        require(record["source"]=="https://api.crossref.org/works/"+doi
                and fields["DOI"]==doi and fields["type"]=="proceedings-article"
                and fields["title"]==[row["title"]] and not fields["subtitle"]
                and fields["container-title"]==[bib["booktitle"]]
                and fields["issued"]["date-parts"][0][0]==int(row["year"])
                and fields["page"].replace("-","--")==bib["pages"]
                and fields["publisher"]==bib["publisher"], "proceedings identity "+row["key"])
    require(authors==row["authors"].split(" | ") and record["key"]==row["key"],
            "registry author order "+row["key"])


def citations():
    records=rows(HERE/"RELATED_WORK_MATRIX.csv")
    contents=(HERE/"verified_references.bib").read_text()
    blocks=re.findall(r"^@\w+\{([A-Za-z0-9]+),\n(.*?)^\}",contents,re.M|re.S)
    refs=dict(blocks)
    # Preserve both earlier sets byte for byte, independently of the new records.
    for name,n,h in (("RELATED_WORK_MATRIX.csv",30,"ec0d89862bad362ccaf036d3aceebdc50550d5dbeffcab2cf08e7f4789022096"),
                     ("verified_references.bib",308,"a27c0438963244d09b80c1c5369adbd18832b92e940a34bbf699026b47b5d71d")):
        require(sha256(b"".join((HERE/name).read_bytes().splitlines(keepends=True)[:n])).hexdigest()==h,
                "prior 29 papers changed "+name)
    evidence=HERE/"context_metadata.jsonl"
    require(digest(evidence)=="f71a3aaf0d3a384b25d402650b36b5e04ca3f9a6ae5bc9087303058b11d6e501",
            "changed metadata")
    context={r["key"]:r for r in map(json.loads,evidence.read_text(encoding="utf8").splitlines())}
    require(set(context)=={"duplication","mbupp","orchid","collapse"},"context evidence")
    supplement={"vOne","rubrics","acceptance","spoilers"}
    earlier=[r for r in records if r["key"] not in context]
    require(len(earlier)==29 and sum(r["status"]=="Published" for r in earlier)==25,"earlier review")
    prior=[r for r in earlier if r["key"] not in supplement]
    require(len(prior)==len({r["key"] for r in prior})==25 and
            sum(r["status"]=="Published" for r in prior)==22, "original comparison set")
    require(len(refs)==len(blocks)==len(records)==len({r["key"] for r in records})==33
            and supplement | set(context) <= set(refs), "citation count or duplicates")
    require({r["key"] for r in records if r["status"]=="Preprint version consulted"}
            == {"codePair","retrace","trae","spoilers","collapse"} and
            sum(r["status"]=="Published" for r in records)==28, "version counts")
    for identity in ("title","doi","primary_url"):
        entries=[r[identity].strip().casefold() for r in records if r[identity]]
        require(len(entries)==len(set(entries)),"duplicate "+identity)
    for row in records:
        ref=refs[row["key"]]
        values=dict(re.findall(r"^\s*(\w+) = \{(.*)\},?$",ref,re.M))
        def clean(t):
            return t.replace("{","").replace("}","").replace("“","``").replace("”","''")
        require(all(v.strip() for k,v in row.items() if k!="doi"),row["key"]+" incomplete")
        require(row["primary_url"].startswith("https://") and
                values["url"] in (row["primary_url"],"https://doi.org/"+row["doi"]) and
                clean(values["title"])==clean(row["title"]) and
                clean(values["author"])==row["authors"].replace(" | "," and ") and
                values["year"]==row["year"] and values.get("doi","")==row["doi"],
                "citation mismatch "+row["key"])
        if row["key"] in context:
            check_context_record(context[row["key"]],row,values)
    print("PASS 25 original + 4 follow-up + 4 context papers with registry fields (offline)")


def delivery():
    release=c.read((PUBLIC/"release.json").read_bytes())
    files=build.packet()
    require(build.release(files)==release,"release drift")
    schema=HERE/"osf_schema_v4.json"
    with TemporaryDirectory(prefix="issue-contrast-verify-") as d:
        tmp=Path(d)
        for name in ("first","second"):
            run(PUBLIC/"build.py","--out",tmp/name)
            require(digest(tmp/(name+".zip"))==release["author_archive_sha256"],"ZIP drift")
        doc=tmp/build.KIT
        with ZipFile(tmp/"first.zip") as z:
            expected={doc.name+"/"+k:content for k,content in files.items()}
            require(sorted(z.namelist())==sorted(expected) and
                    all(z.read(k)==v for k,v in expected.items()),"author ZIP contents")
            z.extractall(tmp)
        template,public=approval.audit(doc)
        run(doc/"approval.py",cwd=doc)
        run(doc/"check_public.py",doc/"UPLOAD_ONLY",template["index_sha256"],
            "--schema",schema,cwd=doc)
        target=tmp/"unpacked"
        for name in c.SLOTS.values():
            with ZipFile(doc/"UPLOAD_ONLY"/name) as z:
                z.extractall(target)
        require(all((target/k).read_bytes()==v for k,v in public.items()),"extraction")
        run(target/"research_review/v2/test_public.py","-q",cwd=target)
        run(target/"research_review/power/test_power.py","-q",cwd=target)
        run(target/"research_review/power/study.py","--verify","--workers","2",cwd=target)
        run(target/"research_review/power/enumerate_reference.py",cwd=target)
        print("PASS two reproducible builds, clean extraction, offline public recalc")
    if build.DEFAULT.exists():
        approval.audit(build.DEFAULT)
        require(all((build.DEFAULT/k).read_bytes()==v for k,v in files.items()),"local delivery")
    archive=build.DEFAULT.with_suffix(".zip")
    if archive.exists():
        require(digest(archive)==release["author_archive_sha256"],"local author ZIP")


def main():
    require(sys.implementation.name=="cpython" and sys.version_info[:3]==(3,11,18),
            "use the proposed CPython 3.11.18")
    preserved()
    citations()
    for md in HERE.rglob("*.md"):
        for link in re.findall(r"\]\(([^)]+)\)",md.read_text()):
            require(link.startswith("https://") or (md.parent/link.split("#")[0]).exists(),
                    f"unresolved local link {md.name} {link}")
    print("PASS local research document links")
    subprocess.run([sys.executable,"-ISB","-m","unittest","discover","-s",
                    "author_review/github/registration","-p","test_*.py","-q"],cwd=ROOT,check=True)
    run(GH/"accelerated/test_accelerated.py","-q")
    for base in (GH/"filing_a",GH/"no_experts",PUBLIC):
        for name in ("test_public.py","test_packet.py"):
            run(base/name,"-q")
    delivery()
    run(HERE/"kg/test_kg.py","-q")
    run(HERE/"test_position_alias.py","-q")
    run(HERE/"test_rnj_feasibility.py","-q")
    run(HERE/"scope_proposal/test_proposal.py","-q")
    run(HERE/"pytest_lab/test_lab.py","-q")
    run(HERE/"pytest_lab/test_mutable.py","-q")
    run(HERE/"pytest_lab/test_joined.py","-q")
    run(HERE/"pytest_lab/test_information.py","-q")
    run(HERE/"pytest_lab/test_alignment.py","-q")
    run(HERE/"test_stopping_width.py","-q")
    run(HERE/"test_inventory_lab.py","-q")
    run(HERE/"test_token_lab.py","-q")
    run(HERE/"test_census_risk.py","-q")
    run(HERE/"test_response_lab.py","-q")
    print("PASS offline verification. UNFILED. Technical checks do not attest author approval.")


if __name__=="__main__":
    main()
