"""Validate citations, titles, source URLs and an opt-in public HTTP availability check."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.parse import urlsplit

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from bibliography import DOIS, PRIMARY, bibtex, endpoint, metadata, read
from records import HERE, decode, require, wire

SNAPSHOT = HERE/"evidence/links.jsonl"
GUIDANCE = {
    "author_center": "https://journals.ieeeauthorcenter.ieee.org/become-an-ieee-journal-author/publishing-ethics/guidelines-and-policies/submission-and-peer-review-policies/",
    "computer_society": "https://www.computer.org/publications/author-resources"
}


def cite_keys(s):
    result = set()
    for keys in re.findall(r"\\cite\{([^{}]+)\}",s):
        result.update(x.strip() for x in keys.split(","))
    return result


def bibliography():
    entries = read()
    require(set(entries) == set(PRIMARY), "bibliography inventory")
    source = (HERE/"manuscript.tex").read_text(encoding="utf8")
    require(cite_keys(source) == set(entries), "uncited or unknown work")
    require(r"\bibliographystyle{IEEEtran}" in source and r"\bibliography{references}" in source,
            "bibliography style")
    bibliography = (HERE/"references.bib").read_text(encoding="utf8")
    require(bibliography == "\n".join(bibtex(k,r) for k,r in sorted(entries.items())), "stale BibTeX")
    for k, r in entries.items():
        require(urlsplit(r["source"]).scheme == "https", k + " protocol")
    return entries


def urls():
    for key,u in sorted({**PRIMARY,**GUIDANCE}.items()):
        yield key, "source", u
    for key in sorted(DOIS):
        yield key, "registry", endpoint(key)


def check_public(k, mode, url, expected):
    start = datetime.now(timezone.utc).isoformat(timespec="seconds")
    args = ["/usr/bin/curl", "-q", "--proto", "=https", "--proto-redir", "=https",
            "--silent", "--max-time", "22", "--connect-timeout", "10", "--max-redirs", "5"]
    if mode == "registry":
        p = subprocess.run([*args, "--fail", "--max-filesize", "1048576",url], capture_output=True,
                           timeout=30, check=False)
        ok = False
        if not p.returncode:
            try:
                ok = expected == metadata(k,p.stdout)
            except (ValueError,KeyError,IndexError,TypeError):
                pass
        return dict(at=start, exit=p.returncode, matched=ok)
    # HEAD only. No snapshots of publisher material, cookies, or redirect query strings.
    p = subprocess.run([*args,"--location", "--head","--output","/dev/null",
                        "--write-out","%{http_code} %{num_redirects} %{url_effective}",url],
                       capture_output=True, text=True, timeout=30, check=False)
    c, redirects, final = p.stdout.split(" ",2)
    return dict(at=start, exit=p.returncode, status=int(c), redirects=int(redirects),
                final_host=urlsplit(final).hostname)


def fetch(entries, path):
    require(not path.exists(), "choose a new file for network observations")
    with path.open("xb") as out:
        for k,mode,url in urls():
            row = dict(key=k, kind=mode, url=url, **check_public(k,mode,url, entries.get(k)))
            out.write(wire(row)+b"\n")
            out.flush()
            print(k, mode, row.get("status", row.get("matched")), flush=True)
            time.sleep(1)


def check(entries, path):
    rows = [decode(s) for s in path.read_bytes().splitlines()]
    needs_review = {}
    # Additional records are appended. Compare the full set of keyed URLs,
    # preserving the earlier observations in their original byte order.
    expected = set(urls())
    require(len(rows)==len(expected)==len(list(urls())) and
            {(r["key"],r["kind"],r["url"]) for r in rows}==expected,
            "missing, changed or repeated publication link")
    for row in rows:
        k, mode = row["key"], row["kind"]
        if mode == "registry":
            require(k in entries and row["matched"] is True and row["exit"]==0, "registry " + k)
        elif row["exit"] or not 200 <= row["status"] < 300:
            needs_review[k] = (row["status"],row["exit"])
    print("OK: all", len(entries),"works cited,",len(DOIS),"registry checks. Source HEAD status",
          dict(Counter(r["status"] for r in rows if r["kind"]=="source")))
    if needs_review:
        print("Inconclusive HEAD results (HTTP, curl exit):",needs_review)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--measure",action="store_true")
    p.add_argument("--evidence",type=Path)
    a = p.parse_args()
    parsed = bibliography()
    if a.measure:
        require(a.evidence is not None, "an unused --evidence path is required")
        fetch(parsed, a.evidence)
    check(parsed, a.evidence or SNAPSHOT)
