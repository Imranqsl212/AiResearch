"""Local author review PDF source, two editable submission drafts and the Graphical TOC."""
from argparse import ArgumentParser
from datetime import datetime,timezone
from pathlib import Path
import json
import re
import subprocess
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align
from docx.shared import Inches,Pt,Mm,RGBColor
from PIL import Image
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from ...manuscript import typeset as ts
from .manuscript import HERE,OUTPUT,WORK,Study,num,one
from .stats import check

WIDTHS={
 "Procedure":[1.24,.77,.68,.90,.65,1.13,1.11],
 "Profile":[.91,1.03,1.09,1.10,.72,.67,.96],
 "Change":[1.49,.64,.86,.73,.79,.88,1.09],
 "Unit":[1.22,.70,.63,.87,.74,.53,1.79],
 "Sample":[.94,.79,.72,.61,.60,.72,.59,1.51]}
NOTES=("All entries are percentages.","In each control cell","Pairs have two","The rate column",
       "Scans gives","Each row is a","Columns give","Values are","Numbers are","In this table")
STAMP=datetime(2026,12,22,tzinfo=timezone.utc)
LABEL="Language models and Python defaults"

def submission_text(source):
    """Keep scientific results intact while numbering individual PLOS uploads."""
    body,info=source.split("## Supporting information")
    body=body.replace(" The authors report no external funding.","")
    body=body.replace("S1–S4 Files retain","S1–S4 and S10–S12 Files retain")
    captions={
        2:"**S2 File. Follow-up design and first records.** Software, model inventory, small and seven batches. Extract S1, S2, S3 and S10–S12 into one folder. READ_FIRST_PLOS.md gives the instructions.",
        3:"**S3 File. Information and format comparisons.** Seven, large, matched and twelve batches with raw replies and reasons for the interrupted run.",
        10:"**S10 File. Additional follow-up records.** Cross and large batches that complete part of the S2 manifest.",
        11:"**S11 File. Repetitions and additional profiles.** Other and repeat batches that complete the S2 manifest.",
        12:"**S12 File. Additional information and format records.** Diverse, tiny and compact batches that complete the S3 manifest."}
    listing=info.strip().split("\n\n")
    check(len(listing)==9 and all(p.startswith(f"**S{i} File.") for i,p in enumerate(listing,1)),
          "supporting file labels")
    for i,p in captions.items():
        if i<=9:
            listing[i-1]=p
        else:
            listing.append(p)
    return body+"## Supporting information\n\n"+"\n\n".join(listing)+"\n"

def vector_text(source):
    """Move funding to the Vector title page. Never assert personal approval."""
    front,rest=source.split("## Abstract",1)
    fields=[
        "**Acknowledgments and funding.** The authors report no external funding. Confirm all support and obtain consent before naming any contributor.",
        "**Availability of data and code.** The study plan is public. This review copy includes the recorded results and software. Distribution checks are pending.",
        "**Competing interests.** Each author must confirm the disclosure before submission.",
        "**Ethics.** The analyses cover software and model outputs. No human ratings, patient data or animal observations are included.",
        "**Patient consent and clinical trial registration.** Neither applies to this software study.",
        "**Permissions.** The authors must confirm permission to share third-party materials.",
    ]
    return front+"\n\n".join(fields)+"\n\n## Abstract"+rest.replace(" The authors report no external funding.","")


def profile_template(root,title):
    doc=ts.setup(True)
    doc.core_properties.created=doc.core_properties.modified=STAMP
    doc.core_properties.title="Corresponding author profile"
    header=doc.sections[0].header.paragraphs[0]
    header.runs[0].text="Vector    /    Corresponding author"
    header.runs[-1].text="Private draft"
    doc.sections[0].footer.paragraphs[0].clear()
    doc.add_paragraph("Corresponding author profile",style="Title")
    doc.add_paragraph(title,style="Running")
    p=doc.add_paragraph("Complete a private copy. Use verifiable details. If a field is unavailable, indicate that and check with the journal. Remove these instructions before submission.",style="Running")
    p.paragraph_format.space_after=Pt(14)
    for label,hint in [("Name","Full name as listed in the manuscript"),
                       ("Affiliation","Institution, city and country"),
                       ("Institutional email","Address issued by the institution"),
                       ("Institutional profile","Link on the institution’s website"),
                       ("Google Scholar","Public profile link"),("ORCID","Verified ORCID link")]:
        p=doc.add_paragraph()
        p.add_run(label+"   ").bold=True
        p.add_run("["+hint+"]").font.color.rgb=RGBColor.from_string("365F70")
        p.paragraph_format.space_after=Pt(11)
    doc.add_heading("Recent publications",1)
    doc.add_paragraph("List up to ten published papers, most recent first. Include a link where available. State if there are no published papers. Do not present a protocol or an unpublished manuscript as a publication.",style="Running")
    p=doc.add_paragraph("[Year, title, journal and DOI or link]")
    p.runs[0].font.color.rgb=RGBColor.from_string("365F70")
    ts.write(doc,root/"Vector/Corresponding_author_profile.docx")


def prepare(source,illustrated=False,journal="",appendix=False):
    if journal=="PLOS ONE":
        source=submission_text(source)
    if journal=="Vector":
        parts=vector_text(source).strip().split("\n\n")
        captions=[p for p in parts if p.startswith("**Fig ")]
        check(len(captions)==4,"illustrations")
        parts=[p for p in parts if p not in captions]
        n=parts.index("## Supporting information")
        parts[n:n]=["## Figure legends",*captions]
        source="\n\n".join(parts)
    doc=ts.build(source,illustrated)
    doc.core_properties.created=doc.core_properties.modified=STAMP
    doc.core_properties.subject="Paired program choices, exact execution outcomes and test adequacy"
    doc.core_properties.keywords="software testing, Python, language models, default arguments"
    head=doc.sections[0].header.paragraphs[0]
    head.runs[0].text="S7 File   /   Methods and supporting results" if appendix else LABEL
    head.runs[-1].text=(journal+"   /   " if journal else "")+"Author review"
    if illustrated:
        for name,size,space in (("Normal",11.5,1.10),("Reference",10.5,1.08),("Heading 1",15,1.10),
                                ("Heading 2",12.8,1.10),("Heading 3",11.8,1.10),("Title",20,1.08)):
            st=doc.styles[name]
            st.font.size=Pt(size)
            st.paragraph_format.line_spacing=space
        for name in ("Heading 1","Heading 2","Heading 3","Title"):
            st=doc.styles[name]
            st.font.name="Arial"
            st.font.color.rgb=RGBColor.from_string("103D50")
        doc.styles["Heading 2"].paragraph_format.space_before=Pt(10)
        doc.styles["Normal"].paragraph_format.space_after=Pt(5)
    if not illustrated:
        doc.styles["Caption"].paragraph_format.line_spacing=2
        doc.styles["Title"].font.size=Pt(18)
    doc.styles["Table text"].font.size=Pt(10)
    for p in doc.paragraphs:
        s=p.text
        fmt=p.paragraph_format
        if s.startswith(NOTES):
            p.style="Caption"
            fmt.keep_together=True
            fmt.keep_with_next=False
            fmt.space_before=Pt(5)
            fmt.space_after=Pt(7)
        if journal=="Vector" and s.startswith(("Acknowledgments and funding.","Availability of data and code.",
                "Competing interests.","Ethics.","Patient consent and clinical trial registration.","Permissions.")):
            fmt.space_before=Pt(5)
            fmt.line_spacing=1.3
        if s=="Abstract" and not illustrated:
            fmt.page_break_before=True
        if s=="Introduction" and not illustrated:
            fmt.page_break_before=False
        if re.match(r"^Fig [0-9]+\. ",s) and journal=="Vector":
            fmt.space_before=Pt(6)
        if re.match(r"^S[1-9][0-9]? File\.",s):
            fmt.keep_together=True
            fmt.keep_with_next=journal=="PLOS ONE" and s.startswith(("S10 File.","S11 File."))
        if p.style.name=="Reference":
            fmt.widow_control=True
            fmt.keep_together=True
        if p.style.name=="Caption":
            fmt.keep_together=True
        if p.style.name=="Normal":
            fmt.widow_control=True
        if s.startswith("Short title.") or s.startswith("Author information."):
            fmt.keep_with_next=s.startswith("Short title.")
        if s.startswith("Keywords."):
            fmt.keep_with_next=False
        if s=="References":
            fmt.keep_with_next=True
        if p.style.name=="Heading 2" and s.startswith("When changing a display"):
            fmt.keep_together=True
    for index,t in enumerate(doc.tables):
        key=t.cell(0,0).text
        widths=WIDTHS.get(key) if not appendix else None
        if widths:
            check(len(widths)==len(t.columns) and abs(sum(widths)-6.48)<.02,"width "+key)
            for i,n in enumerate(widths):
                t.columns[i].width=Inches(n)
                for cell in t.columns[i].cells:
                    cell.width=Inches(n)
        for i,r in enumerate(t.rows):
            for cell in r.cells:
                p=cell.paragraphs[0]
                fmt=p.paragraph_format
                fmt.space_before=Pt(2.1)
                fmt.space_after=Pt(2.1)
                fmt.keep_with_next=(len(t.rows)<12 or i==0)
                if illustrated and i==0:
                    props=cell._tc.get_or_add_tcPr()
                    shade=props.find(ts.qn("w:shd"))
                    if shade is not None:
                        shade.set(ts.qn("w:fill"),"16475B")
                    for run in p.runs:
                        run.font.color.rgb=RGBColor.from_string("FFFFFF")
                if key=="Procedure" and cell._tc.getparent().find(ts.qn("w:tc")).xpath(".//w:t")[0].text=="Mean":
                    for run in p.runs:
                        run.bold=True
    if not appendix:
        check(len(doc.tables)==5 and len(doc.inline_shapes)==(4 if illustrated else 0),"edition objects")
    return doc

def graphical(source,root,plots,stats):
    """Small, standalone 50 by 60 mm diagram of the verified TOML example."""
    folder=root/"Vector"
    folder.mkdir(exist_ok=True,parents=True)
    W,H=50*mm,60*mm
    for key,name in (("regular","Arial.ttf"),("bold","Arial Bold.ttf")):
        pdfmetrics.registerFont(TTFont(key,str(Path("/System/Library/Fonts/Supplemental")/name)))
    proof=json.loads((stats/"Diagnostics/toml_example.json").read_bytes())
    x,y=proof["selections"]
    check(x["read"]=="a\r\nb" and y["read"]=="a\nb" and x["fixed"]==y["fixed"]
          and (x["answer"],y["answer"])==("A","B"),"graphical entry")
    pdf=plots/"Graphical_abstract.pdf"
    c=Canvas(str(pdf),pagesize=(W,H),invariant=1)
    c.setTitle("One order change, two passing files")
    c.setAuthor("")
    dark,light,teal,rust="#122F40","#ECF3F5","#035C7B","#993D15"
    def label(cx,y,s,size=8.5,bold=False,col=dark,extent=W-3):
        f="bold" if bold else "regular"
        w=pdfmetrics.stringWidth(s,f,size)
        check(w<=extent and w/2<=cx<=W-w/2 and size<=y<=H-1.5,"graphical text "+s)
        c.setFont(f,size)
        c.setFillColor(HexColor(col))
        c.drawCentredString(cx,H-y,s)
    def block(x,y,w,h,color):
        c.setFillColor(HexColor(color))
        c.rect(x,H-y-h,w,h,stroke=0,fill=1)
    mid=W/2
    label(mid,11,"Same odds, different files",9.6,True)
    label(mid,23,"A is more likely in both",8.5)
    for j,(left,col,item) in enumerate(((0,teal,x),(mid+1,rust,y))):
        block(left,30,mid-1,31,light)
        a=left+(mid-1)/2
        for k in range(2):
            v=(j+k)%2
            label(a,42+12*k,["A     90%","B     10%"][v],8.8,True,dark,mid-2)
        label(a,74,"Olmo 3 chose",8.2,False,dark,mid-2)
        label(a,88,"File "+item["answer"],10,True,col,mid-2)
    block(0,95,W,27,dark)
    label(mid,106,'Both pass the test',8.5,True,"#FFFFFF")
    label(mid,117,'on the string "short"',8.5,False,"#FFFFFF")
    label(mid,135,'Read back "a\\r\\nb"',8.6,True)
    for i,t in enumerate(('"a\\r\\nb"','"a\\nb"')):
        label((.5+i)*mid,150,t,10,True,(teal,rust)[i],mid-2)
    label(mid,165,"File B loses one character",8.5)
    c.showPage()
    c.save()
    for fmt,where,flags in (("tiff",folder,["-tiffcompression","lzw"]),("png",plots,[])):
        subprocess.run(["pdftoppm","-singlefile","-r","600","-"+fmt,*flags,
                        str(pdf),str(where/"Graphical_abstract")],check=True,timeout=30)
    with Image.open(folder/"Graphical_abstract.tif") as im:
        check(tuple(round(x) for x in im.info["dpi"])==(600,600) and
              tuple(round(n/600*25.4,1) for n in im.size)==(50,60),"graphic resolution")
    summary=("We tested how language models chose between two Python clients for each of 30 libraries. "
        "In the illustrated case, exchanging two probability lines changed which file Olmo 3 chose. "
        "Both files passed the same check, but only one preserved the original line endings after writing and reading a TOML document.")
    check(len(summary.split())<=80 and len(re.findall(r"[.!?](?:\s|$)",summary))<=3,"entry length")
    title=source.splitlines()[0][2:]
    doc=ts.setup(True)
    doc.core_properties.created=doc.core_properties.modified=STAMP
    doc.core_properties.title=title
    header=doc.sections[0].header.paragraphs[0]
    header.runs[0].text=LABEL
    header.runs[-1].text="Vector   /   Author review"
    doc.add_paragraph("Graphical table of contents",style="Running")
    doc.add_paragraph(title,style="Title")
    doc.add_paragraph("The authors’ names and corresponding-author designation await confirmation.",style="Running")
    doc.add_paragraph(summary)
    p=doc.add_paragraph(style="Figure")
    p.alignment=Align.CENTER
    p.add_run().add_picture(str(plots/"Graphical_abstract.png"),width=Mm(50),height=Mm(60))._inline.docPr.set("descr",summary)
    p.paragraph_format.space_before=Pt(12)
    doc.add_paragraph("OpenAI Codex (GPT-6) wrote the drawing code. The illustrated choices and readbacks are documented in Fig 1 and S8 File.",style="Running")
    ts.write(doc,folder/"Graphical_entry.docx")

def build(out,work,source,stats,appendix):
    ts.TEMP=work
    (work/"plos_upload_text.md").write_text(submission_text(source))
    (work/"vector_upload_text.md").write_text(vector_text(source))
    profile_template(out,source.splitlines()[0][2:])
    ts.write(prepare(source,True),work/"Study.docx")
    ts.write(prepare(source,False,"PLOS ONE"),out/"PLOS_ONE/Manuscript.docx")
    ts.write(prepare(source,False,"Vector"),out/"Vector/Manuscript_Vector.docx")
    graphical(source,out,work/"plots",stats)
    if appendix and appendix.is_file():
        ts.write(prepare(appendix.read_text(),True,appendix=True),work/"S7_File.docx")
    print("Created reader copy, two manuscript drafts and graphical entry")

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--preview",type=Path)
    a=p.parse_args()
    if a.preview:
        build(a.preview,a.preview,(a.preview/"article-preview.md").read_text(),a.preview,a.preview/"s7-preview.md")
    else:
        build(OUTPUT,WORK/"render",(HERE/"article.md").read_text(),OUTPUT/"Statistics",HERE/"supplement.md")
