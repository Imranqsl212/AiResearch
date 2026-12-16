"""Check content, hyperlinks, embedded fonts and vector placements after imposition."""
from hashlib import sha256
from io import BytesIO
import json
import re
import unicodedata as unicode

from pypdf import PdfReader

from ..text.measures import HERE, require


def compact(text):
    norm = unicode.normalize("NFKC", text).translate(str.maketrans("−–’", "--'"))
    return re.sub(r"\s+", "", norm)


def resources(res, names):
    for f in res["/Font"].values() if "/Font" in res else ():
        font = f.get_object()
        tag = str(font["/BaseFont"])
        for part in font["/DescendantFonts"] if "/DescendantFonts" in font else [font]:
            info = part.get_object()["/FontDescriptor"]
            require(any(k in info for k in ("/FontFile", "/FontFile2", "/FontFile3")),
                    "unembedded font " + tag)
        names.add(tag.split("+")[-1])
    for obj in res["/XObject"].values() if "/XObject" in res else ():
        sub = obj.get_object()
        require(sub["/Subtype"] == "/Form", "raster object")
        resources(sub["/Resources"], names)


def placements(page):
    # The offline build uses translation and a common positive scale on both axes.
    stack = [(1., 0., 0., True)]
    for args, op in page.get_contents().operations:
        scale, x, y, ok = stack[-1]
        if op == b"q":
            stack.append(stack[-1])
        elif op == b"Q":
            require(len(stack) > 1, "unmatched graphic state")
            stack.pop()
        elif op == b"cm":
            a, b, c, d, e, f = map(float, args)
            valid = ok and a == d and b == c == 0 and a > 0
            stack[-1] = (scale*a, x+scale*e, y+scale*f, valid)
        elif op in (b"W", b"W*"):
            stack[-1] = (scale, x, y, False)
        elif op == b"Do":
            require(ok, "rotated, clipped or distorted figure")
            obj = page["/Resources"]["/XObject"][args[0]]
            require(obj.get("/Matrix", [1, 0, 0, 1, 0, 0]) == [1, 0, 0, 1, 0, 0],
                    "transformed figure")
            yield obj, scale, x, y
    require(len(stack) == 1, "unfinished graphic state")


def panels(index, doc, folder):
    expected, found = {}, {}
    for key in index["figures"]:
        raw = PdfReader(folder/(key+".pdf"))
        require(len(raw.pages) == 1, "figure has multiple pages")
        page = raw.pages[0]
        stream = page.get_contents()
        digest = sha256(stream.get_data()).digest()
        minimum = min(float(a[1]) for a, op in stream.operations if op == b"Tf")
        for args, op in stream.operations:
            if op in (b"cm", b"Tm"):
                require(list(args[:4]) == [1, 0, 0, 1], "unexpected letter scaling")
        expected[digest] = (key, list(page.mediabox), minimum)
    for number, page in enumerate(doc.pages, 1):
        for obj, scale, x, y in placements(page):
            code = sha256(obj.get_data()).digest()
            require(code in expected, "figure differs from original")
            key, box, point = expected[code]
            require(key not in found and box == obj["/BBox"] and box[:2] == [0, 0],
                    "repeated or cropped figure " + key)
            width, height = (scale*float(v) for v in box[2:])
            require(abs(width-(516 if index["figures"][key]["wide"] else 252)) < 1.6
                    and point*scale >= 8, f"size of {key} {width} {point*scale}")
            require(35 < x and x+width < 577 and 35 < y and y+height < 757,
                    "figure outside type area " + key)
            found[key] = dict(page=number, width=round(width, 2), height=round(height, 2),
                              min_pt=round(point*scale, 2))
    require(found.keys() == index["figures"].keys(), "missing figure")
    return found


def read(data, expected_title, author, max_pages=12):
    doc = PdfReader(BytesIO(data))
    require(not doc.is_encrypted and not doc.attachments and 1 <= len(doc.pages) <= max_pages,
            "unexpected length or PDF container")
    require((doc.metadata.title, doc.metadata.author) == (expected_title, author), "PDF metadata")
    urls, refs, fonts, pages = set(), set(), set(), []
    dest = {k: doc.get_destination_page_number(v) + 1 for k, v in doc.named_destinations.items()}
    for p in doc.pages:
        require(list(map(round, p.mediabox)) == [0, 0, 612, 792] and p.cropbox == p.mediabox
                and p.rotation == 0 and p.user_unit == 1, "unexpected page geometry")
        resources(p["/Resources"], fonts)
        text = p.extract_text()
        require(len(text) > 400 and "??" not in text and "\ufffd" not in text,
                "empty or unresolved page")
        pages.append(compact(text))
        for obj in p.annotations or []:
            link = obj.get_object()
            require(link["/Subtype"] == "/Link", "unexpected annotation")
            act = link["/A"] if "/A" in link else {}
            if "/URI" in act:
                url = str(act["/URI"])
                require(url.startswith("https://"), "unexpected link scheme")
                urls.add(url)
            else:
                target = str(act["/D"] if "/D" in act else link["/Dest"])
                require(1 <= dest.get(target, 0) <= len(doc.pages), "unresolved " + target)
                refs.add(target)
    require(compact(expected_title) in pages[0] and compact(author) in pages[0], "title or byline")
    return doc, pages, dest, urls, refs, sorted(fonts)


def check_bibliography(pages, dest, index, md, folder):
    """Check the complete printed citation and where its internal link lands."""
    library = json.loads((folder.parent/"reference/literature.json").read_bytes())
    entries = md.split("## References\n\n", 1)[1].strip().split("\n\n")
    keys = sorted(index["names"], key=index["names"].get)

    def norm(s):
        return "".join(c for c in compact(s) if c not in "-“”‘'\"")

    printed = [norm(t) for t in pages]
    for i, (k, line) in enumerate(zip(keys, entries, strict=True), 1):
        href = index["links"][i-1]
        require(line.startswith(f"[{i}] ") and "]("+href+")" in line, "entry "+k)
        line = re.sub(r"\[([^\]]+)\]\(https://[^)]+\)", r"\1", line)
        if library[k]["kind"] == "online":
            line += " " + library[k]["url"] + "."
        expected = norm(line)
        where = [p for p, t in enumerate(printed, 1) if expected in t]
        require(where == [dest["cite."+k]], "citation missing, changed or split "+k)


def check_article(name, data, folder=HERE):
    meta = json.loads((folder/"metadata.json").read_bytes())
    index = json.loads((folder/"index.json").read_bytes())
    byline = ", ".join(meta["authors"]) if name == "article" else "Anonymous authors"
    pdf, pages, dest, urls, refs, fonts = read(data, meta["title"], byline)
    text = "".join(pages)
    require("ACKNOWLEDGMENT" in text.upper() and compact("OpenAI Codex (GPT-6)") in text,
            "disclosure")
    markdown = (folder/(name+".md")).read_text(encoding="utf-8")
    abstract = markdown.split("\n\n")[3]
    require(compact(abstract) in pages[0], "article abstract")
    links = set(index["links"])
    if name == "article":
        links.add(meta["repository"]+"/tree/"+meta["snapshot"]+"/paper/astra_next")
    else:
        for person in meta["authors"]:
            require(compact(person) not in text and person.encode() not in data, "byline in review")
    require(urls == links, "link differences " + str(urls ^ links))
    wanted = {"cite."+key for key in index["names"]}
    for kind, prefix in (("tab", "table."), ("fig", "figure.")):
        wanted.update(prefix+str(n) for n in index["ordinal"][kind].values())
    numbered = {int(x.split(".")[-1]) for x in refs if x.startswith("equation.")}
    require(numbered == set(index["ordinal"]["eq"].values()), "equation reference")
    require({x for x in refs if not x.startswith("equation.")} == wanted, "missing links")
    guide = json.loads((folder.parent/"supplement"/"index.json").read_bytes())
    for key,info in index["supplement"].items():
        label = guide["pages"][key]["label"]
        href = f"[{label}](../supplement/guide.md#{key})"
        require(info["label"] == label and markdown.count(href) == len(info["sections"])
                and len(re.findall(label+r"(?![0-9])",text)) >= len(info["sections"]),
                "supplement pointer " + key)
    check_bibliography(pages, dest, index, markdown, folder)
    figs = panels(index, pdf, folder/"figures")
    for key, obj in figs.items():
        n = str(index["ordinal"]["fig"][key])
        cap = compact("Fig. "+n+". "+index["figures"][key]["caption"])
        p = obj["page"]
        require(dest["figure."+n] == p and cap in pages[p-1], "misplaced caption " + key)
    tables = {}
    for key, tab in index["tables"].items():
        n = str(index["ordinal"]["tab"][key])
        page = dest["table."+n]
        ordered = "".join("".join(row) for row in [tab["columns"], *tab["rows"]])
        literal = compact("TABLE"+n+tab["caption"]+ordered+tab["note"])
        require(literal in pages[page-1] and text.count(literal) == 1, "table differs " + key)
        tables[key] = page
    return dict(pages=len(pages), figures=figs, tables=tables, references=len(index["names"]),
                fonts=fonts, sha256=sha256(data).hexdigest())
