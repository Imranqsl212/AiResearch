"""Vector journal supplement. Use the same embedded fonts as the article figures."""
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
import re

import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from .model import index_by_key, require, text_file

WIDTH, HEIGHT, X = 612, 792, 48
COL = WIDTH - 2*X
INK, HEADING = "#12293c", "#102d40"
TEAL, TEAL_TINT = "#005c59", "#edf5f3"
RUST, GRAY = "#934217", "#455b67"
FAINT, RULE = "#f3f6f7", "#b8c9cb"
BODY, STRONG = "SupBook", "SupBold"
FONTS = Path(reportlab.__file__).parent / "fonts"

for name, file in ((BODY, "Vera.ttf"), (STRONG, "VeraBd.ttf")):
    pdfmetrics.registerFont(TTFont(name, str(FONTS/file)))


def measure(text, font, size):
    return pdfmetrics.stringWidth(text, font, size)


def pieces(word, width, font, size):
    """A continuation between two glyphs never inserts or drops a character."""
    while measure(word, font, size) > width+.02:
        i = min(int(width/size*2.1), len(word)-1)
        while i and measure(word[:i], font, size) > width:
            i -= 1
        require(i > 0, "column too narrow")
        endings = [m.end() for m in re.finditer(r"[-_/.,)]", word[:i])]
        if endings and endings[-1] >= .5*i:
            i = endings[-1]
        yield word[:i]
        word = word[i:]
    yield word


def wrap(value, width, font, size):
    result = []
    for text in value.split("\n"):
        line = ""
        for word in text.split():
            candidate = (line+" "+word).lstrip()
            if measure(candidate, font, size) <= width+.01:
                line = candidate
                continue
            if line:
                result.append(line)
            *continuation, line = pieces(word, width, font, size)
            result.extend(continuation)
        result.append(line)
    return result


@dataclass(frozen=True)
class Face:
    font: str
    size: float
    step: float
    color: str = INK


PARAGRAPH = Face(BODY, 10.4, 14.5)
LEAD = Face(BODY, 11.4, 15.8, HEADING)
SUB = Face(STRONG, 11.3, 14.6, TEAL)
NOTE = Face(BODY, 9.5, 13.4, GRAY)
SMALL = Face(BODY, 9, 12.1, GRAY)
CAPTION = Face(STRONG, 10.4, 13.5, HEADING)


class Book:
    """Use top-origin coordinates. Keep every glyph inside its reserved text area."""
    def __init__(self, pages, anonymous, *, preview=False):
        self.meta = text_file("metadata.json")
        self.byline = "Anonymous authors" if anonymous else ", ".join(self.meta["authors"])
        self.title = self.meta["title"] + " | Technical supplement"
        self.number = index_by_key(pages)
        self.parent = {key:p.key for p in pages for b in p.blocks
                       if b["kind"]=="links" for key,_ in b["entries"]}
        self.pages = pages
        self.out = BytesIO()
        self.pdf = Canvas(self.out, pagesize=(WIDTH, HEIGHT), initialFontName=BODY,
                          invariant=1, pageCompression=1, lang="en-US")
        self.pdf.setTitle(self.title)
        self.pdf.setAuthor(self.byline)
        self.pdf.setCreator("Paired tests of requested defaults")
        self.pdf.setSubject("Technical supplement and reproduction guide")
        self.pdf.showOutline()
        self.bounds = []
        self.preview = preview
        self.index = {}
        self.expected = []
        self.section = None
        self.page = None
        self.y = 0

    def line(self, x1, y1, x2, y2, tone=RULE, weight=.65):
        c = self.pdf
        c.setStrokeColor(HexColor(tone))
        c.setLineWidth(weight)
        c.line(x1, HEIGHT-y1, x2, HEIGHT-y2)

    def fill(self, x, y, w, h, tone):
        c = self.pdf
        c.setFillColor(HexColor(tone))
        c.rect(x, HEIGHT-y-h, w, h, stroke=0, fill=1)

    def label(self, text, x, y, width, face, right=False):
        if not text:
            return
        w = measure(text, face.font, face.size)
        require(w <= width+.1 and x >= X-.05 and x+width <= WIDTH-X+.05,
                (self.page, "overflow", round(w-width, 2), text))
        if right:
            x += width-w
        missing = {s for s in text if ord(s) not in pdfmetrics.getFont(face.font).face.charWidths}
        require(not missing, (self.page, "glyphs", missing, text))
        if not self.preview:
            require(y > 15 and y+face.step < HEIGHT-13, (self.page, "position", text))
        self.pdf.setFont(face.font, face.size)
        self.pdf.setFillColor(HexColor(face.color))
        self.pdf.drawString(x, HEIGHT-y-face.size, text)
        self.expected.append(text)
        self.bounds.append((x, y, x+w, y+face.size*1.19, text))

    def text(self, value, face, after, indent=0):
        for line in wrap(value, COL-indent, face.font, face.size):
            self.label(line, X+indent, self.y, COL-indent, face)
            self.y += face.step
        self.y += after

    def jump(self, name, x, top, width, height):
        self.pdf.linkRect("", name, (x, HEIGHT-top-height, x+width, HEIGHT-top),
                          relative=0, thickness=0)

    def start(self, page):
        self.page = page.key
        self.bounds = []
        self.expected = []
        self.pdf.bookmarkPage(page.key)
        number = self.number[page.key]
        self.pdf.addOutlineEntry(number+"   "+page.title, page.key, level=0, closed=False)
        self.label("TECHNICAL SUPPLEMENT", X, 28, 140, Face(STRONG, 8.6, 11, TEAL))
        self.label(page.section.upper(), X+145, 28, COL-210, Face(STRONG, 8.6, 11, GRAY))
        self.label(number, X+COL-61, 25, 61, Face(STRONG, 12, 15, TEAL), True)
        self.line(X, 45, X+COL, 45, TEAL, 1.1)
        self.y = 59
        self.text(page.title, Face(STRONG, 18.6, 22.9, HEADING), 8)
        if page == self.pages[0]:
            self.text(self.byline, Face(BODY, 10.5, 14, GRAY), 10)
        self.text(page.lead, LEAD, 11)

    def end(self, page):
        refs = "   /   ".join(page.sources)
        source = wrap(refs, COL-48, BODY, 8.2) if refs else []
        top = 743-len(source)*11.3
        room = round(top-self.y, 1)
        self.index[page.key] = dict(space_left=room, labels=len(self.bounds), lines_in_footer=len(source))
        if not self.preview:
            require(room >= -2, (page.key, "body overrun", room))
            require(len(source) <= 3, (page.key, "long list of sources"))
        self.line(X, top, X+COL, top)
        if source:
            self.label("Files", X, top+3.5, 44, Face(STRONG, 8.2, 11.3, TEAL))
            for i, text in enumerate(source):
                self.label(text, X+48, top+3.5+i*11.3, COL-48, Face(BODY, 8.2, 11.3, GRAY))
        self.label("Paired tests of requested defaults", X, 754, COL-90, Face(BODY, 8.6, 11.4, GRAY))
        self.label("Contents", X+COL-85, 754, 85, Face(STRONG, 8.6, 11.4, TEAL), True)
        self.jump(self.parent.get(page.key,self.pages[0].key), X+COL-63, 751, 63, 16)
        if not self.preview:
            for i, (left, top, right, bottom, word) in enumerate(self.bounds):
                for a, b, c, d, other in self.bounds[:i]:
                    if min(right, c)-max(left, a) > .12 and min(bottom, d)-max(top, b) > .15:
                        raise ValueError((self.page, "overlapping text", word, other))
        self.index[page.key]["text"] = self.expected[:]
        self.pdf.showPage()

    def table(self, block):
        density = block["density"]
        size, pad = {"compact": (8.7, 2.7), "normal": (9.35, 3.9), "spaced": (9.8, 5)}[density]
        header = Face(STRONG, size-.35, 1.29*size, TEAL)
        regular = Face(BODY, size, 1.29*size)
        emphasis = Face(STRONG, size, 1.29*size)
        available = [w*COL/sum(block["widths"]) for w in block["widths"]]
        gutter = 6.8 if density != "compact" else 5.5
        self.y += 2.5
        self.text(block["title"], CAPTION, 4.5)
        previous_heading = True
        for i, row in enumerate([block["header"], *block["rows"]]):
            face = header if not i else emphasis if row[0] == "Total" else regular
            entries = []
            for j, (text, width) in enumerate(zip(row, available)):
                lines = wrap(text, width-gutter, face.font, face.size)
                if j >= block["left"] and i:
                    require(len(lines) == 1, (self.page, "numeric wrap", text, width))
                entries.append(lines)
            height = max(map(len, entries))*face.step+2*pad
            if i == 0:
                self.fill(X, self.y, COL, height, TEAL_TINT)
                self.line(X, self.y, X+COL, self.y, TEAL, .9)
            else:
                if i%2 == 0 and len(block["rows"]) >= 4:
                    self.fill(X, self.y, COL, height, FAINT)
                if previous_heading or i-1 in block["rules"] or row[0] == "Total":
                    self.line(X, self.y, X+COL, self.y)
            x = X
            for j, (entry, width) in enumerate(zip(entries, available)):
                a = self.y + (height-len(entry)*face.step)/2
                for k, text in enumerate(entry):
                    self.label(text, x+gutter/2, a+k*face.step, width-gutter, face, j>=block["left"])
                x += width
            self.y += height
            previous_heading = i == 0
        self.line(X, self.y, X+COL, self.y, GRAY, .7)
        self.y += 4.5
        if block["description"]:
            self.text(block["description"], SMALL, 3)
        self.y += 8

    def block(self, b):
        kind = b["kind"]
        if kind == "paragraph":
            self.text(b["text"], PARAGRAPH, 8.2)
        elif kind == "heading":
            self.y += 2
            self.text(b["text"], SUB, 4)
        elif kind == "note":
            start = self.y
            self.text(b["text"], NOTE, 0, indent=10)
            self.line(X+1, start+.8, X+1, self.y-1.2, RUST, 2.1)
            self.y += 11
        elif kind == "code":
            face = Face(BODY, 9.4, 12.7, HEADING)
            lines = [wrap(row, COL-34, face.font, face.size) for row in b["lines"]]
            height = sum(len(g) for g in lines)*face.step+17+2*(len(lines)-1)
            self.fill(X, self.y, COL, height, FAINT)
            self.y += 8
            for row in lines:
                for i, line in enumerate(row):
                    self.label(line, X+(10 if not i else 22), self.y, COL-34, face)
                    self.y += face.step
                self.y += 2
            self.y += 17.5
        elif kind == "links":
            self.text(b["title"], SUB, 3)
            for key, title in b["entries"]:
                self.label(self.number[key], X, self.y, 33, Face(STRONG, 9.6, 13, TEAL))
                self.label(title, X+36, self.y, COL-36, Face(BODY, 9.9, 13.4, HEADING))
                self.jump(key, X, self.y-1, COL, 15)
                self.y += 15.6 if self.page=="contents-last" else 17
            self.y += 7
        elif kind == "table":
            self.table(b)
        else:
            raise ValueError(kind)

    def render(self):
        for page in self.pages:
            self.start(page)
            for block in page.blocks:
                self.block(block)
            self.end(page)
        self.pdf.save()
        return self.out.getvalue(), self.index
