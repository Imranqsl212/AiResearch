"""Manuscript figures from measured outcomes and conditional intervals."""
from io import BytesIO
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
import pypdfium2 as pdfium
import json
from .tables import S,NAMES,LABELS,TASKS,HERE

INK="#132E3C"
TEAL="#026B68"
MUTED="#405963"
PALE="#DFE8E7"


def graph(name,height):
    buf=BytesIO()
    c=Canvas(buf,pagesize=(480,height),invariant=1)
    def box(x,y,w,h,color):
        c.setFillColor(HexColor(color))
        c.rect(x,y,w,h,stroke=0,fill=1)
    def label(x,y,s,size=10,color=INK,font="Helvetica",center=False):
        c.setFillColor(HexColor(color))
        c.setFont(font,size)
        (c.drawCentredString if center else c.drawString)(x,y,str(s))
    def finish():
        c.showPage()
        c.save()
        out=HERE/"figures"
        out.mkdir(exist_ok=True)
        doc=pdfium.PdfDocument(buf.getvalue())
        doc[0].render(scale=4).to_pil().save(out/(name+".png"))
    return c,box,label,finish


def decision():
    _,box,label,finish=graph("decision",164)
    box(0,112,480,52,INK)
    label(13,143,"INSTALLED  A     sorted(x)                 INPUT     [8, -2, 8]",11,"#FFFFFF","Courier-Bold")
    label(13,124,"ALTERNATE  B     sorted(set(x))            OUTPUT    [-2, 8]",11,"#FFFFFF","Courier-Bold")
    for k,q in enumerate((1,9)):
        x=10+242*k
        label(x,92,"Current runner     "+str(q)+" / 10",12,TEAL,"Helvetica-Bold")
        for j in range(10):
            box(x+j*20,68,17,14,TEAL if j<q else PALE)
        label(x,47,f"Probability of request B     {q/10:.1f}",11)
        label(x,19,("KEEP   A","SWITCH   to B")[k],16,INK,"Helvetica-Bold")
    box(239,7,1,96,PALE)
    finish()


def effects():
    c,box,label,finish=graph("effects",246)
    for i,task in enumerate(TASKS):
        x=103+95*i
        label(x+39,231,task,10,INK,"Helvetica-Bold",True)
        pos=lambda value:x+(value+60)*.38
        for tick in (-50,0,50,100,150):
            box(pos(tick),29,.65,188,MUTED if tick==0 else PALE)
            if tick in (-50,0,100):
                label(pos(tick),16,tick,8.5,MUTED,center=True)
        for j,(n,l) in enumerate(zip(NAMES,LABELS)):
            y=193-j*46
            if i==0:
                label(4,y-3,l,11,INK,"Helvetica-Bold")
            r=S["planned"]["conditional_bootstrap"][task][n]
            a,b=map(pos,r["ci95_pp"])
            box(a,y-1,max(.5,b-a),2,TEAL)
            for edge in (a,b):
                box(edge-.6,y-4,1.2,8,TEAL)
            c.setFillColor(HexColor(INK))
            c.circle(pos(r["estimate_pp"]),y,3.7,fill=1,stroke=0)
            label(x+39,y-16,f"{r['estimate_pp']:+.1f}",9.5,INK,center=True)
    label(5,16,"D (pp)",10,TEAL,"Helvetica-Bold")
    finish()


def tradeoff():
    _,box,label,finish=graph("tradeoff",232)
    for j,l in enumerate(["Repair","Preservation"]):
        x=91+j*199
        label(x,216,l+"   /   384",11,INK,"Helvetica-Bold")
        for v in (0,192,384):
            box(x+v/3,5,.6,202,PALE)
    for i,(name,lab) in enumerate(zip(NAMES+["KEEP","copy","invert","current_majority_KEEP_tie"],LABELS+["Keep","Copy","Invert","Majority"])):
        r=S["outcomes"]["overall"][name]["all"]
        y=189-25*i
        label(3,y,lab,11,INK,"Helvetica-Bold" if i<4 else "Helvetica")
        for j,key in enumerate(["repair","preservation"]):
            x=91+j*199
            v=r[key][0]
            box(x,y,v/3,8,TEAL if j==0 else INK)
            label(x+136,y,v,11)
    finish()


def file_format():
    runs=json.loads((HERE/"lab/results.json").read_bytes())
    _,box,label,finish=graph("format",134)
    label(4,115,"One-file pilot",12,INK,"Helvetica-Bold")
    label(190,115,"Returned a recognized mode",10,TEAL,"Helvetica-Bold")
    label(386,115,"Correct",10,INK,"Helvetica-Bold")
    for i,(k,name) in enumerate([("strict","Bare file or KEEP"),("posthoc_unwrap","Only one enclosing fence"),("posthoc_first_block","First fenced block")]):
        v=runs[k]["by_branch"]["B"]
        y=83-34*i
        label(4,y,name,11)
        for x,key,step,color in [(190,"valid",10,TEAL),(386,"correct",4,INK)]:
            box(x,y,12*step,9,PALE)
            box(x,y,v[key]*step,9,color)
            label(x+12*step+6,y,str(v[key])+"/12",10,INK,"Helvetica-Bold")
    finish()


if __name__=="__main__":
    decision()
    effects()
    tradeoff()
    file_format()
