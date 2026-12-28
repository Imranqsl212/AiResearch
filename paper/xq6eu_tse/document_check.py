"""Inspect final PDFs, optionally remake both in a fresh directory with Tectonic.

This is separate from the standard-library numerical replay. It never writes in
the artifact unless --write is explicit. The default is offline. The optional
first-time fetch flag permits Tectonic to fill its own TeX package cache.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from importlib.metadata import version
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import pypdf
import pypdfium2 as pdfium

from bibliography import PRIMARY, current_record, read
from claims import INDEX
from inventory import EDITION_URL
from records import DOI, HERE, LOCK, decode, file_hash, pretty, require, sha


DOCS = ("manuscript", "appendix")
TARGET = HERE/"output/pdf"
FIGURES = ("design", "intervals", "projects", "suites", "receiver")
APPENDIX_FIGURES = ("contributions", "policies", "layout")
MOTIVATION = {"https://github.com/encode/httpx/releases/tag/0.28.0",
              "https://github.com/Kludex/starlette/discussions/2795"}


def font_inventory(resources, fonts):
    for link in resources["/Font"].values() if "/Font" in resources else ():
        font = link.get_object()
        name = str(font["/BaseFont"])
        for item in font.get("/DescendantFonts", [font]):
            descriptor = item.get_object()["/FontDescriptor"].get_object()
            streams = set(descriptor) & {"/FontFile", "/FontFile2", "/FontFile3"}
            require(len(streams) == 1, "unembedded font " + name)
            require(len(descriptor[streams.pop()].get_data()) > 0, "empty font " + name)
        fonts.add(name)
    for link in resources["/XObject"].values() if "/XObject" in resources else ():
        obj = link.get_object()
        require(obj.get("/Subtype") == "/Form", "unexpected bitmap in vector paper")
        if "/Resources" in obj:
            font_inventory(obj["/Resources"], fonts)


def check_graphics(reader, name, destinations, targets):
    """Bind every numbered figure to an invoked vector stream on its cited page."""
    names = FIGURES if name == "manuscript" else APPENDIX_FIGURES
    labels = {f"figure.{i}" for i in range(1, len(names)+1)}
    require({k for k in destinations if k.startswith("figure.")} == labels, "figure labels")
    require((labels | {k for k in destinations if k.startswith("table.")}) <= targets,
            "uncited table or figure")
    expected = Counter()
    for i, stem in enumerate(names, 1):
        src = pypdf.PdfReader(HERE/"figures"/(stem+".pdf"), strict=True)
        require(len(src.pages) == 1, "multi-page figure")
        page = src.pages[0]
        location = reader.get_destination_page_number(destinations[f"figure.{i}"])
        expected[location, tuple(page.mediabox), sha(page.get_contents().get_data())] += 1
    used = Counter()
    for i, page in enumerate(reader.pages):
        for args, op in page.get_contents().operations:
            if op == b"Do":
                form = page["/Resources"]["/XObject"][args[0]]
                used[i, tuple(form["/BBox"]), sha(form.get_data())] += 1
    require(used == expected, "invoked graphics differ from the cited vector figures")


def links_and_fonts(path):
    reader = pypdf.PdfReader(path, strict=True)
    require(not reader.is_encrypted and not reader.metadata.author, "draft metadata")
    dest = reader.named_destinations
    links, urls, fonts = [], set(), set()
    for i, page in enumerate(reader.pages, 1):
        require((page.mediabox.width,page.mediabox.height) == (612,792) and not page.rotation,
                f"paper size or rotation page {i}")
        font_inventory(page["/Resources"], fonts)
        for ref in page.get("/Annots", []):
            mark = ref.get_object()
            require(mark["/Subtype"] == "/Link", "unexpected annotation")
            left, bottom, right, top = mark["/Rect"]
            require(0 <= left < right <= 612 and 0 <= bottom < top <= 792, "link rectangle")
            act = mark["/A"]
            if act["/S"] == "/URI":
                target = str(act["/URI"])
                urls.add(target)
                require(target.startswith("https://"), "non-HTTPS link " + target)
            else:
                target = str(act["/D"])
                require(act["/S"] == "/GoTo" and target in dest and
                        0 <= reader.get_destination_page_number(dest[target]) < len(reader.pages),
                        "unknown internal link " + target)
            links.append((i, target))
    check_graphics(reader, path.stem, dest, {target for _,target in links})
    if path.stem == "manuscript":
        require({k[5:] for k in dest if k.startswith("cite.")} == set(PRIMARY), "bibliographic targets")
        require({k[5:] for _,k in links if k.startswith("cite.")} == set(PRIMARY), "citation targets")
        # The saved original URLs stay in PRIMARY for the historical network check.
        sources = {current_record(k,v)["source"] for k,v in read().items()}
        require(urls == sources | MOTIVATION | {EDITION_URL+"article.md"}, "PDF source or draft URLs differ")
    else:
        api = decode((HERE/"evidence/registration.json").read_bytes())["api"]
        require(urls == {PRIMARY["osf"],api,"https://doi.org/"+DOI}, "registration URLs")
    return dict(pages=len(reader.pages), fonts=len(fonts), urls=len(urls), links=len(links),
                targets=sha(pretty(sorted(links))))


def visible(value):
    return (value.replace("{}", "").replace(r"\ensuremath{","").replace(r"\code{","")
            .replace("}", "").replace(r"\_","_"))


def compact(s):
    return re.sub(r"\s", "", s.replace("’","'").replace("−","-").replace("∗","*")
                  .replace("—","---").replace("–","--").replace("\x02",""))


def marked_claims(name, text):
    """Check the count of each displayed value and exact rows including labels.

    Matching isolated numbers alone is a necessary check. It cannot establish
    the intended meaning of a sentence or distinguish coincident values.
    """
    paths = [name+".tex"]
    if name == "appendix":
        paths.append("results/project_rows.tex")
    with (HERE/"results/claims.csv").open(encoding="utf8", newline="") as f:
        fields = [r for r in csv.DictReader(f) if r["document"] in paths]
    labels = {r["key"]:visible(r["tex"]) for r in fields}
    values = Counter(visible(r["tex"]) for r in fields)
    corpus = text.replace("−","-").replace("’","'").replace("\x02\r\n","")
    for key, n in values.items():
        if re.fullmatch(r"-?[\d.,]+",key):
            got = len(re.findall(r"(?<![\d.])"+re.escape(key)+r"(?!\d|\.\d)",corpus))
        else:
            got = corpus.count(key)
        require(got >= n, f"PDF lacks marked value {key!r}, expected at least {n}, got {got}")
    seen = Counter(compact(l) for l in corpus.splitlines())
    count = 0
    for path in paths:
        for i, line in enumerate((HERE/path).read_text(encoding="utf8").splitlines(),1):
            if "&" not in line or r"\xval{" not in line:
                continue
            cells = INDEX.sub(lambda m: labels[m[1]], line.split(r"\\")[0])
            expected = compact(visible(cells.replace("$^{*}$", "*").replace("&"," ")))
            require(seen[expected] > 0, f"typeset table row {path}:{i} {cells}")
            seen[expected] -= 1
            count += 1
    return len(fields), count


def rendered(path):
    """Read one page and release its bitmap before rendering the next."""
    pages, images = [], []
    document = pdfium.PdfDocument(path)
    try:
        for i, page in enumerate(document, 1):
            frame = page.get_textpage()
            s = frame.get_text_bounded()
            require(len(s) >= 800 and "??" not in s and "\ufffd" not in s,
                    f"short page or unresolved reference {path.stem} {i}")
            frame.close()
            pages.append(s)
            bitmap = page.render(scale=2, grayscale=True)
            image = bytes(bitmap.buffer)
            require(min(image)<32 and max(image)>248, f"low contrast or blank page {i}")
            images.append(sha(image))
            bitmap.close()
            page.close()
    finally:
        document.close()
    return pages, images


def inspect(path):
    from print_map import check_abstract, check_review_pages
    data = links_and_fonts(path)
    pages, images = rendered(path)
    name = path.stem
    require(len(pages) == len(set(images)) == data["pages"], "page count or duplicate image")
    check_review_pages(name, data["pages"])
    text = "\n".join(pages)
    expected_tables = (HERE/(name+".tex")).read_text(encoding="utf8").count(r"\begin{table")
    require(re.findall(r"TABLE (\d+)",text)==[str(n+1) for n in range(expected_tables)], "table order")
    assert_title = "Choosing Python Defaults from Noisy Examples with Language Models"
    require(compact(assert_title) in compact(pages[0]) and "Author review pending" in pages[0]
            and "OpenAI Codex (GPT-6)" in text, "title, byline status or AI disclosure")
    if name == "manuscript":
        require(re.findall(r"Fig\. (\d+)\.",text) == [str(i) for i in range(1,len(FIGURES)+1)],
                "figure caption order")
        require("Researchassistance." in compact(text) and "archivecode" in compact(text)
                and "NoAIjudgment" in compact(text), "AI methods disclosure")
        intro = " ".join(pages[0].split())
        require("Abstract—" in intro and "Index Terms—" in intro,"abstract boundaries")
        abstract = intro.split("Abstract—",1)[1].split("Index Terms—",1)[0]
        require(all(x in abstract for x in (
            "6,228 main requests", "original-runtime outcomes remain unknown",
            "34.17% to 34.92%", "−0.75 percentage points", "95% interval −1.31 to −0.19",
            "9.33% mismatch", "24.83 percentage points", "271 of 1,368 pairs",
            "449 withheld outcomes", "compared with 341", "84 of 116 output changes",
            "191 switches", "failed one copying control", "post hoc decomposition",
            "interval favors hiding reliability", "directional hypothesis lacks support")), "primary and supplementary results in abstract")
        check_abstract((HERE/"manuscript.tex").read_text(encoding="utf8"), abstract)
        data["abstract_words"]=len(abstract.split())
        from references_check import bibliography
        count = len(bibliography())
        require(re.findall(r"^\[(\d+)\] ",text,flags=re.M) == [str(i) for i in range(1,count+1)],
                "reference numbering")
    else:
        require(re.findall(r"Fig\. (\d+)\.",text)==[str(i) for i in range(1,len(APPENDIX_FIGURES)+1)],
                "appendix figure caption order")
        require(all(x in compact(text) for x in LOCK.values()), "commitments in final layout")
        require("6,228requests,withinthedesignrangeof3,960to6,480" in compact(text),
                "per-project versus full-panel denominators")
    data["values"], data["rows"] = marked_claims(name,text)
    data["text"] = sha(text.encode())
    data["pages_144dpi"] = sha(pretty(images))
    return data


def build(directory, bundle=None, network=False, *, source=HERE):
    options = [] if network else ["--only-cached"]
    if bundle:
        require(bundle.exists() and not network, "provide a local bundle for offline mode")
        options.extend(["--bundle",str(bundle.resolve())])
    binary = shutil.which("tectonic")
    require(binary, "Tectonic required only for rebuilding")
    env = {**os.environ, "SOURCE_DATE_EPOCH":"1798243200", "TZ":"UTC",
           "LC_ALL":"C", "LANG":"C", "LC_CTYPE":"C"}
    print(subprocess.check_output([binary, "--version"], text=True).strip())
    for name in DOCS:
        command = [binary, "--untrusted","--keep-logs","--keep-intermediates",*options,
                   "--outdir",str(directory),str(source/(name+".tex"))]
        result = subprocess.run(command,cwd=source,env=env,capture_output=True,text=True,timeout=240)
        require(result.returncode==0, (result.stdout+result.stderr)[-1800:])
        for suffix in ([".log",".blg"] if name=="manuscript" else [".log"]):
            log = (directory/(name+suffix)).read_text(encoding="utf8",errors="replace")
            issues = [l for l in log.splitlines() if re.search(
                r"(^! |Overfull |Underfull |Missing character:|Warning--|LaTeX Warning:|Package .+ Warning:)", l)]
            require(not issues, name+" warnings: "+str(issues))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true", help="compare a new build with both PDFs")
    parser.add_argument("--bundle",type=Path,help="local TeX bundle path for --build")
    parser.add_argument("--network",action="store_true",help="permit TeX resources on first build")
    parser.add_argument("--write",action="store_true",help="replace the two PDFs after successful checks")
    args = parser.parse_args()
    require(args.build or not (args.network or args.write or args.bundle), "use --build")
    print("pypdf",version("pypdf"),"pypdfium2",version("pypdfium2"))
    with TemporaryDirectory(prefix="xq6eu-tex-") as tmp:
        folder = Path(tmp)
        if args.build:
            build(folder,args.bundle,args.network)
        for name in DOCS:
            target, new = TARGET/(name+".pdf"),folder/(name+".pdf")
            data = inspect(new if args.build else target)
            if args.build and not args.write:
                require(data == inspect(target), "rendered text, pages or links differ in "+name)
                print(name,"build matches by rendering, contents and link targets. Byte identical:",
                      file_hash(target)==file_hash(new))
            print(name,data)
        if args.write:
            TARGET.mkdir(parents=True,exist_ok=True)
            for name in DOCS:
                shutil.copyfile(folder/(name+".pdf"), TARGET/(name+".pdf"))


if __name__ == "__main__":
    main()
