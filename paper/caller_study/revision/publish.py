"""Build the two review manuscripts, illustrations and S4 from verified tables.

Run as a module with python-docx, ReportLab, Pillow, Poppler on PATH and Arial
in /System/Library/Fonts/Supplemental. The statistical replay uses none of these.
"""
import csv
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from docx.shared import Inches, Pt, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align

from ..manuscript import figures as fig, typeset as ts
from ..manuscript import vector
from .metrics import ORDER

HERE = Path(__file__).resolve().parent
OUT = HERE.parent/"output/Combined"
ST = OUT/"Statistics"
TMP = HERE.parents[2]/".research-state/kaggle-followup/review"
ART = (HERE/"article.md").read_text().strip()


def read(name):
    with (ST/(name+".csv")).open() as stream:
        rows = {r["id"]:r for r in csv.DictReader(stream)}
    assert list(rows)==ORDER
    return rows


def figures():
    for face,file in (("arial","Arial.ttf"),("arialBold","Arial Bold.ttf")):
        fig.metrics.registerFont(fig.TTFont(face,str(Path("/System/Library/Fonts/Supplemental")/file)))
    fig.TARGET, fig.DRAFT = OUT/"figures", TMP/"plots"
    for path in (fig.TARGET,fig.DRAFT):
        path.mkdir(parents=True,exist_ok=True)
    fig.first()
    names,aid,transfer = read("profiles"),read("aid"),read("transfer")
    for idx in (2,3):
        p = fig.Page(idx,356)
        axes = ([(114,125,"Individual decisions"),(293,125,"Complete blocks")] if idx==2
                else [(125,222,"Reduction in expected mismatch")])
        p.text(3,13,"Model profile",9.5,True)
        p.line(2,22,453,22,.8,fig.INK)
        if idx==3:
            p.text(453,13,"Control / 96",9.5,True,where="right")
        for i,f in enumerate(ORDER):
            y=39+19*i
            emp = idx==2 and f in ("a7","c7")
            if emp:
                p.rect(2,y-12,451,18,"#E7F3F8")
            p.text(4,y,names[f]["profile"]+(" *" if emp else ""),9,emp)
        for j,(start,span,title) in enumerate(axes):
            def x(n):
                assert -5<=n<=35
                return start + span*(n+5)/40
            p.text(start,13,title,9.5,True)
            for n in (0,10,20,30):
                p.line(x(n),26,x(n),317,.95 if n==0 else .46,fig.GRAY if n==0 else fig.RULE)
                p.text(x(n),330,str(n),9,False,fig.GRAY,"center")
            p.text(start+span/2,347,"Percentage points",9,False,fig.GRAY,"center")
            for i,f in enumerate(ORDER):
                y=39+19*i
                if idx==2:
                    row,pre=aid[f],("item_" if j==0 else "")
                    lo,mid,hi=[float(row[pre+k]) for k in ("q025_pp","delta_pp","q975_pp")]
                    passed=True
                else:
                    row=transfer[f]
                    lo,mid,hi=[100*float(row["loss_reduction_"+k]) for k in ("q025","estimate","q975")]
                    minimum=min(int(row["target_0"]),int(row["target_1"]))
                    passed=minimum>=72
                    p.text(448,y,str(minimum),9,passed,fig.COOL if passed else fig.GRAY,"right")
                color=fig.COOL if j==0 and passed else fig.WARM
                p.line(x(lo),y-3,x(hi),y-3,1.35,color)
                for pt in (lo,hi):
                    p.line(x(pt),y-5.5,x(pt),y-.5,.85,color)
                p.dot(x(mid),y-3,0 if color==fig.COOL else 1,2.55)
                p.text(start+span+32,y,f"{mid:.1f}".replace("-","−"),9,False,color,"right")
        p.save()


def prepare(text,illustrated=False):
    doc=ts.build(text,illustrated)
    for p in doc.paragraphs:
        if p.text.startswith(("S1 File.","S2 File.","S3 File.","S4 File.")):
            p.paragraph_format.keep_together=True
        if p.text.startswith(("S1 File.", "S2 File.", "S3 File.")):
            p.paragraph_format.keep_with_next=True
        if p.text.startswith(("Retain and change","Each row has 960","Each row covers 24","The totals exclude")):
            p.style="Caption"
            p.paragraph_format.keep_together=True
    for table in doc.tables:
        widths = {5:[2.43,.8,1.14,1.14,.97],7:[1.85,.62,.70,.78,.82,1.13,.58]}
        cols=len(table.columns)
        if cols==6:
            w=([.86,1.05,1.25,.96,1.27,1.09] if table.cell(0,0).text=="Profile" else
               [1.48,.63,1.13,.94,.97,1.33])
        else:
            w=widths[cols]
        for i,n in enumerate(w):
            table.columns[i].width=Inches(n)
            for cell in table.columns[i].cells:
                cell.width=Inches(n)
        for cell in table.rows[-1].cells:
            cell.paragraphs[0].paragraph_format.keep_with_next=True
    return doc


def graphical():
    vector.EMBED = OUT/"Vector"
    vector.DRAFT = TMP/"plots"
    import json
    values=json.loads((HERE.parent/"results/summary.json").read_bytes())["callers"]["fresh"]["policies"]
    img=vector.drawing(values)
    title=ART.splitlines()[0][2:]
    text=("We tested whether language models changed their choice of Python defaults when "
          "the reliability of an example reversed. On separate executable tests, a rule "
          "using that reliability reduced expected output mismatch from 26.8% to 15.4%. "
          "Three of seven packages accounted for the improvement.")
    doc=ts.setup(True)
    doc.core_properties.title=title
    doc.add_paragraph("Graphical table of contents",style="Running")
    doc.add_paragraph(title,style="Title")
    doc.add_paragraph("Author names and corresponding author designation await approval.",style="Running")
    doc.add_paragraph(text)
    p=doc.add_paragraph(style="Figure")
    p.alignment=Align.CENTER
    p.add_run().add_picture(str(img),width=Mm(50),height=Mm(60))._inline.docPr.set("descr",text)
    p.paragraph_format.space_before=Pt(12)
    ts.write(doc,vector.EMBED/"Graphical_entry.docx")


def documents():
    ts.TEMP=TMP
    ts.write(prepare(ART,True),TMP/"Study.docx")
    ts.write(prepare(ART),OUT/"PLOS_ONE/Manuscript.docx")
    parts=ART.split("\n\n")
    captions=[p for p in parts if p.startswith("**Fig ")]
    assert len(captions)==3
    parts=[p for p in parts if p not in captions]
    point=parts.index("## Supporting information")
    parts[point:point]=["## Figure legends",*captions]
    ts.write(prepare("\n\n".join(parts)),OUT/"Vector/Manuscript_Vector.docx")


def tables():
    csvs=sorted(ST.glob("*.csv"))
    assert len(csvs)==22
    with ZipFile(OUT/"S4_File.zip","w") as z:
        for f in [HERE/"TABLES.md",ST/"verified.json",*csvs]:
            z.writestr(ZipInfo(f.name),f.read_bytes(),compress_type=ZIP_DEFLATED,compresslevel=6)


if __name__=="__main__":
    tables()
    figures()
    graphical()
    documents()
