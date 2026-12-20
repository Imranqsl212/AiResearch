"""Draw publication graphics from checked counts. Needs ReportLab, Arial and Poppler."""
from __future__ import annotations

import argparse
import csv
from fractions import Fraction
import json
from pathlib import Path
import subprocess

from reportlab.pdfbase import pdfmetrics as metrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor

BASE = Path(__file__).resolve().parents[1]
TARGET = BASE/"output/figures"
DRAFT = BASE.parents[1]/".research-state/caller-lab/plots"
INK,GRAY,LIGHT,RULE = "#162A3B","#405562","#E6EDF0","#BDCAD0"
COOL,WARM,WHITE = "#006791","#9A4118","#FFFFFF"
W = 456


class Page:
    def __init__(self,n,height):
        self.base = DRAFT/("Fig"+str(n))
        self.h = height
        self.c = Canvas(str(self.base.with_suffix(".pdf")),pagesize=(W,height),invariant=1)
        self.c.setTitle("Figure "+str(n))
        self.c.setAuthor("Research draft")

    def text(self,x,y,s,size=9.5,weight=False,color=INK,where="left"):
        f = "arialBold" if weight else "arial"
        w = metrics.stringWidth(s,f,size)
        left = x - (w if where=="right" else w/2 if where=="center" else 0)
        if left<0 or left+w>W or y+size*.25>self.h or y<size*.7:
            raise ValueError(("label outside",s,x,y))
        self.c.setFont(f,size)
        self.c.setFillColor(HexColor(color))
        self.c.drawString(left,self.h-y,s)

    def line(self,x,y,x2,y2,weight=.6,color=RULE):
        self.c.setStrokeColor(HexColor(color))
        self.c.setLineWidth(weight)
        self.c.line(x,self.h-y,x2,self.h-y2)

    def rect(self,x,y,w,h,color):
        self.c.setFillColor(HexColor(color))
        self.c.rect(x,self.h-y-h,w,h,stroke=0,fill=1)

    def dot(self,x,y,kind,r=3.25):
        self.c.setFillColor(HexColor(COOL if kind==0 else WHITE))
        self.c.setStrokeColor(HexColor(COOL if kind==0 else WARM))
        self.c.setLineWidth(1.5)
        if kind==0:
            self.c.circle(x,self.h-y,r,stroke=0,fill=1)
        else:
            self.c.rect(x-r,self.h-y-r,2*r,2*r,stroke=1,fill=1)

    def save(self):
        self.c.showPage()
        self.c.save()
        raw = self.base.with_suffix(".pdf")
        for flags,out in ((["-r","300","-tiff","-tiffcompression","lzw"],TARGET/self.base.name),
                          (["-r","155","-png"],self.base)):
            subprocess.run(["pdftoppm","-singlefile",*flags,str(raw),str(out)],check=True,timeout=30)
        from PIL import Image
        tiff = (TARGET/self.base.name).with_suffix(".tif")
        with Image.open(tiff) as im:
            if not (im.mode=="RGB" and 789<=im.width<=2250 and im.height<=2625
                    and tuple(map(round,im.info["dpi"]))==(300,300) and tiff.stat().st_size<10**7):
                raise ValueError((im.mode,im.size,im.info["dpi"]))
            print(tiff.name,im.size,im.info["compression"])


def first():
    cases = json.loads((BASE.parent/"astra_tse/future/frame.json").read_bytes())
    msg, = (c for c in cases if c["key"]=="R027-new")
    assert msg["values"]==["True","False"]
    actual = [[json.loads(s)[1] for s in row] for row in msg["results"]]
    assert actual==[["c4026162","a26162"],["a26162","a26162"]]
    p = Page(1,186)
    p.text(4,12,"Observed encoding",10.5,True)
    p.text(155,12,"a26162",11,True,COOL)
    p.text(442,12,"Same in every condition",9,False,GRAY,"right")
    p.line(3,21,452,21,1.1,INK)
    left,right = 153,310
    p.text(left,39,"Byte input   b'ab'",11,True)
    p.text(right,39,"Text input   'ab'",11,True)
    p.text(4,58,"If use_bin_type is False",9.5)
    p.text(4,75,"If use_bin_type is True",9.5)
    for index,x in enumerate((left,right)):
        for pos,y in enumerate((58,75)):
            output = actual[index][1-pos]
            p.text(x,y,output,10,output=="a26162",COOL if output=="a26162" else GRAY)
    p.line(3,85,452,85)
    p.text(4,101,"Runner follows request",9.5,True)
    p.text(left,101,"Probability that the client requested False",9.5,True)
    for y,label,values in ((122,"9 times in 10",(9,5)),(145,"1 time in 10",(1,5))):
        p.text(4,y,label,10)
        for i,x in enumerate((left,right)):
            n = values[i]
            for j in range(10):
                p.rect(x+j*10,y-9,8.5,10,COOL if j<n else LIGHT)
            p.text(x+107,y,str(n*10)+"%",10,True,COOL)
    p.line(3,158,452,158)
    p.text(4,175,"Effect of changing the rule",9.5,True)
    p.text(left,175,"Preferred choice flips",9.5,True,WARM)
    p.text(right,175,"Both settings still tie",9.5,True,GRAY)
    p.save()


def key(p,x,y,label,marker):
    p.dot(x,y-3,marker)
    p.text(x+9,y,label,9.5,True)


def second(s):
    p = Page(2,221)
    key(p,7,12,"Explicit order",0)
    key(p,110,12,"Inferred request",1)
    p.text(452,12,"Correct choices per 240",9.5,True,INK,"right")
    left,right = 137,338
    p.line(4,22,452,22,1.1,INK)
    for n in (0,25,50,75,100):
        x = left+(right-left)*n/100
        p.text(x,38,str(n)+"%",8.5,False,GRAY,"center")
        p.line(x,46,x,213,.5,LIGHT)
    p.text(4,38,"New profiles",10,True)
    p.text(395,38,"Order",8.5,True,COOL,"right")
    p.text(452,38,"Inferred",8.5,True,WARM,"right")
    names = [("s","SmolLM2 360M",60),("g","Granite 4.0 350M",85),("q","Qwen2.5-Coder 1.5B",110),
             ("pickrelease_t","Qwen3 4B",169),("pickrelease_m","Ministral 3B",195)]
    p.line(4,128,452,128)
    p.text(4,145,"Historical profiles",10,True)
    for f,name,y in names:
        arm = s["profiles" if len(f)==1 else "anchors"][f]["release"]
        p.text(4,y+3,name,9.4)
        if not arm["received"]:
            p.text(451,y+3,"No replies",9,False,GRAY,"right")
            continue
        counts = [arm["scores"][k] for k in ("orders","inference")]
        maxima = arm["bounds"]["maxima"]
        cap = [maxima["keep"]+maxima["change"],maxima["high"]+maxima["low"]]
        if counts!=cap:
            for j,x in enumerate((395,452)):
                yy = y+(-3.6 if j==0 else 3.6)
                a,b = counts[j],cap[j]
                l,r = [left+v*(right-left)/240 for v in (a,b)]
                color = (COOL,WARM)[j]
                p.line(l,yy,r,yy,2,color)
                p.dot(l,yy,j,2.8)
                p.dot(r,yy,j,2.8)
                p.text(x,y+3,str(a) if a==b else f"{a}–{b}",8.8,True,color,"right")
            continue
        x1,x2 = [left+v*(right-left)/240 for v in counts]
        p.line(x1,y,x2,y,1.6,GRAY)
        p.dot(x2,y,1,4.3 if abs(x1-x2)<7 else 3.3)
        p.dot(x1,y,0,2.6 if abs(x1-x2)<7 else 3.5)
        for j,x in enumerate((395,452)):
            p.text(x,y+3,str(counts[j]),10,True,(COOL,WARM)[j],"right")
    p.line(4,214,452,214,.7,GRAY)
    p.save()


def third(s):
    earlier,fresh = (s["callers"][which]["policies"] for which in ("archive","fresh"))
    data = []
    names = {"click":"Click","falcon":"Falcon","marshmallow":"marshmallow","msgpack":"msgpack",
             "peewee":"peewee","pymysql":"PyMySQL","simplejson":"simplejson"}
    for project,label in names.items():
        data.append((label,*(100*v["by_package"][project]["gain"] for v in (earlier,fresh))))
    data.append(("All seven",100*earlier["gain"],100*fresh["gain"]))
    values = [x for r in data for x in r[1:]]
    import math
    lo = min(0,math.floor(min(values)/10)*10)
    hi = max(10,math.ceil(max(values)/10)*10)
    p = Page(3,266)
    left,right = 123,338
    def axis(v):
        return left+(v-lo)*(right-left)/(hi-lo)
    key(p,7,12,"Earlier inputs",0)
    key(p,113,12,"New inputs",1)
    p.text(452,12,"Mismatch reduction in percentage points",9.2,True,INK,"right")
    p.line(4,22,452,22,1.1,INK)
    for v in range(lo,hi+1,10):
        p.text(axis(v),39,str(v),9,False,GRAY,"center")
        p.line(axis(v),47,axis(v),257,.75,GRAY if not v else LIGHT)
    p.text(397,39,"Earlier",9,True,COOL,"right")
    p.text(452,39,"New",9,True,WARM,"right")
    p.text(4,39,"Package",9.5,True)
    for i,(name,v1,v2) in enumerate(data):
        y = 60+i*25+int(i==7)*10
        p.text(4,y+3,name,10,i==7)
        if i==7:
            p.line(4,y-18,452,y-18)
        for j,v in enumerate((v1,v2)):
            x = axis(v)
            yy = y-3.6+j*7.2
            p.line(axis(0),yy,x,yy,1.6,(COOL,WARM)[j])
            p.dot(x,yy,j,2.85)
            p.text((397,452)[j],y+3,f"{v:.1f}",10,True,(COOL,WARM)[j],"right")
    p.line(4,259,452,259,.7,GRAY)
    p.save()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--fonts",default="/System/Library/Fonts/Supplemental",type=Path)
    cli.add_argument("--example",action="store_true")
    opts = cli.parse_args()
    for face,file in (("arial","Arial.ttf"),("arialBold","Arial Bold.ttf")):
        metrics.registerFont(TTFont(face,str(opts.fonts/file)))
    DRAFT.mkdir(parents=True,exist_ok=True)
    TARGET.mkdir(parents=True,exist_ok=True)
    first()
    if not opts.example:
        s = json.loads((BASE/"results/summary.json").read_bytes())
        second(s)
        third(s)


if __name__=="__main__":
    main()
