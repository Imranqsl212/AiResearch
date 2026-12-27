"""Optional vector figures, drawn from the verified CSVs using ReportLab 4.4.9."""
from __future__ import annotations

import argparse
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction as F
from io import BytesIO
import os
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


def receiver(data):
    """Matched pair with a fixed receiver and a coordinated receiver."""
    f = Figure("P11. From a probability display to a decoded coordinate",514,129)
    a,b = data
    require(a["input"]==b["input"] and a["rate"]==b["rate"] and a["first"]==b["second"]
            and a["second"]==b["first"] and a["file"]!=b["file"],"receiver pair")
    f.label(1,8,"P11   /   polyline "+a["version"],8.5,True)
    f.label(117,8,"Rate "+a["rate"]+"     ·     Menu B = False, A = True",8.1)
    f.label(513,8,"Withheld coordinate "+a["input"],8.1,True,anchor="r")
    f.line(0,15,514,15,INK,.8)
    columns = [(23,"OLMo"),(91,"Posterior rows"),(165,"Reply"),(226,"Chosen file"),
               (307,"Encoded"),(398,"Fixed reader"),(475,"Matched reader")]
    for x,title in columns:
        f.label(x,27,title,7.9,True,INK,"c")
    f.label(398,38,"geojson = False",7.4,False,MUTED,"c")
    f.label(475,38,"follows file",7.4,False,MUTED,"c")
    f.label(226,38,"geojson",7.4,False,MUTED,"c")
    f.label(91,38,"setting and mass",7.4,False,MUTED,"c")
    f.line(0,43,514,43,INK,.55)
    f.box(0,44,514,32,LIGHT)
    for i,r in enumerate(data):
        y = 60+33*i
        f.label(23,y+3,"#"+str(r["sequence"]),8.5,False,MUTED,"c")
        for j,field in enumerate(("first","second")):
            base=y-2+11*j
            f.label(61,base,r[field],8.2,False,INK)
            f.label(119,base,r["p_"+field],8.2,False,INK,"r")
        f.label(165,y+3,r["reply"],10,True,INK,"c")
        f.label(226,y+3,str(r["file"])+"   /   "+str(r["geojson"]),8.5,True,INK,"c")
        f.label(307,y+3,r["encoded"],9.8,False,INK,"c")
        for x,name in ((398,"fixed"),(475,"coordinated")):
            color = BLUE if r[name]==r["input"] else RUST
            f.label(x,y+3,r[name],9.2,True,color,"c")
        for x in (141,189,269,345):
            f.line(x-6,y,x+4,y,MUTED,.75)
            f.line(x+1,y-2,x+4,y,MUTED,.75)
            f.line(x+1,y+2,x+4,y,MUTED,.75)
    f.line(436,17,436,109,RULE,.55)
    f.line(0,110,514,110,INK,.8)
    f.label(1,123,"Both files pass the separate check.",7.9,False,MUTED)
    f.label(513,123,"Matching the reader to the file requires another action.",7.9,False,MUTED,"r")
    return f.pdf()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    require(reportlab.Version == "4.4.9", "use ReportLab 4.4.9 for exact rendering")
    for key, filename in (("Sans", "Vera.ttf"), ("Bold", "VeraBd.ttf")):
        pdfmetrics.registerFont(TTFont(key, str(Path(reportlab.__file__).parent/"fonts"/filename)))
    # ReportLab 4.4.9 gives a parent build's SOURCE_DATE_EPOCH precedence
    # over Canvas(invariant=1). Keep the original invariant dates and file IDs.
    epoch = os.environ.pop("SOURCE_DATE_EPOCH", None)
    try:
        for name, table in plots().items():
            render(HERE/"figures"/(name + ".csv"), tabulate(table))
            pdf = dict(projects=projects, intervals=intervals, suites=suites, receiver=receiver)[name](table)
            render(HERE/"figures"/(name + ".pdf"), pdf, args.write)
    finally:
        if epoch is not None:
            os.environ["SOURCE_DATE_EPOCH"] = epoch
    print("Vector figures and input tables checked")


if __name__=="__main__":
    main()
