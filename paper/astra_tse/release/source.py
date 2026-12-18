"""Package and independently compile the short IEEEtran sources on an empty path."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from ..distribution.bundle import OUTPUT, export, identity_terms, scan
from ..distribution.packing import (ROOT, inventory, key, package, require,
                                    save_or_compare, unpack)

HERE = Path(__file__).resolve().parent
TEXT = ROOT/"text"
PLOTS = ("decision", "breakdown", "tradeoff")
SOURCES = {"article": "sources.zip", "review": "sources-review.zip"}


def read_edition(name):
    meta = json.loads((TEXT/"metadata.json").read_bytes())
    src = name+".tex"
    items = {src: (TEXT/src).read_bytes(),
             "VERA-NOTICE.txt": (ROOT/"artwork"/"VERA-NOTICE.txt").read_bytes()}
    for chart in PLOTS:
        file = "figures/"+chart+".pdf"
        items[file] = (TEXT/file).read_bytes()
    validate(name, items, meta)
    return items


def validate(name, items, meta):
    figures = ["figures/"+chart+".pdf" for chart in PLOTS]
    src = name+".tex"
    require(name in SOURCES, "unknown edition")
    require(set(items) == {src, "VERA-NOTICE.txt", *figures}, "source file roster")
    tex = items[src].decode("utf-8")
    terms = identity_terms(meta)
    require(bool(terms), "empty byline check")
    report = scan(items, terms if name == "review" else set())
    require(report == {"plain": 2, "media": 3}, "source file types")
    byline = ", ".join(meta["authors"]) if name == "article" else "Anonymous authors"
    for tag in (r"\author{"+byline+"}", "pdfauthor={"+byline+"}", "pdftitle={"+meta["title"]+"}",
                r"\documentclass[10pt,journal,compsoc]{IEEEtran}", r"\begin{thebibliography}"):
        require(tex.count(tag) == 1, "invalid author, title, class or references")
    require(re.findall(r"\\includegraphics(?:\[[^]]*\])?\{([^{}]+)\}", tex) == figures,
            "wrong figure paths")
    require(not re.search(r"\\(?:input|include|bibliography|addbibresource)\s*\{", tex),
            "missing external dependency")
    require(all(items[f].startswith(b"%PDF-") for f in figures), "figure format")
    require(all(items[f] == (TEXT/f).read_bytes() for f in figures), "wrong figure content")
    require(b"Copyright (c) 2003 by Bitstream" in items["VERA-NOTICE.txt"], "font notice")


def compile_clean(name, raw, bundle, work=None):
    # Read back only the serialized archive. Compile in a disposable directory
    # with no adjacent manuscript files, saved PDFs, source tree or bibliography.
    from ..text.typeset import compile_tex
    files = unpack(raw)
    validate(name, files, json.loads((TEXT/"metadata.json").read_bytes()))
    with TemporaryDirectory(prefix="article-") as folder:
        path = Path(folder)/"input"
        export(path, files)
        made = compile_tex(path/(name+".tex"), work or Path(folder)/"build", bundle, False)
    require(made == (OUTPUT/(name+".pdf")).read_bytes(), "isolated PDF drift for "+name)
    print(name, "isolated PDF check", len(made), "bytes", key(made))


def main():
    parser = ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--write", action="store_true", help="rebuild both source ZIPs")
    modes.add_argument("--compare", action="store_true", help="also recompile both from their ZIPs")
    parser.add_argument("--bundle", type=Path, help="local Tectonic dependency bundle")
    parser.add_argument("--work", type=Path, help="optional directory for the TeX cache and logs")
    args = parser.parse_args()
    shared = {}
    archives = {}
    for name, filename in SOURCES.items():
        files = read_edition(name)
        other = {k: data for k,data in files.items() if not k.endswith(".tex")}
        require(not shared or shared == other, "figure or notice mismatch")
        shared = other
        raw = package(files)
        require(unpack(raw) == files, "source archive mismatch")
        save_or_compare(HERE/filename, raw, args.write)
        archives[filename] = raw
        if args.compare:
            compile_clean(name, (HERE/filename).read_bytes(), args.bundle, args.work)
    save_or_compare(HERE/"SOURCES.sha256", inventory(archives), args.write)


if __name__ == "__main__":
    main()
