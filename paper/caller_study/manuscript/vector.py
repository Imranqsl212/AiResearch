"""Small format graphical entry. The editable author line needs the authors' approval."""
from pathlib import Path
import re
import json
import subprocess

from docx.enum.text import WD_ALIGN_PARAGRAPH as Align
from docx.shared import Mm,Pt
from reportlab.pdfbase import pdfmetrics as metrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from PIL import Image

from .figures import BASE,DRAFT,TARGET,INK,GRAY,COOL,WARM,LIGHT,WHITE
from .typeset import setup,write,inline,OUT,build

W,H = 50*mm,60*mm
EMBED = OUT/"Vector"
FILE = "Graphical_abstract"


def drawing(values):
    EMBED.mkdir(parents=True,exist_ok=True)
    DRAFT.mkdir(parents=True,exist_ok=True)
    fonts = Path("/System/Library/Fonts/Supplemental")
    for face,name in (("Regular","Arial.ttf"),("Bold","Arial Bold.ttf")):
        metrics.registerFont(TTFont(face,str(fonts/name)))
    pdf = DRAFT/(FILE+".pdf")
    c = Canvas(str(pdf),pagesize=(W,H),invariant=1)
    c.setTitle("Expected mismatch under three decision rules")
    c.setAuthor("Research draft")
    def label(x,y,s,size,weight=False,color=INK,end=False):
        f = "Bold" if weight else "Regular"
        width = metrics.stringWidth(s,f,size)
        left = x-width if end else x
        assert 0<=left and left+width<=W and size<=y<=H-2,(s,width)
        c.setFont(f,size)
        c.setFillColor(HexColor(color))
        c.drawString(left,H-y,s)
        return left,left+width
    def rect(x,y,w,h,fill):
        c.setFillColor(HexColor(fill))
        c.rect(x,H-y-h,w,h,fill=1,stroke=0)
    rect(0,0,W,H,WHITE)
    label(4,13,"Expected mismatch",11,True)
    label(4,26,"Seven Python packages",8.6,False,GRAY)
    rect(4,33,W-8,.6,INK)
    rows = [("fixed","Fixed rule",GRAY),("informed","Informed rule",COOL),("reversed","Reversed rule",WARM)]
    for i,(key,name,color) in enumerate(rows):
        y=49+32*i
        _,right=label(4,y,name,9,True,color)
        v=values[key]
        assert 0<=v<=1
        x,_=label(W-4,y,f"{v*100:.1f}%",9,True,color,True)
        assert x>right+4
        rect(4,y+5,W-8,6,LIGHT)
        rect(4,y+5,(W-8)*v,6,color)
    label(4,137,"0%",8,False,GRAY)
    label(W-4,137,"100%",8,False,GRAY,True)
    rect(4,144,W-8,.6,INK)
    label(4,155,"Two migration directions",8.2)
    label(4,166,"Four new inputs per package",8.2)
    c.showPage()
    c.save()
    for fmt,target,flags in (("tiff",EMBED,["-tiffcompression","lzw"]),("png",DRAFT,[])):
        subprocess.run(["pdftoppm","-singlefile","-r","600","-"+fmt,*flags,
                        str(pdf),str(target/FILE)],check=True,timeout=20)
    with Image.open(EMBED/(FILE+".tif")) as im:
        assert tuple(round(x) for x in im.info["dpi"])==(600,600)
        assert tuple(round(x/600*25.4,1) for x in im.size)==(50.0,60.0) and im.mode=="RGB"
    return DRAFT/(FILE+".png")


def entry(source,values):
    title = source.splitlines()[0].removeprefix("# ")
    summary = (BASE/"manuscript/graphical.md").read_text().strip()
    assert len(summary.split())<=80 and len(re.findall(r"[.!?](?:\s|$)",summary))<=3
    img = drawing(values)
    doc = setup(True)
    doc.core_properties.title = "Graphical abstract for "+title
    doc.add_paragraph("Graphical table of contents",style="Running")
    doc.add_paragraph(title,style="Title")
    doc.add_paragraph("[Author names pending, with an asterisk for the corresponding author]",style="Running")
    doc.add_paragraph(summary)
    p = doc.add_paragraph(style="Figure")
    p.alignment = Align.CENTER
    picture = p.add_run().add_picture(str(img),width=Mm(50),height=Mm(60))
    picture._inline.docPr.set("descr",summary)
    p.paragraph_format.space_before=Pt(12)
    write(doc,EMBED/"Graphical_entry.docx")


def manuscript(source):
    """Move figure captions to a consolidated list for separate figure upload."""
    parts = source.strip().split("\n\n")
    legends = [p for p in parts if p.startswith("**Fig ")]
    assert len(legends)>=2
    parts = [p for p in parts if not p.startswith("**Fig ")]
    point = parts.index("## Supporting information")
    parts[point:point] = ["## Figure legends",*legends]
    doc = build("\n\n".join(parts),False)
    write(doc,EMBED/"Manuscript_Vector.docx")


if __name__=="__main__":
    source = (BASE/"manuscript/article.md").read_text()
    data = json.loads((BASE/"results/summary.json").read_bytes())
    entry(source,data["callers"]["fresh"]["policies"])
    manuscript(source)
    print("Editable manuscript, graphical entry and 50 mm by 60 mm graphic checked.")
