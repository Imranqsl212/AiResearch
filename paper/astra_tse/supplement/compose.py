"""Assemble and verify the indexed supplement from the saved study."""
from argparse import ArgumentParser
from dataclasses import asdict
from hashlib import sha256
from itertools import groupby
import json
import re

from . import buffer, callers, comparison, decision, followup, outcomes, reproduction, sensitivity, setup, transfer, usage
from .model import HERE, Page, data_digest, index_by_key, markdown, require, text_file


def contents():
    sections = [setup.pages(), outcomes.pages(), comparison.pages()+[followup.two(),followup.pooled()],
                decision.pages(),sensitivity.pages()+[followup.strings()],
                callers.pages()+[followup.selection()],transfer.pages(),reproduction.pages(),usage.pages()+[buffer.page()]]
    numbered = [page for group in sections for page in group]
    first = Page("contents","Contents  /  1 of 3",text_file("metadata.json")["title"],
                 "Start here for the sampling frame, prompts and decisions. The next two "
                 "contents pages link to the analysis and to the executable evidence.",[])
    second = Page("contents-more","Contents  /  2 of 3","Decision rules and sensitivity",
                  "These pages track how a result changes with the information supplied "
                  "to a downstream tool and the unit used to count a success.",[])
    third = Page("contents-last","Contents  /  3 of 3","Source files, callers and reproduction",
                 "Find the offline commands and the follow-up on tests shipped with libraries.",[])
    first.link("Continue",[(second.key,second.title),(third.key,third.title)])
    for n,(section,pages) in enumerate(groupby(numbered,lambda p: p.section)):
        target = first if n < 2 else second if n < 5 else third
        target.link(section,[(page.key,page.title) for page in pages])
    first.note("File paths in footers start at paper/astra_tse. A path beginning with two "
               "dots starts in the parent paper directory. Each Contents link returns to "
               "the index for that page.")
    return [first,second,third,*numbered]


def links(page):
    return [key for b in page.blocks if b["kind"]=="links" for key,_ in b["entries"]]


def ancestors(pages):
    return {entry:key for key in (0,1,2) for entry in links(pages[key])}


def encoded(data):
    return (json.dumps(data,sort_keys=True,ensure_ascii=False,indent=2)+"\n").encode("utf-8")


def assemble(pages):
    index = index_by_key(pages)
    require(all(re.fullmatch(r"[a-z0-9-]+",key) for key in index), "portable identifiers")
    require(links(pages[0])+links(pages[1])+links(pages[2]) == list(index)[1:], "contents coverage and order")
    require(len({page.title for page in pages})==len(pages), "duplicate title")
    sources = {}
    on_page = {}
    for p in pages:
        require(p.blocks and p.lead and (p.sources or links(p)),p.key)
        for src in p.sources:
            if src not in sources:
                sources[src] = data_digest(src)
        tabs = [b for b in p.blocks if b["kind"]=="table"]
        on_page[p.key] = dict(label=index[p.key],title=p.title,section=p.section,
            record_sha256=sha256(encoded(asdict(p))).hexdigest(),sources=p.sources,
            tables=[dict(title=b["title"],columns=b["header"],rows=len(b["rows"])) for b in tabs])
    raw = markdown(pages).encode("utf-8")
    record = dict(pages=on_page,sequence=list(index),evidence_sha256=sources,
                  markdown_sha256=sha256(raw).hexdigest())
    return {HERE/"guide.md":raw, HERE/"index.json":encoded(record)}


def verify(pages,write=False):
    files = assemble(pages)
    for path,data in files.items():
        if write:
            path.write_bytes(data)
        require(path.read_bytes()==data,"regenerate "+path.name)
    book = json.loads(files[HERE/"index.json"])
    print(len(book["pages"]),"pages,",sum(len(p["tables"]) for p in book["pages"].values()),
          "tables,",len(book["evidence_sha256"]),"evidence files.")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    verify(contents(),parser.parse_args().write)
