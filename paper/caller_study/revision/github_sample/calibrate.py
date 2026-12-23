"""Check the snapshot reader on earlier, excluded projects. No new sample cases."""
import argparse
import csv
import json
from pathlib import Path
from . import acquire
from .layout import grouped
from collections import Counter

def main(work,original):
    with (original/"inventory.csv").open() as f:
        roster={r["repo"]:r for r in csv.DictReader(f)}
    index=json.loads((original/"index.json").read_bytes())
    with (original/"A_projects.csv").open() as f:
        first={r["repo"]:r for r in csv.DictReader(f)}
    for n,repo in enumerate(("colin-b/pytest_httpx","encode/httpx")):
        row=dict(repo=repo,repo_id="control"+str(n))
        ref="HEAD" if not n else roster[repo]["commit"]
        result=acquire.scan(work,row,ref,6 if n else 0)
        print(repo,result["status"],result["attempts"],flush=True)
        if result["status"]!="ok":
            raise ValueError("Unavailable control")
        data=result["facts"]
        if not n:
            continue
        if data["coverage"]["tests"]["sha256"]!=roster[repo]["sources_sha256"]:
            raise ValueError("test files changed")
        if any(sorted(data[k])!=index[repo][k] for k in "AB"):
            raise ValueError("fixture set")
        counts=Counter(k for f in data["files"] for p,_,_,_,k in f["sites"] if p=="A")
        _,s=grouped(data["A"],counts)
        if any(str(s[k])!=v for k,v in first[repo].items() if k!="repo" and v):
            raise ValueError("score changed")
        print("Matched both panels, source hashes and earlier A results for",repo,ref,flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    p.add_argument("original",type=Path)
    a=p.parse_args()
    main(a.work,a.original)
