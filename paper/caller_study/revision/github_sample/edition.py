"""Typeset two journal copies and an illustrated manuscript from the checked text."""
import csv
from datetime import datetime,timezone
import json
from pathlib import Path

from docx.shared import Inches,Pt
from .. import publish as pub
from .literal_calls import APIS

HERE=Path(__file__).resolve().parent
OUTPUT=HERE.parents[1]/"output"/"Expanded"
WORK=HERE.parents[3]/".research-state"/"github-sample-v2"/"render-work"
STATS=OUTPUT/"Statistics"
fig=pub.fig
ts=pub.ts


def sensitivity():
    """Describe observed inputs in E separately by path. T was never started."""
    with (STATS/"C_operations.csv").open() as f:
        data={(r["api"],r["subset"]):r for r in csv.DictReader(f) if r["frame"]=="E"}
    p=fig.Page(4,296)
    p.text(4,14,"Inputs that distinguish two settings",10.5,True)
    p.dot(222,10.5,1,2.7)
    p.text(230,14,"Four constructed",9,False)
    p.dot(327,10.5,0,2.7)
    p.text(335,14,"From GitHub projects",9)
    p.line(3,23,453,23,1,fig.INK)
    p.text(4,39,"Operation",9.5,True)
    order=sorted(APIS,key=str.casefold)
    for i,name in enumerate(order):
        if i%2==0:
            p.rect(2,48+20*i,452,20,"#F1F5F7")
        p.text(4,61+20*i,name,8.9)
    for left,group,label in ((129,"tests","Test paths"),(300,"other","Other paths")):
        span=100
        p.text(left,39,label,9.5,True)
        p.text(left+150,39,"Projects",8.8,True,fig.GRAY,"right")
        for n in (0,25,50,75,100):
            x=left+span*n/100
            p.line(x,46,x,248,.55,fig.RULE)
            p.text(x,262,str(n),8.5,False,fig.GRAY,"center")
        for i,name in enumerate(order):
            y=58+20*i
            r=data[name,group]
            n=int(r["projects"])
            old=left+span*float(r["old_pct"])/100
            if n:
                observed=left+span*float(r["project_pct"])/100
                p.line(old,y,observed,y,1.4,fig.GRAY)
                p.dot(old,y,1,3.1)
                p.dot(observed,y,0,2.35 if abs(old-observed)<5 else 3)
            else:
                p.dot(old,y,1,3.1)
            p.text(left+145,y+3,str(n),9,False,fig.GRAY if not n else fig.INK,"right")
    p.line(3,270,453,270,.7,fig.RULE)
    p.text(228,286,"Inputs with different outputs, percent",9.5,True,fig.INK,"center")
    p.save()


def prepare(text,illustrated=False):
    doc=pub.prepare(text,illustrated)
    for p in doc.paragraphs:
        if not illustrated and p.text=="Abstract":
            p.paragraph_format.page_break_before=True
        if not illustrated and p.text=="Introduction":
            p.paragraph_format.page_break_before=False
        if p.text.startswith(("Each entry in the last three","The selected column",
                              "Each frame contributes","Inputs are distinct","Selection uses",
                              "The original frame","Entries are percentages","The difference is")):
            p.style="Caption"
            p.paragraph_format.keep_together=True
        if p.text.startswith(("S4 File.","S5 File.","S6 File.")):
            p.paragraph_format.keep_together=True
        if p.text.startswith(("S4 File.","S5 File.")):
            p.paragraph_format.keep_with_next=True
    for i,t in enumerate(doc.tables,1):
        if i<=5:
            continue
        widths={5:[1.56,1.14,1.16,1.28,1.34],6:[1.22,1.03,1.03,1.03,1.02,1.15],
                7:[1.31,.83,.84,.77,.98,.88,.87]}[len(t.columns)]
        for j,n in enumerate(widths):
            t.columns[j].width=Inches(n)
            for cell in t.columns[j].cells:
                cell.width=Inches(n)
    return doc


def main():
    pub.OUT,pub.TMP=OUTPUT,WORK
    pub.ART=(HERE/"article.md").read_text().strip()
    ts.TEMP=WORK
    original=ts.setup
    def setup(illustrated):
        doc=original(illustrated)
        doc.core_properties.created=doc.core_properties.modified=datetime(2026,12,22,tzinfo=timezone.utc)
        return doc
    ts.setup=setup
    try:
        pub.figures()
        sensitivity()
        parts=pub.ART.split("\n\n")
        captions=[p for p in parts if p.startswith("**Fig ")]
        tables=[p for p in parts if p.startswith("**Table ")]
        if len(captions)!=4 or len(tables)<6:
            raise ValueError("missing figures or tables")
        ts.write(prepare(pub.ART,True),WORK/"Study.docx")
        ts.write(prepare(pub.ART),OUTPUT/"PLOS_ONE"/"Manuscript.docx")
        parts=[p for p in parts if p not in captions]
        point=parts.index("## Supporting information")
        parts[point:point]=["## Figure legends",*captions]
        ts.write(prepare("\n\n".join(parts)),OUTPUT/"Vector"/"Manuscript_Vector.docx")
        pub.graphical()
    finally:
        ts.setup=original


if __name__=="__main__":
    main()
