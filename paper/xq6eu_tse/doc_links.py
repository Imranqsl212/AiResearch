"""Check links in the review packet. Network access requires --measure.

Reconcile every inline link in the included Markdown, the two TeX sources and
the generated welcome note. Strip web fragments for the HTTP transport only.
The frozen pre-existing documents are checked without editing their links.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re
import sys
import time
from urllib.parse import unquote, urldefrag, urlsplit

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from bundle import WELCOME, PAGE, LIST, SUMS, checked_path
from inventory import inputs
from records import HERE, ROOT, decode, instant, render, require, tabulate, wire
from references_check import check_public

RECEIPT = HERE/"evidence/doc_links.jsonl"
ALLOWED = set("""
abhikrc.com aclanthology.org api.github.com api.osf.io arxiv.org bemlar.ism.ac.jp
creativecommons.org cs.brown.edu developers.google.com dictdiffer.readthedocs.io
discovery.ucl.ac.uk docs.celeryq.dev docs.github.com docs.ollama.com docs.python.org
doi.org github.com gousios.org huggingface.co journals.ieeeauthorcenter.ieee.org journals.plos.org
link.springer.com ollama.com openreview.net osf.io pmc.ncbi.nlm.nih.gov proceedings.iclr.cc
people.csail.mit.edu research.tudelft.nl proceedings.neurips.cc pubmed.ncbi.nlm.nih.gov pypi.org software-lab.org valerio-terragni.github.io
www.computer.org www.cs.tufts.edu www.doc.ic.ac.uk www.eecs.yorku.ca www.microsoft.com
www.nature.com mgnmtn.github.io orbilu.uni.lu jmlr.org proceedings.mlr.press neurips.cc
""".split())
LOCAL = re.compile(r"\]\(([^)\s]+)\)")
WEB = re.compile(r"https://[^\s)\]<>{}]+")
TEX = re.compile(r"\\(?:url|href)\{([^}]+)\}")


def documents():
    yield ROOT/"START_HERE.md", WELCOME.decode("utf8"), "entry"
    for name in LIST.read_text(encoding="utf8").splitlines():
        if name.endswith(".md"):
            item = checked_path(ROOT, (HERE/name).relative_to(ROOT).as_posix())
            yield item, item.read_text(encoding="utf8"), "review"
    for name in ("manuscript.tex", "appendix.tex"):
        yield HERE/name, (HERE/name).read_text(encoding="utf8"), "tex"
    for name in inputs():
        if name.endswith(".md"):
            yield ROOT/name, (ROOT/name).read_text(encoding="utf8"), "earlier"


def url(target):
    z = urlsplit(target)
    require(z.scheme == "https" and z.netloc in ALLOWED and not z.username and
            not z.password and target.isascii() and all(c.isprintable() for c in target), "URL "+target)
    return urldefrag(target).url


def inventory():
    external = defaultdict(Counter)
    local = []
    for doc, text, scope in documents():
        name = doc.relative_to(ROOT).as_posix()
        for line, body in enumerate(text.splitlines(), 1):
            links = TEX.findall(body) if scope == "tex" else LOCAL.findall(body)
            raw = WEB.findall(body)
            for target in links:
                item = urlsplit(target)
                if item.scheme:
                    require(target in raw, "web link parsing "+target)
                else:
                    require(not item.netloc and item.path and not item.query and not item.fragment and
                            not item.path.startswith("/"), "absolute or non-file link "+target)
                    path = (doc.parent / unquote(item.path)).resolve()
                    require(path.is_relative_to(ROOT), "external local link "+target)
                    local.append((name, line, path.relative_to(ROOT).as_posix()))
            require(len(raw) == body.count("https://") and "http://" not in body, "unparsed link "+name)
            for target in raw:
                external[url(target)][scope] += 1
    return local, dict(sorted(external.items()))


def validate_files(local):
    public = set(inputs()) | {(HERE/k).relative_to(ROOT).as_posix() for k in
                             LIST.read_text(encoding="utf8").splitlines()}
    special = {SUMS.relative_to(ROOT).as_posix(), PAGE.relative_to(ROOT).as_posix(),
               "START_HERE.md", "SHA256SUMS"}
    for source, line, dest in local:
        require(source in public | special and dest in public | special,
                f"link outside packet {source} L{line} -> {dest}")
        if dest not in special:
            checked_path(ROOT, dest)
    print("Packet references:", len(local), "local paths to", len({r[2] for r in local}), "files")


def measure(addresses, dest):
    require(not dest.exists(), "new measurement path needed")
    limited = set()
    with dest.open("xb") as f:
        for i, address in enumerate(addresses, 1):
            host = urlsplit(address).netloc
            if host in limited:
                event = dict(url=address, skipped="rate limit")
            else:
                event = dict(url=address, **check_public("documentation", "source", url(address), None))
                if event["status"] == 429:
                    limited.add(host)
                time.sleep(1)
            f.write(wire(event)+b"\n")
            f.flush()
            print(i, host, event.get("status","skipped"), flush=True)


def compare(web, source):
    rows = list(map(decode, source.read_bytes().splitlines()))
    found = []
    limited = set()
    prev = None
    # Keep attempts in time order when a later literature pass adds new URLs.
    require(len(rows) == len(web) and {r["url"] for r in rows} == set(web),
            "missing, unexpected or repeated address")
    for r in rows:
        key = r["url"]
        host = urlsplit(key).netloc
        if host in limited:
            require(r.get("skipped") == "rate limit", "service pause")
        else:
            stamp = instant(r["at"])
            require((prev is None or stamp >= prev) and 0 <= r["status"] < 600 and
                    0 <= r["redirects"] <= 5 and type(r["exit"]) is int, "invalid link receipt")
            prev = stamp
            if r["status"] == 429:
                limited.add(host)
        result = ("skipped" if "skipped" in r else
                  "2xx" if not r["exit"] and 200 <= r["status"] < 300 else "inconclusive")
        counts = web[key]
        found.append(dict(url=key, review=counts["review"], tex=counts["tex"], entry=counts["entry"],
                          earlier=counts["earlier"], http=r.get("status"), exit=r.get("exit"),
                          redirects=r.get("redirects"), result=result))
    return sorted(found, key=lambda row: row["url"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--measure", type=Path, help="HEAD only, new JSONL path")
    action.add_argument("--list", action="store_true")
    action.add_argument("--write", action="store_true")
    args = parser.parse_args()
    local, web = inventory()
    if args.list:
        print("Targets", len(local), len(web))
    elif args.measure:
        measure(web, args.measure)
    else:
        # Later verification stages refer to this table while creating their
        # own files. Check local targets after the entire packet exists.
        if not args.write:
            validate_files(local)
        output = compare(web, RECEIPT)
        render(HERE/"results/doc_links.csv", tabulate(output), args.write)
        print("Web HEAD observations", dict(Counter(r["result"] for r in output)))
