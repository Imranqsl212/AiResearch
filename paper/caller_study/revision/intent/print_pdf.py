"""Typeset a searchable local reading edition without loading an office suite.

The manuscript and supporting information are both read from the same markdown
as the editable files. No model or remote service is used.
"""
from __future__ import annotations
from argparse import ArgumentParser
from html import escape
from pathlib import Path
import re
from xml.sax.saxutils import quoteattr

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, Table, TableStyle
from reportlab.platypus import Image, KeepTogether, Spacer, CondPageBreak, PageBreak
from reportlab.lib.utils import ImageReader
from .manuscript import HERE,OUTPUT,WORK
from .stats import check

W,H=letter
L=66
C=W-2*L
DARK="#102E3E"
INK="#192E39"
SUB="#435B67"
TEAL="#0A5B68"
LIGHT="#E8F2F3"
BLUE="#015D80"
COPPER="#934121"
RULE="#B7C8CF"
HEADER="Language models and Python defaults"
PARTS=re.compile(r'(\*\*[^*]+\*\*|\[[^\]]+\]\(https?://[^)]+\)|\x60[^\x60]+\x60|\[\d+(?:,\s*\d+)*\])')

def fonts():
    folder=Path("/System/Library/Fonts/Supplemental")
    for family,file in (("Paper","Times New Roman"),("Sans","Arial")):
        files=[("",""),("B"," Bold"),("I"," Italic"),("BI"," Bold Italic")]
        for code,suffix in files:
            pdfmetrics.registerFont(TTFont(family+code,str(folder/(file+suffix+".ttf"))))
        pdfmetrics.registerFontFamily(family,normal=family,bold=family+"B",italic=family+"I",boldItalic=family+"BI")

def style(name,font,size,lead,color=INK,after=0,before=0,**kwargs):
    return ParagraphStyle(name,fontName=font,fontSize=size,leading=lead,textColor=colors.HexColor(color),
                         spaceAfter=after,spaceBefore=before,allowWidows=0,allowOrphans=0,**kwargs)

def styles():
    return {
        "main":style("Body","Paper",11.65,14.8,after=6),
        "abstract":style("Abstract","Paper",11.7,15.0,after=6),
        "title":style("Title","SansB",22,25.3,DARK,9,1,keepWithNext=1),
        "heading":style("Section","SansB",15.5,18.6,TEAL,6,10,keepWithNext=1),
        "sub":style("Topic","SansB",12.35,14.9,DARK,5,7,keepWithNext=1),
        "info":style("Matter","Sans",9.35,12.4,SUB,5),
        "cap":style("Caption","Paper",10.3,12.9,DARK,7,3),
        "name":style("Name","SansB",10.25,12.6,DARK,5,6,keepWithNext=1),
        "note":style("Note","Paper",10.25,12.8,SUB,7,3),
        "ref":style("Reference","Paper",10.45,13.05,INK,5,leftIndent=20,firstLineIndent=-20),
        "file":style("Dataset","Paper",11.4,14.4,INK,6)
    }

def inline(value):
    out=[]
    for s in PARTS.split(value):
        if not s:
            continue
        if s.startswith("**") and s.endswith("**"):
            out.append("<b>"+escape(s[2:-2])+"</b>")
        elif s.startswith(chr(96)) and s.endswith(chr(96)):
            out.append("<i>"+escape(s[1:-1])+"</i>")
        elif s.startswith("[") and "](http" in s:
            label,link=s[1:-1].split("](",1)
            out.append('<a color="'+BLUE+'" href='+quoteattr(link)+'>'+escape(label)+'</a>')
        elif re.fullmatch(r"\[[1-9]\d*(?:,\s*[1-9]\d*)*\]",s):
            ids=re.findall(r"\d+",s)
            out.append("["+", ".join('<a color="'+BLUE+'" href="#ref'+n+'">'+n+'</a>' for n in ids)+"]")
        else:
            out.append(escape(s))
    return "".join(out)

def standard(canvas_obj,doc):
    c=canvas_obj
    c.saveState()
    c.setStrokeColor(colors.HexColor(RULE))
    c.setLineWidth(.6)
    c.line(L,H-43,W-L,H-43)
    c.setLineWidth(1.8)
    c.setStrokeColor(colors.HexColor(TEAL))
    c.line(L,H-43,L+39,H-43)
    c.setFillColor(colors.HexColor(DARK))
    c.setFont("SansB",8.7)
    c.drawString(L,H-34,doc.headline)
    c.setFont("Sans",8.7)
    c.setFillColor(colors.HexColor(SUB))
    c.drawRightString(W-L,H-34,"Author review    /    22 December 2026")
    c.setFont("Sans",8.5)
    c.drawString(L,32,doc.section)
    c.setFont("SansB",9.0)
    c.drawRightString(W-L,32,("S7   /   " if doc.appendix else "")+str(doc.page))
    c.restoreState()

class Reader(BaseDocTemplate):
    def __init__(self,filename,title,appendix):
        super().__init__(str(filename),pagesize=letter,leftMargin=L,rightMargin=L,
                         title=title,author="",subject="Expected loss and software behavior")
        self.appendix=appendix
        self.headline="S7 File    /    Methods and supporting results" if appendix else HEADER
        self.section="Supporting information" if appendix else "Research article"
        self.outline=0
        self.addPageTemplates(PageTemplate(id="Read",frames=[
            Frame(L,52,C,H-110,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0,id="body")],
            onPage=standard))
    def afterFlowable(self,f):
        if hasattr(f,"label"):
            title,level=f.label
            key="head"+str(self.outline)
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(title,key,level=level,closed=False)
            self.outline+=1
            if level==0:
                self.section=title

def table_widths(rows,main):
    # Reserve unbroken widths for numbers. Allocate the remaining width to labels.
    header=rows[0]
    size=9.45 if main else 9.2
    body=[[" ".join(x.split()) for x in row] for row in rows]
    def measure(col,fn):
        return max(pdfmetrics.stringWidth(piece,"SansB" if i==0 else "Sans",size)
                   for i,x in enumerate(col) for piece in fn(x))
    cols=list(zip(*body,strict=True))
    natural=[measure(col,lambda x:[x])+10 for col in cols]
    minsize=[measure(col,lambda x:x.split())+9 for col in cols]
    if sum(minsize)>C:
        ratio=C/sum(minsize)
        size=round(size*ratio-.25,2)
        check(size>=8,"wide table "+repr(header))
        natural=[measure(col,lambda x:[x])+9 for col in cols]
        minsize=[measure(col,lambda x:x.split())+9 for col in cols]
    if sum(natural)<=C:
        widths=[a*C/sum(natural) for a in natural]
    else:
        gap=(C-sum(minsize))/(sum(natural)-sum(minsize))
        widths=[a+(b-a)*gap for a,b in zip(minsize,natural)]
    return size,widths

def tabulate(s,main):
    rows=[[x.strip() for x in r.strip("|").split("|")] for r in s.splitlines()]
    marks=rows.pop(1)
    size,widths=table_widths(rows,main)
    data=[]
    highlights=[]
    for i,row in enumerate(rows):
        hilite=main and row[0] in ("Mean","All E","Four displays","Probability rows")
        if hilite:
            highlights.append(i)
        values=[]
        for j,entry in enumerate(row):
            num=marks[j].endswith(":") and (main or not re.search("[a-zA-Z]",entry.replace(" to "," ")))
            t=style("Table","SansB" if i==0 or hilite else "Sans",size,size+2.1,
                    "#FFFFFF" if i==0 else (DARK if hilite else INK),
                    alignment=TA_RIGHT if num or i==0 and j else TA_LEFT)
            values.append(Paragraph(inline(entry),t))
        data.append(values)
    t=Table(data,colWidths=widths,repeatRows=1,hAlign="LEFT",splitByRow=1)
    opt=[("BACKGROUND",(0,0),(-1,0),colors.HexColor("#164658")),
         ("VALIGN",(0,0),(-1,-1),"MIDDLE"),("LINEBELOW",(0,1),(-1,-1),.32,colors.HexColor("#CAD8DD")),
         ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F4F7F8")])]
    for i in highlights:
        opt.append(("BACKGROUND",(0,i),(-1,i),colors.HexColor("#DEEFF1")))
    for side in ("TOP","BOTTOM","RIGHT","LEFT"):
        opt.append((side+"PADDING",(0,0),(-1,-1),3.7 if side in ("RIGHT","LEFT") else 3.3))
    t.setStyle(TableStyle(opt))
    return t,len(data)

def typeset(source,out,plots,appendix=False):
    styleset=styles()
    parts=source.strip().split("\n\n")
    for key in ("Paper","Sans"):
        face=pdfmetrics.getFont(key).face
        absent=sorted(set(c for c in source if ord(c)>127 and not face.charToGlyph.get(ord(c))))
        check(not absent,("unsupported characters",key,absent))
    check(parts[0].startswith("# "),"missing title")
    page=Reader(out,parts[0][2:],appendix)
    story=[]
    section=""
    n=0
    figures=tables=0
    while n<len(parts):
        s=parts[n].strip()
        n+=1
        if not s:
            continue
        if s.startswith("# "):
            story.append(Paragraph(inline(s[2:]),styleset["title"]))
        elif s.startswith("##"):
            large=s.startswith("## ")
            head=s.lstrip("# ").strip()
            if large:
                section=head
            minimum=420 if head=="Supporting information" else (77 if large else 63)
            if n<len(parts) and parts[n].startswith("### "):
                # Keep the parent heading, first subsection and at least two lines together.
                minimum=max(minimum,138)
            story.append(CondPageBreak(minimum))
            heading=Paragraph(inline(head),styleset["heading" if large else "sub"])
            heading.label=(head,0 if large else 1)
            story.append(heading)
        elif s.startswith("**Fig "):
            figures+=1
            check(s.startswith("**Fig "+str(figures)+"."),"figure ordering")
            fn=plots/f"Fig{figures}.png"
            w,h=ImageReader(str(fn)).getSize()
            width=min(C-8,470,487*w/h)
            img=Image(str(fn),width=width,height=width*h/w,lazy=2)
            story.append(KeepTogether([Spacer(1,6),img,Spacer(1,3),Paragraph(inline(s),styleset["cap"])]))
        elif s.startswith("**Table "):
            tables+=1
            head=Paragraph(inline(s.replace("**","")),styleset["name"])
            t,k=tabulate(parts[n],not appendix)
            n+=1
            group=[head,t]
            # ReportLab otherwise treats a kept table as an independent object
            # and may leave its subsection title at the foot of the previous page.
            if k<=11 and story and hasattr(story[-1],"label"):
                group.insert(0,story.pop())
            if n<len(parts) and not parts[n].startswith(("*","#","|")) and (not appendix or len(parts[n])<525):
                group.append(Paragraph(inline(parts[n]),styleset["note"]))
                n+=1
            if appendix and k<=11 and n+2==len(parts) and all(
                    not q.startswith(("#","*","|")) for q in parts[n:]):
                # Keep the final interpretation with the evidence it describes.
                group.extend(Paragraph(inline(q),styleset["main"]) for q in parts[n:])
                n=len(parts)
            if k<=11:
                story.append(KeepTogether(group))
            else:
                story.extend([CondPageBreak(160),*group])
        elif s.startswith("|"):
            raise ValueError("Uncaptioned table")
        elif s.startswith(("**Short title.","**Author information.","**Keywords.")):
            story.append(Paragraph(inline(s),styleset["info"]))
        elif section=="References":
            pattern=re.match(r"^(\d+)\. ",s)
            check(bool(pattern),"reference label")
            body='<a name="ref'+pattern[1]+'"/>'+inline(s)
            story.append(KeepTogether([Paragraph(body,styleset["ref"])]))
        elif s.startswith("**S") and " File." in s:
            story.append(KeepTogether([Paragraph(inline(s),styleset["file"])]))
        else:
            story.append(Paragraph(inline(s),styleset["abstract" if section=="Abstract" else "main"]))
    if not appendix:
        check((figures,tables)==(4,5),"table count")
    else:
        check(figures==0 and tables>=19,"appendix count")
    def writer(*a,**k):
        k.update(invariant=1,pageCompression=1)
        return canvas.Canvas(*a,**k)
    page.build(story,canvasmaker=writer)
    print(out.name,page.page,"pages",out.stat().st_size,"bytes")

if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("target",choices=("study","supplement"))
    ap.add_argument("--preview",type=Path)
    opt=ap.parse_args()
    fonts()
    s7=opt.target=="supplement"
    if opt.preview:
        source=opt.preview/("s7-preview.md" if s7 else "article-preview.md")
        dest=plots=opt.preview
    else:
        source=HERE/("supplement.md" if s7 else "article.md")
        dest=OUTPUT
        plots=WORK/"render"
    out=dest/("S7_File.pdf" if s7 else "Study.pdf")
    typeset(source.read_text(),out,plots/"plots",s7)
