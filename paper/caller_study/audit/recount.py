"""Optional result-blind recount of the release panel. No answers in the task key."""
import argparse
import csv
from collections import defaultdict
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo

from ..design import HERE,ABC,releases
from ..ledger import audit,ARCHIVE
from ..guard import check
from ..transport import encode,sha

PACKET = HERE/"audit/check-replication.zip"
COLS = ["profile","received","valid","keep","change","high","low","repeated","direct_four","inferred_four"]


def aliases():
    return {f:"P"+str(i+1) for i,f in enumerate(sorted(ABC,key=lambda f:sha(("recount"+f).encode())))}


def output():
    raw = {job.key:b for job,a,b in audit(ARCHIVE) if job.stage=="release"}
    questions,answers = [],[]
    names = aliases()
    for x in sorted(releases(),key=lambda v:v.uid):
        m = x.meta
        questions.append(dict(uid=x.uid,site=m["case"],label_map=m["flip"],installed=m["values"][m["start"]],
                              prompt=x.message))
        for f,p in sorted(names.items()):
            b = raw.get("release."+f+"."+x.uid)
            r = b.get("result") if b else None
            status = "unstarted" if b is None else b["reason"] if r is None else "received"
            answers.append(dict(profile=p,uid=x.uid,status=status,
                                finish=r["finish"] if r else None,raw=r["reply"] if r else None))
    check(len(questions)==600 and len(answers)==1800,"recount size")
    content = {"README.ru.md":(HERE/"audit/replication.ru.md").read_bytes(),
               "messages.jsonl":b"".join(encode(q)+b"\n" for q in questions),
               "replies.jsonl":b"".join(encode(a)+b"\n" for a in answers)}
    content["SHA256SUMS"] = "".join(f"{sha(v)}  {k}\n" for k,v in content.items()).encode()
    buf = BytesIO()
    with ZipFile(buf,"w") as archive:
        for k,v in content.items():
            archive.writestr(ZipInfo(k),v,compress_type=ZIP_DEFLATED,compresslevel=9)
    return buf.getvalue()


def compare(path):
    expected = json.loads((HERE/"results/summary.json").read_bytes())["profiles"]
    names = {label:f for f,label in aliases().items()}
    check(path.stat().st_size<8192,"file size")
    differences = []
    with path.open(encoding="utf-8-sig",newline="") as f:
        rows = csv.reader(f,strict=True)
        check(next(rows)==COLS,"column names")
        for row in rows:
            check(len(row)==len(COLS) and row[0] in names,"profile or row")
            check(all(x.isdecimal() and len(x)<4 for x in row[1:]),"invalid count")
            release = expected[names.pop(row[0])]["release"]
            s = release["scores"]
            truth = (release["received"],release["usable"],s["keep"],s["change"],s["high"],s["low"],
                     s["inference_same"],s["orders_four"],s["inference_four"])
            differences.extend((row[0],k) for k,a,b in zip(COLS[1:],row[1:],truth,strict=True) if int(a)!=b)
    check(not names,"missing profiles")
    return differences


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    cli.add_argument("--csv",type=Path)
    opts = cli.parse_args()
    if opts.csv:
        mismatches = compare(opts.csv)
        print("CSV disagreement cells",mismatches)
        raise SystemExit(bool(mismatches))
    data = output()
    if opts.write and not PACKET.exists():
        PACKET.write_bytes(data)
    check(PACKET.read_bytes()==data,"changed packet")
    print("Internal packaging check only",sha(data))
