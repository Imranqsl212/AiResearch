"""Paginated source, measured one-line table widths and deterministic PDF metadata."""
import re
from html import escape
from pathlib import Path
import reportlab
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle, Image
from pypdf import PdfReader
from .tables import HERE,generate

FONT=Path(reportlab.__file__).parent/"fonts"
for key,file in [("Book","Vera"),("Strong","VeraBd")]:
    pdfmetrics.registerFont(TTFont(key,str(FONT/(file+".ttf"))))
INK=HexColor("#132E3C")
TEAL=HexColor("#026B68")
PALE=HexColor("#E6EFEF")
MUTED=HexColor("#455965")
WHITE=HexColor("#FFFFFF")
W=495
AUTHOR="Imran Zakirov, Nuriya Iosifova, Anna Kramich"


def table(raw):
    head,sep,*body=[list(map(str.strip,line.strip("|").split("|"))) for line in raw.splitlines()]
    data=[head]+body
    if not all(len(r)==len(head) for r in data):
        raise ValueError("columns")
    for size in (10,9.7,9.4,9,8.7,8.4):
        widths=[max(pdfmetrics.stringWidth(v,"Strong" if i==0 else "Book",size)
                    for i,v in enumerate(col))+10 for col in zip(*data)]
        if sum(widths)<=W:
            break
    else:
        raise ValueError(head)
    widths=[w+(W-sum(widths))/len(head) for w in widths]
    style=TableStyle([("FONTNAME",(0,0),(-1,0),"Strong"),("FONTNAME",(0,1),(-1,-1),"Book"),
          ("FONTSIZE",(0,0),(-1,-1),size),("LEADING",(0,0),(-1,-1),size+2),
          ("LEFTPADDING",(0,0),(-1,-1),5),("RIGHTPADDING",(0,0),(-1,-1),5),
          ("BACKGROUND",(0,0),(-1,0),INK),("TEXTCOLOR",(0,0),(-1,0),WHITE),
          ("TEXTCOLOR",(0,1),(-1,-1),INK),("ROWBACKGROUNDS",(0,1),(-1,-1),[PALE,WHITE]),
          ("ALIGN",(1,0),(-1,-1),"RIGHT"),("LINEBELOW",(0,-1),(-1,-1),.6,TEAL)])
    return Table(data,colWidths=widths,style=style)


def blocks(page,size):
    def para(t,pt,font="Book",color=INK,lead=1.31):
        return Paragraph(escape(t),ParagraphStyle("body",fontName=font,fontSize=pt,leading=pt*lead,textColor=color))
    for raw in page.strip().split("\n\n"):
        r=raw.strip()
        if r.startswith("# "):
            yield para(r[2:],21,"Strong",INK,1.16),6
        elif r.startswith("## "):
            yield para(r[3:],15.6,"Strong",TEAL),13
        elif r.startswith("### "):
            yield para(r[4:],12.2,"Strong",TEAL),5
        elif r.startswith("|"):
            yield table(r),12
        elif r.startswith("!["):
            title,file=re.fullmatch(r"!\[(.*)\]\((.+)\)",r).groups()
            img=Image(str(HERE/file))
            ratio=img.imageHeight/img.imageWidth
            img.drawWidth=470
            img.drawHeight=470*ratio
            yield img,5
            yield para(title,9.3,"Book",MUTED),12
        elif r.startswith("**"):
            yield para(r.strip("*"),9.3 if r.startswith("**Table") else 10.4,"Strong"),6
        elif r:
            yield para(r,size),9


def render(src,blind):
    text=generate(src)
    src.with_suffix(".md").write_text(text)
    name=src.stem
    if blind:
        text=text.replace(AUTHOR,"Anonymous review copy")
        if name=="manuscript":
            name="anonymous"
            (HERE/(name+".md")).write_text(text)
    path=HERE/(name+".pdf")
    c=Canvas(str(path),pagesize=(595,842),invariant=True)
    c.setTitle("When Should a Model Put the Bug Back?  /  "+name.capitalize())
    c.setAuthor("" if blind else AUTHOR)
    pages=text.split("\n---\n")
    for i,page in enumerate(pages,1):
        for s in [11,10.8,10.6,10.4,10.2,10,9.8,9.6,9.4,9.2]:
            parts=[(p,p.wrap(W,740)[1],g) for p,g in blocks(page,s)]
            height=sum(h+g for p,h,g in parts)
            if height<749:
                break
        else:
            raise ValueError((name,i,height))
        print(name,i,s,round(height))
        c.setFillColor(TEAL)
        c.rect(50,797,W,1.2,fill=1,stroke=0)
        c.setFont("Strong",8.5)
        c.drawString(50,805,"SOFTWARE ENGINEERING     /     EXECUTION HISTORY")
        c.drawRightString(545,805,"SUPPLEMENT" if name=="supplement" else "RESEARCH DRAFT")
        c.setFillColor(MUTED)
        c.setFont("Book",9)
        c.drawString(50,29,"When Should a Model Put the Bug Back?")
        c.drawRightString(545,29,f"{i}   /   {len(pages)}")
        y=780
        for p,h,g in parts:
            y-=h
            p.drawOn(c,50 if not isinstance(p,Image) else 62,y)
            y-=g
        c.showPage()
    c.save()
    pdf=PdfReader(path)
    full=" ".join(p.extract_text() for p in pdf.pages)
    if len(pdf.pages)!=len(pages) or blind and re.search(r"Zakirov|Kramich|Iosifova",full+str(pdf.metadata),re.I):
        raise ValueError("page or byline mismatch")
    for label in re.findall(r"(?:Table|Figure) \d+\.",text):
        if label not in full:
            raise ValueError(label)


if __name__=="__main__":
    render(HERE/"manuscript.src",False)
    render(HERE/"manuscript.src",True)
    if (HERE/"supplement.src").exists():
        render(HERE/"supplement.src",True)
