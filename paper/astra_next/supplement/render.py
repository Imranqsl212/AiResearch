"""Reproducible, copyable supplement with internal navigation and a full text comparison."""
from argparse import ArgumentParser
from io import BytesIO
import json
import re
import unicodedata

from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen.canvas import Canvas

from ..article.figures import INK, SEA, TEXT, MUTED, RULE, GHOST, TINT
from ..article.build import fonts
from ..record import ROOT, check, digest
from .schema import HERE, TITLE

DEST = ROOT/"output/pdf/supplement.pdf"
W, H, X = 612, 792, 46
AREA = W-2*X
BOTTOM = 713


def know(font, value):
    cmap = pdfmetrics.getFont(font).face.charToGlyph
    invalid = sorted(set(ch for ch in value if not cmap.get(ord(ch))))
    check(not invalid, "font missing "+str(invalid))


def width(text, size, strong=False):
    return pdfmetrics.stringWidth(text, "Bold" if strong else "Text", size)


def wrap(text, size, strong=False, area=AREA):
    words = text.split()
    lines, line = [], ""
    for item in words:
        check(width(item, size, strong) <= area, "unbreakable "+item)
        next_line = line+" "+item if line else item
        if width(next_line, size, strong) <= area:
            line = next_line
        else:
            lines.append(line)
            line = item
    if line:
        lines.append(line)
    if len(lines) >= 2 and len(lines[-1]) < 12 and len(lines[-2].split()) >= 4:
        a, b = lines[-2].rsplit(" ", 1)
        if width(b+" "+lines[-1], size, strong) <= area:
            lines[-2], lines[-1] = a, b+" "+lines[-1]
    return lines


class Page:
    def __init__(self, page, scale, canvas=None):
        self.row, self.s, self.c = page, scale, canvas
        self.y = 0.
        self.record = []
        self.minimum = 99.

    def line(self, x, y, xx, yy, color=RULE, weight=.6):
        if self.c:
            self.c.setLineWidth(weight)
            self.c.setStrokeColor(HexColor(color))
            self.c.line(x, H-y, xx, H-yy)

    def rect(self, x, y, w, h, color):
        if self.c:
            self.c.setFillColor(HexColor(color))
            self.c.rect(x, H-y-h, w, h, stroke=0, fill=1)

    def text(self, x, y, text, size, color=TEXT, bold=False, right=False, area=AREA):
        w = width(text, size, bold)
        x0 = x-w if right else x
        check(x0 >= X-.1 and x0+w <= W-X+.1 and w <= area+.1 and 14 <= y <= H-14,
              f"page {self.row['id']} placement {text} ({w:.1f}pt in {area:.1f}pt, y {y:.1f})")
        if self.c:
            name = "Bold" if bold else "Text"
            know(name, text)
            self.c.setFont(name, size)
            self.c.setFillColor(HexColor(color))
            self.c.drawString(x0, H-y, text)
            self.record.append(text)
            self.minimum = min(self.minimum, size)

    def head(self, n):
        p = self.row
        self.text(X, 34, "EXECUTION HISTORY     /     SUPPLEMENT", 8.4, SEA, True)
        self.text(W-X, 34, p["label"].upper(), 8.4, MUTED, True, True)
        self.line(X, 44, W-X, 44, INK, .95)
        size = min(23.5, 23.5*AREA/width(p["title"], 23.5, True))
        check(size >= 17, "long title "+p["title"])
        self.text(X, 81, p["title"], size, INK, True)
        self.y = 94.
        self.para(p["lead"], 12.8, 17.3, color=SEA, gap=10)
        self.line(X, 729, W-X, 729)
        self.text(X, 752, TITLE, 8.5, MUTED)
        self.text(W-X, 752, f"S{p['page']:02d}    /    {n:02d}", 9, INK, True, True)
        if self.c and p["page"] > 1:
            self.c.linkRect("Contents", "guide", (X, H-761, X+198, H-734), relative=0, thickness=0)

    def para(self, value, size=10.8, leading=15.1, area=AREA, offset=0, bold=False, color=TEXT,
             gap=8, box=None):
        scale = self.s
        # A single-line formula may contain spaced columns or distinct expressions.
        lines = ([value] if box == 'identity' and width(value, size*scale, bold) <= area
                 else wrap(value, size*scale, bold, area))
        if box:
            self.y += 2*scale
            h = (18+leading*len(lines))*scale
            self.rect(X, self.y, AREA, h, TINT)
            self.rect(X, self.y, 2.4, h, SEA if box == "takeaway" else MUTED)
            self.y += 9*scale
        for line in lines:
            self.text(X+offset, self.y+size*scale, line, size*scale, color, bold, area=area)
            self.y += leading*scale
        self.y += (gap+(9 if box else 0))*scale

    def table(self, block):
        self.y += 2*self.s
        self.para(block["title"], 10.6, 14, bold=True, color=INK, gap=5)
        data, left = block["data"], block["left"]
        size = min(10.0, (9.1 if block["compact"] else 9.7)*self.s)
        n = len(data[0])
        def lengths(fs):
            return [max(width(r[i], fs, j == 0) for j,r in enumerate(data)) for i in range(n)]
        while size > 8.15 and sum(lengths(size))+10*n > AREA:
            size -= .1
        widths = lengths(size)
        check(sum(widths)+8*n <= AREA, "table width "+block["title"])
        remaining = AREA-sum(widths)
        gaps = [remaining/n for _ in widths]
        row = size+(5.6 if block["compact"] else 8.0)*self.s
        self.line(X, self.y, W-X, self.y, INK, .8)
        for j, cells in enumerate(data):
            if j == 0:
                self.rect(X, self.y, AREA, row, GHOST)
            elif j % 2 == 0:
                self.rect(X, self.y, AREA, row, "#F4F7F7")
            if j in block["groups"]:
                self.line(X, self.y, W-X, self.y, RULE, .65)
            x = X
            for i, value in enumerate(cells):
                w = widths[i]+gaps[i]
                right = i >= left
                at = x+w-4 if right else x+4
                self.text(at, self.y+row*.5+.34*size, value, size, INK if j == 0 else TEXT, j == 0,
                          right=right, area=w-8)
                x += w
            self.y += row
        self.line(X, self.y, W-X, self.y, MUTED)
        self.y += 11*self.s

    def sources(self):
        self.line(X, self.y+1, W-X, self.y+1)
        self.y += 10*self.s
        self.para("FILES   /   RELATIVE TO PAPER/ASTRA_NEXT", 8.6, 12, bold=True, color=MUTED, gap=2)
        self.para("   ·   ".join(self.row["sources"]), 9.25, 13.6, color=MUTED, gap=0)

    def contents(self, block):
        self.y += 3
        for entry in block["rows"]:
            dest, start, end, label, point = entry
            self.line(X, self.y, W-X, self.y)
            self.text(X+3, self.y+21*self.s, f"{start:02d}–{end:02d}" if start!=end else f"{start:02d}",
                      10.2*self.s, SEA, True)
            self.text(X+72, self.y+21*self.s, label, 10.8*self.s, INK, True, area=178)
            self.text(W-X-4, self.y+21*self.s, point, 9.5*self.s, TEXT, right=True, area=260)
            if self.c:
                self.c.linkRect(label, dest, (X, H-self.y-32*self.s, W-X, H-self.y), thickness=0)
            self.y += 33.5*self.s
        self.line(X, self.y, W-X, self.y)
        self.y += 15

    def body(self, total):
        self.head(total)
        for obj in self.row["blocks"]:
            kind, text = obj["kind"], obj.get("text")
            if kind == "heading":
                self.y += 4*self.s
                self.para(text, 12.4, 16.7, bold=True, color=INK, gap=3)
            elif kind == "paragraph":
                self.para(text)
            elif kind in ("identity", "takeaway"):
                self.para(text, 10.3, 14.8, area=AREA-28, offset=14, bold=kind=="identity",
                          color=INK, box=kind, gap=9)
            elif kind == "table":
                self.table(obj)
            elif kind == "contents":
                self.contents(obj)
            else:
                raise ValueError(kind)
        self.sources()
        return self.y


def layout(rec, total):
    best = None
    for j in range(92, 114):
        scale = j/100
        height = Page(rec, scale).body(total)
        if height > BOTTOM:
            break
        best = (scale, height)
    check(best, f"too long {rec['id']}, {height}pt")
    return best


def clean(text):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text))


def build(doc, verbose=False):
    buffer = BytesIO()
    canvas = Canvas(buffer, pagesize=(W, H), invariant=True, pageCompression=1, initialFontName="Text")
    canvas.setTitle(TITLE+"  |  Technical supplement")
    canvas.setAuthor("")
    canvas.setSubject("Decision rules, finite comparisons and reproducibility")
    canvas.setCreator("Offline supplement renderer")
    drawn = []
    for row in doc:
        s, height = layout(row, len(doc))
        if verbose:
            print(f"{row['page']:2d}  {row['id']:<19}  {s:.2f}   {height:5.1f}")
        canvas.bookmarkPage(row["id"])
        canvas.addOutlineEntry(f"{row['page']:02d}  {row['title']}", row["id"], level=0)
        item = Page(row, s, canvas)
        check(abs(item.body(len(doc))-height)<.1 and height <= BOTTOM and item.minimum>=7.9, "page format")
        drawn.append("".join(item.record))
        canvas.showPage()
    canvas.save()
    data = buffer.getvalue()
    pdf = PdfReader(BytesIO(data))
    check(len(pdf.pages) == len(doc) == len(pdf.outline), "sheet count")
    check(pdf.metadata.author=="" and not pdf.attachments, "supplement byline or attachments")
    embedded = set()
    for ix, p in enumerate(pdf.pages):
        fonts(p["/Resources"], embedded)
        check(clean(p.extract_text()) == clean(drawn[ix]), "PDF text mismatch "+str(ix+1))
        check(pdf.get_destination_page_number(pdf.outline[ix]) == ix, "navigation")
        links = [a.get_object() for a in p.annotations or []]
        expected = [r[1] for b in doc[0]["blocks"] if b["kind"]=="contents" for r in b["rows"]] if ix==0 else [1]
        check(len(links)==len(expected), "link count")
        for link,to in zip(links, expected):
            check(link["/Subtype"]=="/Link" and "/A" not in link and
                  link["/Dest"][0] == pdf.pages[to-1].indirect_reference, "supplement navigation")
    check(len(embedded) == 2, "font coverage")
    return data


def main():
    parser = ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--details", action="store_true")
    opt = parser.parse_args()
    items = json.loads((HERE/"pages.json").read_bytes())
    data = build(items, opt.details)
    if opt.write:
        DEST.write_bytes(data)
    check(DEST.read_bytes() == data, "PDF changed")
    print(dict(pages=len(items), sha256=digest(data), bytes=len(data)))


if __name__ == "__main__":
    main()
