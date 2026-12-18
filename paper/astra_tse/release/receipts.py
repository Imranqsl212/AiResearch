"""Check that saved offline transcripts cover both specific exports. No experiments are run."""
from argparse import ArgumentParser
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from ..verify import GROUPS
from .source import ROOT, OUTPUT
from ..distribution.packing import require


def digest(data):
    return sha256(data).hexdigest()


def transcript(raw, names, count):
    data = raw.decode("utf-8")
    require(not re.search(r"(?i)(/users/|/private/|/home/|/tmp/|@|traceback|stopped at host|deferred )", data),
            "private path or unfinished check")
    require(re.findall(r"(?m)^Checking ([a-z]+)$",data)==names,
            "wrong or missing verification stage")
    require(data.startswith(f"{count} distributed files match the root manifest.\n"),
            "manifest count differs")
    require(len(re.findall(r"(?m)^Offline verification complete in [0-9.]+ seconds\.$",data))==1,
            "missing completion record")
    require(not re.search(r"(?m)^FAILED|^ERROR|^FAIL:|^SKIP",data),"unsuccessful test")
    if "tests" in names:
        match = re.findall(r"(?m)^Ran (\d+) tests in [0-9.]+s\n\nOK$",data)
        require(len(match)==1 and int(match[0])>0,"no test count")
        tests = int(match[0])
    else:
        tests = 0
    if "records" in names:
        for required in ("'planned': 3600, 'received': 2670", "Verified 288 addresses",
                         "336 addresses and 28 calibration tables", "72 MessagePack operands"):
            require(required in data,"incomplete record check")
    if "tables" in names:
        require("Reproduced 13 tables from 2,670 release replies" in data,"table reconstruction")
    if "estimates" in names:
        for required in ("Verified 66 exact empirical bootstrap distributions.",
                         "Independent check of 66 exact distributions.",
                         "Verified 360 estimates and 1800 values"):
            require(required in data,"missing estimate evidence")
    if "independent" in names:
        require("No differences in observed choices, transitions or bounds." in data,"scoring differences")
    if "article" in names:
        for required in ("abstract words","evidence files.","All three figure data sets agree."):
            require(required in data,"missing article evidence")
    return tests


def earlier(folder):
    archive = folder/"history"
    raw = (archive/"9af4cb37-review.txt").read_bytes()
    before = (archive/"9af4cb37.SHA256SUMS").read_bytes()
    require(digest(raw)=="16ca25d00cc8f43010753d2f25cb52fdbfc6929641dece4dffd70aa7c576e36b"
            and digest(before)=="9eb9327ddd11bfbdbcf29c25687cd311baa39286ee422eac7802829ac45b7269",
            "changed historical comparison")
    require(transcript(raw,list(GROUPS),398)==107,"wrong historical test run")
    rows = {k:v for v,k in (s.split("  ",1) for s in before.decode().splitlines())}
    require(len(rows)==398,"wrong earlier file inventory")
    return rows


def compare_files(path, old):
    with ZipFile(path) as f:
        data = f.read("SHA256SUMS")
        files = {k:v for v,k in (s.split("  ",1) for s in data.decode().splitlines())}
        require(sorted(f.namelist())==sorted([*files,"SHA256SUMS"]),"unexpected member list")
        require(all(digest(f.read(k))==v for k,v in files.items()),"member mismatch")
    shared = {k for k,v in files.items() if old.get(k)==v}
    require(len(shared)==382 and len(files)==405,"documented overlap")
    require({k for k in old if "/results/" in k or "/checks/" in k}<=shared,
            "earlier results or checks changed")
    return len(files),digest(data)


def audit(folder,require_all=False):
    record = json.loads((folder/"runs.json").read_bytes())
    require(set(record["exports"])=={"study","study-review"},"both exports required")
    old = earlier(folder)
    used = set()
    results = {}
    for name,item in record["exports"].items():
        path = OUTPUT/(name+".zip")
        fingerprint = digest(path.read_bytes())
        require(item["sha256"]==fingerprint and fingerprint+"  "+path.name in
                (OUTPUT/"SHA256SUMS").read_text(encoding="utf-8").splitlines(),"wrong archive")
        count,root = compare_files(path,old)
        require(item["manifest_sha256"]==root,"wrong inner manifest")
        stages = []
        tests = 0
        for part in item["successful_runs"]:
            file = part["transcript"]
            require(re.fullmatch(re.escape(name)+r"-[0-9]+\.txt",file)
                    and file not in used,"transcript must be unique and local")
            used.add(file)
            require(part["exit_code"]==0 and part["stages"],"incomplete run")
            when = datetime.fromisoformat(part["finished_utc"])
            require(when.utcoffset() is not None and when.utcoffset().total_seconds()==0,"expected UTC")
            raw = (folder/file).read_bytes()
            require(part["sha256"]==digest(raw),"changed transcript")
            tests += transcript(raw,part["stages"],count)
            if "tables" in part["stages"]:
                require(b"Built minimum correction curves for 240 installations" in raw,
                        "missing replacement curves")
            if "independent" in part["stages"]:
                require(b"Verified 1,680 nonzero targets and eight control margins" in raw,
                        "missing replacement comparison")
            stages += part["stages"]
        require(stages and set(stages)<=set(GROUPS) and len(stages)==len(set(stages)),
                "missing evidence, unknown or repeated verification stage")
        pending = [s for s in GROUPS if s not in stages]
        require(pending==item["not_verified_in_these_runs"],"inaccurate scope")
        require(not require_all or (not pending and tests>0),"incomplete six-stage replay")
        results[name] = dict(stages=stages,tests=tests,pending=pending)
    require({f.name for f in folder.glob("*.txt")}==used,"unlisted transcript")
    counts = {r["tests"] for r in results.values() if r["tests"]}
    require(len(counts)<=1,"test counts differ")
    return results


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("folder",nargs="?",type=Path,default=ROOT/"review"/"verification")
    p.add_argument("--require-all",action="store_true",help="require every stage in both copies")
    args = p.parse_args()
    results = audit(args.folder,args.require_all)
    print("Previous review run had 107 tests. Each export preserves 382 of its 398 files.")
    for name,report in results.items():
        print(name,"verified stages",", ".join(report["stages"]))
        print(report["tests"],"tests in these records. Omitted stages",", ".join(report["pending"]) or "none")


if __name__=="__main__":
    main()
