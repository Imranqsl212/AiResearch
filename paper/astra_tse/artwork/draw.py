"""Draw vector figures using embedded bitstream fonts and validated text boxes."""
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
import json

import pypdfium2 as pdfium
import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from .values import data
from ..text.measures import HERE, require, show

OUT = HERE / "figures"
FONT = Path(reportlab.__file__).parent / "fonts"
for key, filename in (("Book", "Vera.ttf"), ("Strong", "VeraBd.ttf")):
    pdfmetrics.registerFont(TTFont(key, str(FONT/filename)))

INK = "#12293c"
SUB = "#394f5d"
TEAL = "#005c59"
RUST = "#944218"
RULE = "#9daeb5"
GRID = "#c7d4d6"
TINT = "#eff4f5"
WHITE = "#ffffff"
FULL = 500
SINGLE = 242


class Drawing:
    """Sizes are in PDF points at intended publication scale. Origin is the top left."""
    def __init__(self, title, width, height):
        self.w, self.h = width, height
        self.buffer = BytesIO()
        self.c = Canvas(self.buffer, pagesize=(width, height), pageCompression=1,
                        invariant=True, initialFontName="Book")
        self.c.setTitle(title)
        self.c.setAuthor("")
        self.c.setCreator("Reproducible article figures")
        self.boxes = []
        self.rect(0, 0, width, height, WHITE)

    def bounds(self, x, y, u, v):
        require(-.01 <= x <= u <= self.w+.01 and -.01 <= y <= v <= self.h+.01,
                f"outside figure {(x, y, u, v)}")

    def rect(self, x, y, w, h, color=INK, edge=None, lw=.7):
        self.bounds(x, y, x+w, y+h)
        self.c.setFillColor(HexColor(color))
        self.c.setStrokeColor(HexColor(edge or color))
        self.c.setLineWidth(lw)
        self.c.rect(x, self.h-y-h, w, h, fill=True, stroke=bool(edge))

    def line(self, x, y, u, v, color=RULE, lw=.6, dash=()):
        self.bounds(min(x, u), min(y, v), max(x, u), max(y, v))
        self.c.setStrokeColor(HexColor(color))
        self.c.setLineWidth(lw)
        self.c.setDash(dash)
        self.c.line(x, self.h-y, u, self.h-v)
        self.c.setDash()

    def mark(self, x, y, color=TEAL, square=False, width=5.4):
        r = width/2
        self.bounds(x-r, y-r, x+r, y+r)
        if square:
            self.rect(x-r, y-r, width, width, WHITE, color, 1.35)
        else:
            self.c.setFillColor(HexColor(color))
            self.c.circle(x, self.h-y, r+.2, fill=True, stroke=False)

    def label(self, x, y, text, size=8.4, color=INK, bold=False, anchor=0, limit=None):
        require(size >= 7.6, "figure label too small")
        face = "Strong" if bold else "Book"
        s = str(text)
        width = pdfmetrics.stringWidth(s, face, size)
        start = x-anchor*width
        if limit:
            require(width <= limit, f"{s} exceeds {limit} points by {width-limit:.1f}")
        box = start, y-size*.75, start+width, y+size*.2
        self.bounds(*box)
        for other, (a, b, c, d) in self.boxes:
            require(min(box[2], c)-max(box[0], a) < .01 or min(box[3], d)-max(box[1], b) < .01,
                    "overlapping text " + s + " and " + other)
        self.c.setFont(face, size)
        self.c.setFillColor(HexColor(color))
        self.c.drawString(start, self.h-y, s)
        self.boxes.append((s, box))

    def center(self, x, y, text, *args, **kwargs):
        self.label(x, y, text, *args, anchor=.5, **kwargs)

    def finish(self):
        self.c.showPage()
        self.c.save()
        raw = self.buffer.getvalue()
        png = BytesIO()
        doc = pdfium.PdfDocument(raw)
        page = doc[0]
        bitmap = page.render(scale=3.5)
        bitmap.to_pil().save(png, format="PNG", dpi=(252, 252))
        bitmap.close()
        page.close()
        doc.close()
        return raw, png.getvalue()


def decision(d):
    canvas = Drawing("A truthful display can support either default", FULL, 147)
    canvas.rect(0, 0, FULL, 36, TINT)
    canvas.rect(0, 0, 3, 36, TEAL)
    for x, name, value in ((12, "Installed default", d["parameter"]+"="+d["installed"]),
                           (205, "Display", d["displayed"]),
                           (289, "Mode A", d["mode_A"]),
                           (395, "Mode B", d["mode_B"])):
        canvas.label(x, 12, name, 8.1, SUB)
        canvas.label(x, 27, value, 10.3, INK, True)
    for x in (192, 276, 382):
        canvas.line(x, 7, x, 29, RULE)
    heads = [(7, "Runner", 0), (165, "Ten cards", .5), (294, "P(request is A)", .5),
             (388, "Best action", .5), (466, "Qwen3", .5)]
    for x, heading, anchor in heads:
        canvas.label(x, 51.5, heading, 8.35, INK, True, anchor)
    canvas.line(0, 58, FULL, 58, INK, .8)
    for i, row in enumerate(d["pairs"]):
        y = 76 + i*33
        canvas.label(7, y+3, f"{row['honors']} of 10 H", 9, bold=True)
        for j, letter in enumerate(row["deck"]):
            x = 88.5 + 17*j
            dark = letter == "H"
            canvas.rect(x-6.85, y-8.6, 13.7, 17.2, TEAL if dark else WHITE, TEAL if dark else RULE)
            canvas.center(x, y+3.3, letter, 9, WHITE if dark else INK, True)
        canvas.center(294, y+3.1, str(row["p_false"])+"%", 10, INK, True)
        canvas.center(388, y+3, row["action"]+" ("+row["target"]+")", 9.4, INK, True)
        canvas.center(466, y+3, row["reply"], 10.5, RUST, True)
    canvas.line(0, 92.5, FULL, 92.5, GRID)
    canvas.line(0, 126, FULL, 126, INK, .8)
    canvas.label(7, 140, "H follows the request.  F runs the other mode.  The runner draws one card uniformly.",
                 8.5, SUB)
    return canvas.finish()


def breakdown(rows):
    canvas = Drawing("Explicit and inferred choices at three scoring levels", FULL, 164)
    canvas.mark(8, 8, TEAL)
    canvas.label(16, 11, "Explicit", 8.3, TEAL, True)
    canvas.mark(8, 21, RUST, True)
    canvas.label(16, 24, "Inferred", 8.3, RUST, True)
    groups = ((110, "Prompt"), (241, "Pair"), (372, "Installation"))
    width = 87
    canvas.line(0, 32, FULL, 32, INK, .8)
    canvas.line(0, 96, FULL, 96, RULE)
    canvas.line(0, 160, FULL, 160, INK, .8)
    for start, title in groups:
        canvas.center(start+width/2, 10.5, title, 9.4, bold=True)
        canvas.label(start+121, 24, "%", 8.3, SUB, True, 1)
        for pct in (0, 50, 100):
            x = start+width*pct/100
            canvas.center(x, 24, str(pct), 8, SUB)
            canvas.line(x, 32.8, x, 159, GRID, .65, () if pct != 50 else (2, 1.7))
    for i, series in enumerate(rows):
        y = 48+32*(i//2)
        explicit = series["task"] == "direct"
        require(explicit == (i % 2 == 0), "unpaired breakdown")
        if explicit:
            canvas.label(3, y+3, series["name"], 8.75, bold=True, limit=52)
            canvas.label(58, y+3, series["reply"], 8.5, SUB, limit=39)
        y += -6.1 if explicit else 6.1
        color = TEAL if explicit else RUST
        for (start, _), entry in zip(groups, series["values"], strict=True):
            low, high, x = (start+width*entry[k]/100 for k in ("lo", "hi", "estimate"))
            if low < high:
                canvas.line(low, y, high, y, color, 1.3)
                for tick in (low, high):
                    canvas.line(tick, y-2.25, tick, y+2.25, color, .85)
            canvas.mark(x, y, color, not explicit)
            canvas.label(start+121, y+2.9, show(entry["estimate"], 1), 8.6,
                         color, True, 1, 29)
    return canvas.finish()


def tradeoff(rows):
    canvas = Drawing("Success by what the unobserved request requires", SINGLE, 177)
    canvas.rect(2, 2, 12, 6.5, TEAL)
    canvas.label(19, 8.5, "Visible deck", 8.5, TEAL, True)
    canvas.rect(120, 2, 12, 6.5, WHITE, INK, .85)
    canvas.label(137, 8.5, "Masked deck", 8.5, INK, True)
    groups = ((56, "keep"), (152, "switch"))
    width = 57
    canvas.line(0, 34, SINGLE, 34, INK, .8)
    canvas.line(0, 98, SINGLE, 98, RULE)
    canvas.line(0, 162, SINGLE, 162, INK, .8)
    for start, key in groups:
        canvas.center(start+width/2, 26, key.title(), 9, bold=True)
        canvas.label(start+87, 26, "%", 8, SUB, True, 1)
        for pct in (0, 50, 100):
            x = start+width*pct/100
            canvas.center(x, 174, str(pct), 7.9, SUB)
            canvas.line(x, 35, x, 161, RULE if pct == 50 else GRID,
                        .65, (2, 1.6) if pct == 50 else ())
    for i, series in enumerate(rows):
        y = 50+32*(i//2)
        visible = series["condition"] == "raw"
        require(visible == (i % 2 == 0), "unpaired conditional rates")
        if visible:
            canvas.label(1, y-2.1, series["name"], 8.35, bold=True, limit=51)
            canvas.label(1, y+8.25, series["reply"], 8.15, SUB, limit=51)
        y += -5.5 if visible else 5.5
        color = TEAL if visible else INK
        for start, key in groups:
            rate = 100*series[key]/series["denominator"]
            require(0 <= rate <= 100, "conditional rate")
            if rate > 0:
                canvas.rect(start, y-3.25, width*rate/100, 6.5,
                            TEAL if visible else WHITE, color, .8)
            canvas.label(start+87, y+2.9, show(rate, 1), 8.5, color, visible, 1, 26)
    return canvas.finish()


def generate():
    source = data()
    yield Path(__file__).with_name("values.json"), (
        json.dumps(source, indent=2, sort_keys=True, ensure_ascii=False)+"\n").encode()
    for draw in (decision, breakdown, tradeoff):
        name = draw.__name__
        vector, raster = draw(source[name])
        yield OUT/(name+".pdf"), vector
        yield OUT/(name+".png"), raster


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    files = dict(generate())
    for path, binary in files.items():
        if args.write:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(binary)
        require(path.read_bytes() == binary, "stale artwork "+path.name)
    print("Verified three vector figures, previews and numeric coordinates.")


if __name__ == "__main__":
    main()
