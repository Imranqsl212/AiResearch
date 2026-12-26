"""Optional vector figures, drawn from the three verified CSVs using ReportLab 4.4.9."""
from __future__ import annotations

import argparse
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction as F
from io import BytesIO
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

import reportlab
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from plotdata import plots
from records import HERE, render, require, tabulate

INK, MUTED = "#172F42", "#394F60"
BLUE, RUST = "#086582", "#A73E1C"
LIGHT, RULE, WHITE = "#F1F5F7", "#B1C2CA", "#FFFFFF"


class Figure:
    """Coordinates in PDF points from upper left. Embed both fonts and check text."""
    def __init__(self, name, width, height):
        self.h, self.w = height, width
        self.out = BytesIO()
        self.g = Canvas(self.out, pagesize=(width,height), invariant=1, pageCompression=1,
                        initialFontName="Sans", pdfVersion=(1,4))
        self.g.setAuthor("Research draft")
        self.g.setTitle(name)
        self.occupied = []

    def label(self, x, y, value, size=8, bold=False, color=INK, anchor="l"):
        text = str(value)
        face = "Bold" if bold else "Sans"
        w = pdfmetrics.stringWidth(text, face, size)
        x -= dict(r=w,c=w/2,l=0)[anchor]
        box = x, y-size*.79, x+w, y+size*.19
        require(0 <= x and x+w <= self.w and box[1]>=0 and box[3]<=self.h,
                "text outside plot " + text)
        for label, r in self.occupied:
            if min(box[2], r[2]) > max(box[0],r[0]) and min(box[3],r[3]) > max(box[1],r[1]):
                raise ValueError("label collision "+text+" and "+label)
        self.occupied.append((text, box))
        self.g.setFillColor(HexColor(color))
        self.g.setFont(face, size)
        self.g.drawString(x, self.h-y, text)

    def line(self, x, y, x1, y1, color=RULE, weight=.5, dash=None):
        self.g.setLineWidth(weight)
        self.g.setStrokeColor(HexColor(color))
        self.g.setDash(dash or [])
        self.g.line(x, self.h-y, x1, self.h-y1)
        self.g.setDash([])

    def box(self, x, y, w, h, fill, edge=None):
        self.g.setLineWidth(.45)
        self.g.setFillColor(HexColor(fill))
        self.g.setStrokeColor(HexColor(edge or fill))
        self.g.rect(x,self.h-y-h,w,h,fill=1,stroke=int(edge is not None))

    def dot(self,x,y,r,color,empty=False):
        self.g.setFillColor(HexColor(WHITE if empty else color))
        self.g.setStrokeColor(HexColor(color))
        self.g.setLineWidth(.85)
        self.g.circle(x, self.h-y, r, fill=1, stroke=int(empty))

    def pdf(self):
        self.g.showPage()
        self.g.save()
        return self.out.getvalue()


def signed(x, digits=2):
    if not x:
        return "0"
    q = F(x)
    magnitude = Decimal(q.numerator)/q.denominator
    rounded = magnitude.quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP)
    return format(rounded, "+f").replace("-", "−")


def projects(data):
    f = Figure("Default choices, program behavior and project contrasts", 514, 377)
    columns = [(258,"olmo","OLMo"), (324,"rnj","Rnj"), (390,"gemma","Gemma"), (456,"panel","Mean")]
    f.label(1,9,"Project",8.6,True)
    f.label(95,9,"Outputs",8.6,True)
    f.label(180,9,"Rate pairs",8.6,True)
    f.label(356,9,"Hidden minus stated risk (percentage points)",8.6,True,anchor="c")
    f.label(1,22,"ID",7.6,True)
    f.label(21,22,"Distribution",7.6,True)
    f.label(100,22,"C",7.5,True,anchor="c")
    for i in range(8):
        f.label(112+7.5*i,22,i+1,7.3,False,MUTED,"c")
    for x, txt in ((188,"Right"),(212,"Rev.")):
        f.label(x,22,txt,7.4,True,anchor="c")
    for x, _, name in columns:
        f.label(x,22,name,7.6,True,anchor="c")
    f.label(512.5,22,"pp",7.6,True,anchor="r")
    f.line(.3,26,513.7,26,INK,.9)
    for i in range(30):
        y = 32.5 + 10.5*i
        if i%2 == 1:
            f.box(0,y-5.25,514,10.5,LIGHT)
        if i%5 == 0 and i:
            f.line(0,y-5.25,514,y-5.25)
    for cx, key, _ in columns:
        for tick in (-10,0,10):
            dx = cx+tick*2.38
            f.line(dx,27,dx,342, MUTED if not tick else RULE, .6 if not tick else .3)
            f.label(dx,352, signed(tick,0), 7.3, False, MUTED, "c")
    for i, r in enumerate(data):
        y = 32.5 + 10.5*i
        f.label(1,y+2.7,r["project"],7.4,False,MUTED)
        f.label(21,y+2.7,r["package"],7.65)
        f.box(97,y-3,6,6, INK if r["check_different"] else WHITE, INK)
        for j, different in enumerate(r["mask"]):
            f.box(109+7.5*j,y-3,6,6, INK if different=="1" else WHITE, MUTED)
        for x,k in ((188,"correct"),(212,"reversed")):
            f.label(x,y+2.7,"–" if r["shared"] else r[k],7.8,False,INK,"c")
        for x,k,_ in columns:
            val = F(r[k+"_pp"])
            pos = x+float(val)*2.38
            color = BLUE if val>0 else RUST if val<0 else MUTED
            if val:
                f.line(x,y,pos,y,color,1.5)
            f.dot(pos,y,2.55 if k=="panel" else 2.2,color,not val)
            if k=="panel":
                f.label(513,y+2.7,signed(val),7.6,True,color,"r")
    f.line(.3,343,513.7,343,INK,.8)
    f.box(1,363,6,6,INK,INK)
    f.label(11,369,"Different",7.8)
    f.box(61,363,6,6,WHITE,INK)
    f.label(71,369,"Equal",7.8)
    f.label(106,369,"C = fixed check",7.8)
    f.label(196,369,"– = shared calibration output",7.8)
    f.dot(341,366.4,2.6,RUST)
    f.label(347,369,"Favors hidden",7.8)
    f.dot(426,366.4,2.6,BLUE)
    f.label(432,369,"Favors stated",7.8)
    return f.pdf()


def intervals(data):
    f = Figure("Primary reduction and profile-specific reductions",249,119)
    a, b = 45,200
    pos = lambda v:a+(b-a)*(float(v)+5)/10
    f.label(a,8,"Hiding favored",7.7,True,RUST)
    f.label(b,8,"Stating favored",7.7,True,BLUE,"r")
    f.label(248,8,"pp",7.7,True,anchor="r")
    f.box(0,14,249,19,LIGHT)
    for tick in (-5,-2.5,0,2.5,5):
        x = pos(tick)
        f.line(x,13,x,93, INK if not tick else MUTED if tick == 5 else RULE,.72 if not tick else .42,
               [2,1.5] if tick==5 else None)
        f.label(x,102,signed(tick,0 if tick==int(tick) else 1),7.4,False,MUTED,"c")
    for i, r in enumerate(data):
        c, lo, hi = [F(r[k]) for k in ("delta","low","high")]
        y = 23.5+19.5*i
        tag = dict(panel="Panel",olmo="OLMo",rnj="Rnj",gemma="Gemma")[r["profile"]]
        f.label(1,y+2.6,tag,8.1,i==0)
        color = RUST if hi<0 else BLUE if lo>0 else MUTED
        f.line(pos(lo), y, pos(hi), y, color,1.8)
        for v in (lo, hi):
            f.line(pos(v),y-3,pos(v),y+3,color,.85)
        f.dot(pos(c), y, 3.1, color)
        f.label(248,y+2.7,signed(c),8,i==0,color,"r")
    f.label(122,116,"Hidden minus stated (percentage points)",7.6,False,INK,"c")
    return f.pdf()


def suites(data):
    f = Figure("Stated reliability and the choice of tests",249,142)
    pos = lambda k:24+30*(k-1)
    loc = lambda v:106-1.75*float(v)
    f.label(1,8,"Pass and a later mismatch (%)",8.3,True)
    for tick in (0,10,20,30,40,50):
        y = loc(tick)
        f.label(15,y+2.7,tick,7.5,False,MUTED,"r")
        f.line(23, y,241, y,RULE,.4)
    for r in data:
        x = pos(int(r["k"]))
        f.label(x,117,r["k"],7.6,False,INK,"c")
        f.line(x,loc(r["upper"]),x,loc(r["lower"]),RULE,1.5)
        f.line(x-3,loc(r["upper"]),x+3,loc(r["upper"]),MUTED,1)
    for a,b in zip(data,data[1:]):
        f.line(pos(int(a["k"])),loc(a["joint"]),pos(int(b["k"])),loc(b["joint"]),BLUE,1.4)
    for r in data:
        f.dot(pos(int(r["k"])),loc(r["joint"]),2.9,BLUE)
    y = loc(data[0]["registered"])
    f.box(21, y-3, 6,6,RUST)
    f.line(27,y,111,29,RUST,.6)
    f.label(114,31,"Registered check",7.8,True,RUST)
    f.dot(113,51,2.9,BLUE)
    f.label(120,53.6,"Uniform suite mean",7.8,False,BLUE)
    f.label(131,134,"Checks selected from nine inputs",8,False,INK,"c")
    return f.pdf()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    require(reportlab.Version == "4.4.9", "use ReportLab 4.4.9 for exact rendering")
    for key, filename in (("Sans", "Vera.ttf"), ("Bold", "VeraBd.ttf")):
        pdfmetrics.registerFont(TTFont(key, str(Path(reportlab.__file__).parent/"fonts"/filename)))
    for name, table in plots().items():
        render(HERE/"figures"/(name + ".csv"), tabulate(table))
        pdf = dict(projects=projects, intervals=intervals, suites=suites)[name](table)
        render(HERE/"figures"/(name + ".pdf"), pdf, args.write)
    print("Vector figures and input tables checked")


if __name__=="__main__":
    main()
