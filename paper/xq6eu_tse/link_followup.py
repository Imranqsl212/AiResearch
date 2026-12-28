"""A small independent transport check for six public link targets.

Only upstream HEAD timeouts, unavailable methods and transient 503s are in
scope. No login, bypass, downgrade or retry of denied requests. Opt in to GET
with --measure. No body, cookie or redirect path is recorded.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
import time
from urllib.parse import urlsplit

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from doc_links import RECEIPT, url
from records import HERE, decode, instant, require, wire

RESULT = HERE/"evidence/doc_get.jsonl"
LINKS = (
    "https://doi.org/10.1038/s41467-025-67998-6",
    "https://link.springer.com/book/10.1007/978-1-4757-4286-2",
    "https://ollama.com/library/olmo-3:7b-think",
    "https://www.cs.tufts.edu/comp/150FP/archive/bill-mckeeman/DifferentailTesting.pdf",
    "https://www.microsoft.com/en-us/research/wp-content/uploads/2018/01/1703.03539.pdf",
    "https://www.nature.com/articles/s41467-025-67998-6",
)
MAX_BYTES = 2**21

def targets():
    initial = list(map(decode, RECEIPT.read_bytes().splitlines()))
    sample = [r for r in initial if r.get("status") in {0,405,503}]
    require(tuple(url(x["url"]) for x in sample) == LINKS, "follow-up scope")
    return sample

def get(address):
    require(address in LINKS, "unexpected link")
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    p = subprocess.run(["/usr/bin/curl","-q","--silent","--location","--max-redirs","5",
        "--proto","=https","--proto-redir","=https","--connect-timeout","15",
        "--max-time","45","--range","0-8191","--max-filesize",str(MAX_BYTES),
        "--write-out","\n%{http_code} %{num_redirects} %{url_effective}",address],
        capture_output=True,timeout=50)
    body, _, result = p.stdout.rpartition(b"\n")
    status,n,final = result.decode("ascii").split(" ",2)
    snippet = body[:8192].strip().lower()
    kind = ("empty" if not snippet else "pdf" if snippet.startswith(b"%pdf-") else
            "html" if b"<html" in snippet else "other")
    if any(term in snippet for term in [b"just a moment",b"captcha",b"access denied",
                                       b"verify you are human",b"checking your browser"]):
        kind = "interstitial"
    return dict(url=address,at=stamp,status=int(status),exit=p.returncode,redirects=int(n),
                host=urlsplit(final).hostname,bytes=len(body),prefix=kind)

def measure(path):
    limited=set()
    with path.open("xb") as f:
        for item in targets():
            address=item["url"]
            if {item["final_host"],urlsplit(address).hostname} & limited:
                record=dict(url=address,skip="host pause")
            else:
                record=get(address)
                if record["status"] in {403,429}:
                    limited.add(record["host"])
                time.sleep(1)
            f.write(wire(record)+b"\n")
            f.flush()
            print(record,flush=True)

def check(path):
    rows=list(map(decode,path.read_bytes().splitlines()))
    seen=0
    limited=set()
    last=None
    for prior, row in zip(targets(),rows,strict=True):
        addr=prior["url"]
        require(row["url"]==addr,"follow-up URL")
        if {prior["final_host"],urlsplit(addr).hostname} & limited:
            require(row==dict(url=addr,skip="host pause"),"expected pause")
            continue
        t=instant(row["at"])
        require(instant(prior["at"])<t and (last is None or last<=t),"follow-up date")
        last=t
        require(0<=row["status"]<600 and 0<=row["redirects"]<=5 and 0<=row["exit"]<=255 and
                0<=row["bytes"]<=MAX_BYTES and type(row["host"]) is str and
                row["prefix"] in {"empty","pdf","html","interstitial","other"} and
                (row["bytes"]==0)==(row["prefix"]=="empty"),"GET evidence")
        if row["status"] in {403,429}:
            limited.add(row["host"])
        if (row["status"] in {200,206} and not row["exit"] and
            row["prefix"]==("pdf" if addr.endswith(".pdf") else "html")):
            seen+=1
    return seen

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--measure",type=Path,help="new unused destination for six public requests")
    args=parser.parse_args()
    if args.measure:
        measure(args.measure)
    print(check(args.measure or RESULT),"of",len(LINKS),"additional transport checks with expected prefix.")
