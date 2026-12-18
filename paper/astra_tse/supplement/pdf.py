"""Render the two supplements. Audit every page, link, bookmark and embedded font."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import unicodedata

from pypdf import PdfReader

from . import compose
from .layout import Book, HEIGHT, WIDTH
from .model import ROOT, require
from ..checks.layout import resources
from ..text.measures import editions


def characters(s):
    return "".join(unicodedata.normalize("NFKC",s).split())


def compare_text(expected,actual,key):
    a,b = map(characters,("".join(expected),actual))
    if a!=b:
        where = next((j for j,(c,d) in enumerate(zip(a,b)) if c!=d), min(len(a),len(b)))
        i,j = max(0,where-20),where+35
        raise ValueError((key,"text differs near",where,a[i:j],b[i:j]))


def validate(data, book):
    doc = PdfReader(BytesIO(data),strict=True)
    pages = book.pages
    require(len(doc.pages)==len(doc.outline)==len(pages), "page and bookmark count")
    require(doc.metadata.title==book.title and doc.metadata.author==book.byline, "byline")
    require(not doc.is_encrypted and not doc.attachments, "no encryption or attachments")
    fonts = set()
    positions = {p.key:i for i,p in enumerate(pages)}
    parent = compose.ancestors(pages)
    links = 0
    for i,(p,page,dest) in enumerate(zip(pages,doc.pages,doc.outline,strict=True)):
        require((float(page.mediabox.width),float(page.mediabox.height))==(WIDTH,HEIGHT)
                and page.rotation==0, (p.key,"page size"))
        require(doc.get_destination_page_number(dest)==i and
                dest.title==book.number[p.key]+"   "+p.title, (p.key,"bookmark"))
        resources(page["/Resources"],fonts)
        compare_text(book.index[p.key]["text"],page.extract_text(),p.key)
        observed = []
        for ref in page["/Annots"]:
            annot = ref.get_object()
            require(annot["/Subtype"]=="/Link" and "/A" not in annot, (p.key,"annotation"))
            address = annot["/Dest"]
            x1,y1,x2,y2 = [float(v) for v in annot["/Rect"]]
            require(address[1]=="/Fit" and 0<=x1<x2<=WIDTH and 0<=y1<y2<=HEIGHT,(p.key,"link area"))
            observed.append(doc.get_page_number(address[0].get_object()))
        expected = [positions[key] for key in compose.links(p)]+[parent.get(p.key,0)]
        require(observed==expected, (p.key,observed,expected))
        links += len(observed)
    require(len(fonts)>=2, "expected two faces")
    return dict(pages=len(pages),internal_links=links,fonts=sorted(fonts),
                sha256=sha256(data).hexdigest(),min_clearance=min(r["space_left"] for r in book.index.values()))


def main():
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write",action="store_true",help="validate and replace the PDF copies")
    mode.add_argument("--compare",action="store_true",help="require identical PDF bytes")
    mode.add_argument("--preview",type=Path,help="draft the layout in a separate directory")
    parser.add_argument("--review-only",action="store_true",help="omit the named version")
    args = parser.parse_args()
    pages = compose.contents()
    compose.verify(pages)
    out = {}
    versions = editions(compose.text_file("metadata.json"))
    require(not args.review_only or "review" in versions, "edition absent from this companion")
    for edition in (("review",) if args.review_only else versions):
        blind = edition=="review"
        name = "supplement-review" if blind else "supplement"
        book = Book(pages,blind,preview=bool(args.preview))
        raw,info = book.render()
        target = ROOT/"output"/(name+".pdf")
        if args.preview:
            path = args.preview/target.name
            require(path.resolve()!=target.resolve(),"preview path")
            path.parent.mkdir(exist_ok=True,parents=True)
            path.write_bytes(raw)
            print(path,sorted((row["space_left"],key) for key,row in info.items())[:6])
            continue
        saved = raw if args.write else target.read_bytes()
        counts = validate(saved,book)
        if args.compare:
            require(saved==raw,"reproduction differs for "+target.name)
        print(name,counts)
        if args.write:
            out[target] = raw
    for target,data in out.items():
        target.write_bytes(data)


if __name__ == "__main__":
    main()
