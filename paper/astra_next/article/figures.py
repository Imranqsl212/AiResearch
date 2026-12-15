"""Data-bound artwork. All coordinates and font sizes are in points at journal size."""
import argparse
from io import BytesIO
import tempfile
import json
from pathlib import Path

import pypdfium2 as pdfium
import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

from ..record import ROOT,check,dump,digest
from ...astra.tables import S,NAMES,LABELS,TASKS

HERE = Path(__file__).resolve().parent
OUT = HERE/"figures"
FONT = Path(reportlab.__file__).parent/"fonts"
for name,fn in (("Text","Vera.ttf"),("Bold","VeraBd.ttf")):
    pdfmetrics.registerFont(TTFont(name,str(FONT/fn)))

INK="#122736"
TEXT="#2D444F"
MUTED="#445D67"
SEA="#006C66"
RED="#883C17"
GHOST="#E6EDF0"
TINT="#F3F6F7"
WHITE="#FFFFFF"
RULE="#BCCBD0"
WIDTH=508


class Figure:
    def __init__(self,name,w,h):
        self.name,self.w,self.h = name,w,h
        self.stream = BytesIO()
        c = self.c = Canvas(self.stream,pagesize=(w,h),invariant=True,pageCompression=1,initialFontName="Text")
        c.setTitle("Execution study | "+name.replace("_"," "))
        c.setAuthor("")
        c.setCreator("Study figure generator")
        self.labels = []
        self.rect(0,0,w,h,WHITE)

    def rect(self,x,y,w,h,color=INK):
        check(-.01<=x<=x+w<=self.w+.01 and -.01<=y<=y+h<=self.h+.01,"bar outside chart")
        self.c.setFillColor(HexColor(color))
        self.c.rect(x,self.h-y-h,w,h,fill=1,stroke=0)

    def line(self,x,y,u,v,color=RULE,thickness=.65):
        self.c.setStrokeColor(HexColor(color))
        self.c.setLineWidth(thickness)
        self.c.line(x,self.h-y,u,self.h-v)

    @staticmethod
    def text_width(text,size,bold=False):
        return pdfmetrics.stringWidth(text,"Bold" if bold else "Text",size)

    def text(self,x,y,s,size=9,color=INK,bold=False,align="left",*,limit=None):
        font = "Bold" if bold else "Text"
        string = str(s)
        w = pdfmetrics.stringWidth(string,font,size)
        left = x-w*{"left":0,"center":.5,"right":1}[align]
        check((limit is None or w<=limit) and left>=-.01 and left+w<=self.w+.01 and
              y>=size*.7 and y+size*.23<=self.h+.01,
              f"chart text out of bounds {self.name} {string!r} at {left} {y}, width {w} limit {limit}")
        self.c.setFillColor(HexColor(color))
        self.c.setFont(font,size)
        self.c.drawString(left,self.h-y,string)
        self.labels.append((left,y,w,size,string))
        return w

    def point(self,x,y,r,color=SEA,solid=True):
        self.c.setFillColor(HexColor(color if solid else WHITE))
        self.c.setStrokeColor(HexColor(color))
        self.c.setLineWidth(1)
        self.c.circle(x,self.h-y,r,stroke=1,fill=1)

    def save(self):
        for i,(x,y,w,size,label) in enumerate(self.labels):
            for u,v,length,h,other in self.labels[:i]:
                check(abs(y-v)>.74*min(h,size) or x>u+length-.05 or u>x+w-.05,
                      f"colliding chart labels {label} and {other}")
        self.c.showPage()
        self.c.save()
        raw = self.stream.getvalue()
        (OUT/(self.name+".pdf")).write_bytes(raw)
        doc = pdfium.PdfDocument(raw)
        page = doc[0]
        bitmap = page.render(scale=4)
        bitmap.to_pil().save(OUT/(self.name+".png"),dpi=(288,288))
        bitmap.close()
        page.close()
        doc.close()


def illustration():
    data = json.loads((ROOT/"balanced_history/schedules.json").read_bytes())
    req = data["requested"]
    words = data["blocks"]["cycle40"]
    agree = lambda a,b:sum(x==y for x,y in zip(a,b,strict=True))
    lower = [s for s in words if agree(req,s)==4]
    upper = [s for s in words if agree(req,s)==6]
    d,a,b = min((10-agree(x,y),x,y) for x in lower for y in upper)
    check(d==2 and len(lower)==len(upper)==20,"illustration")
    check(all(w.count("A")==w.count("B")==5 for w in [a,b,req]),"histogram")
    x = [8,-2,8]
    modes = [sorted(x),sorted(set(x))]
    return dict(request=req,executed=[a,b],input=x,programs=modes,
                matches=[agree(req,t) for t in [a,b]],changes=[i for i in range(10) if a[i]!=b[i]])


def decision():
    data = illustration()
    f = Figure("decision",WIDTH,151)
    f.rect(0,0,WIDTH,37,TINT)
    f.rect(0,0,3,37,INK)
    labels = ["INPUT","A   INSTALLED","B   ALTERNATIVE","TRUE OUTPUT"]
    x = [12,105,247,410]
    values = [str(data["input"]),"sorted(x)","sorted(set(x))",str(data["programs"][1])]
    for i,(label,xx,val) in enumerate(zip(labels,x,values)):
        f.text(xx,12,label,8,MUTED,True)
        f.text(xx,29,val,11,INK,True)
        if i:
            f.line(xx-10,7,xx-10,30,RULE)
    f.text(2,55,"Ten cards",9.2,INK,True)
    f.text(285,55,"Matches",9.2,INK,True,"center")
    f.text(334,55,"Chance B is wanted",9.2,INK,True)
    f.text(506,55,"Action",9.2,INK,True,"right")
    f.line(1,61,507,61,INK,.85)
    req = data['request']
    step = 16.6
    at = lambda i:80+step*i
    f.text(2,78,"Requested",9.1,TEXT)
    for j,x in enumerate(req):
        f.text(at(j),78,x,9.2,TEXT,True,"center")
    for i,out in enumerate(data["executed"]):
        y = 97+i*23
        n = data['matches'][i]
        f.text(2,y,"History "+str(i+1),9.1,INK,True)
        for j,(x,z) in enumerate(zip(req,out)):
            match = x==z
            f.rect(at(j)-7.2,y-11.1,14.4,15.4,INK if match else GHOST)
            f.text(at(j),y,z,9,WHITE if match else INK,True,"center")
        f.text(285,y,f"{n} / 10",10,TEXT,True,"center")
        f.text(381,y,str(n*10)+"%",10,INK,True,"center")
        f.text(506,y,("KEEP A" if n<5 else "SWITCH to B"),10,SEA if n<5 else RED,True,"right")
    f.line(1,131,507,131,RULE)
    f.rect(2,138,8,8,INK)
    f.text(15,145,"Executed as requested",8.6,TEXT)
    f.rect(135,138,8,8,GHOST)
    f.text(148,145,"Executed the opposite",8.6,TEXT)
    indices = [str(j+1) for j in data["changes"]]
    f.text(507,145,"Only columns "+" and ".join(indices)+" change.",8.6,TEXT,False,"right")
    f.save()


def signed(value):
    return f"{value:+.1f}".replace("-","−") if value else "0.0"


def effects():
    f = Figure("effects",WIDTH,164)
    coords = [79+108*i for i in range(4)]
    f.text(1,11,"V2 setting",9,INK,True)
    for i,task in enumerate(TASKS):
        pos = lambda v:coords[i]+(v+54)*.512
        f.text(coords[i]+47,11,task,9.3,INK,True,"center")
        for v in [-50,0,50,100]:
            x = pos(v)
            f.line(x,20,x,132,MUTED if not v else GHOST,.75)
            f.text(x,143,str(v).replace("-","−"),8,TEXT,False,"center")
        for j,(key,name) in enumerate(zip(NAMES,LABELS)):
            y = 28+j*28
            if i==0:
                f.text(1,y+3,name,9.1,TEXT,True)
            data = S["planned"]["conditional_bootstrap"][task][key]
            hi = data["estimate_pp"]
            a,b = map(pos,data["ci95_pp"])
            check(a>=coords[i]-1 and b<=coords[i]+103,"CI escapes axis")
            f.line(a,y,b,y,SEA,1.65)
            for z in (a,b):
                f.line(z,y-3.1,z,y+3.1,SEA,.95)
            f.point(pos(hi),y,2.75,INK)
            x = min(coords[i]+86,max(coords[i]+11,pos(hi)))
            padding = pdfmetrics.stringWidth(signed(hi),"Bold",8.4)/2+1.5
            f.rect(x-padding,y+3.7,padding*2,9.4,WHITE)
            f.text(x,y+11,signed(hi),8.4,INK,True,"center")
    f.text(254,160,"Change in following the producer for the active runner minus the control (points)",
           8.7,TEXT,False,"center")
    f.save()

def retention():
    f = Figure("retention",WIDTH,170)
    tags = NAMES+["KEEP","copy","invert","current_majority_KEEP_tie"]
    names = LABELS+["Keep","Copy","Invert","Majority"]
    f.text(1,11,"V2 policy",9,INK,True)
    f.text(95,11,"Faulty starts repaired",9,INK,True)
    f.text(305,11,"Working starts preserved",9,INK,True)
    f.line(1,17,507,17,INK)
    for i,(key,label) in enumerate(zip(tags,names)):
        y = 30+17*i+(4 if i>=4 else 0)
        if i==4:
            f.line(0,y-11,507,y-11)
        f.text(1,y,label,9.2,INK,i<4)
        result = S["outcomes"]["overall"][key]["all"]
        for name,x,color in (("repair",95,SEA),("preservation",305,INK)):
            count,total = result[name]
            check(total==384,"wrong start count")
            f.rect(x,y-7,146,7,GHOST)
            if count:
                f.rect(x,y-7,146*count/total,7,color)
            f.text(x+172,y,str(count),9.2,color,True,"right")
    for start in (95,305):
        for p in (0,192,384):
            f.text(start+146*p/384,166,str(p),8,TEXT,False,"center")
    f.save()


def faults():
    f = Figure("faults",248,131)
    data = json.loads((ROOT/"suite_strength/audit.json").read_bytes())['by_task']
    f.text(0,10,"Tests added",8.9,INK,True)
    f.text(247,10,"Faults missed / 100",8.9,INK,True,"right")
    f.line(0,16,247,16,INK)
    stages = (("shown","Displayed input"),("defaults","+ hidden inputs"),("primary","+ explicit options"),
              ("complete","+ independent calls"),("joint_all","+ project tests"))
    for i,(key,label) in enumerate(stages):
        n = sum(d[key]['missed'] for d in data.values())
        total = sum(d[key]['tested'] for d in data.values())
        check(total==100,"wrong mutation denominator")
        y = 30+19*i
        f.text(0,y,label,8.8,INK,i==0,limit=106)
        f.rect(111,y-7,104,7,GHOST)
        f.rect(111,y-7,104*n/100,7,RED if i==4 else INK)
        f.text(246,y,str(n),9,INK,True,"right")
    f.line(0,115,247,115)
    f.text(0,127,"Deliberately constructed changes to ten functions",8.2,TEXT)
    f.save()


def build():
    OUT.mkdir(exist_ok=True)
    decision()
    effects()
    retention()
    from .pilot import draw
    draw(Figure('delivery',WIDTH,233),json.loads((ROOT/'transfer/results.json').read_bytes()))
    from .handoff import draw as paired
    paired(Figure('handoff',WIDTH,228),json.loads((ROOT/'mailbox_control/results.json').read_bytes()))
    faults()


def compare():
    global OUT
    target = OUT
    with tempfile.TemporaryDirectory() as tmp:
        try:
            OUT = Path(tmp)
            build()
            for p in OUT.iterdir():
                check(p.read_bytes()==(target/p.name).read_bytes(),"stale graphic "+p.name)
        finally:
            OUT = target


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    if parser.parse_args().check:
        compare()
    else:
        build()
