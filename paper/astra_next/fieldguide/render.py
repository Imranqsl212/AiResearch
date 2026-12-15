"""Make a single printable sheet with selectable type and a text cross-check."""
from argparse import ArgumentParser
from io import BytesIO
from pypdf import PdfReader
from reportlab.pdfgen.canvas import Canvas
from ..record import check,digest
from ..article.build import fonts
from ..article.figures import INK,TEXT,MUTED,SEA,GHOST,TINT,RULE
from ..supplement.render import Page, clean, width, wrap, W,H,X,AREA
from .sheet import HERE, verify


def render(d):
    buf=BytesIO()
    c=Canvas(buf,pagesize=(W,H),invariant=True,pageCompression=1,initialFontName="Text")
    c.setTitle(d["title"])
    c.setAuthor("")
    c.setSubject("Code review, examples and expected loss")
    c.setCreator("Offline field guide")
    p=Page({"id":"decision"},1,c)
    p.text(X,33,"FIELD GUIDE     /     CODE REVIEW",8.7,SEA,True)
    p.text(W-X,33,"EXECUTION HISTORY",8.7,MUTED,True,True)
    p.line(X,43,W-X,43,INK,1)
    p.text(X,79,d["title"],24,INK,True)
    y=92
    def para(key,size=11.2,color=TEXT,left=0,area=AREA):
        nonlocal y
        for line in wrap(d[key],size,False,area):
            y+=size*1.36
            p.text(X+left,y,line,size,color,area=area)
    def head(key):
        nonlocal y
        y+=27
        p.text(X,y,d[key],14,INK,True)
        y+=3
    para("opening",12.1,SEA)
    y+=14
    p.rect(X,y,AREA,55,INK)
    for i,label in enumerate(d["example"][0]):
        p.text(X+15+i*171,y+19,label,9.5,"#C6EBDC",True,area=153)
    for i,value in enumerate(d["example"][1]):
        p.text(X+15+i*171,y+41,value,14,"#FFFFFF",True,area=153)
    y+=55
    head("authority")
    para("source")
    y+=5
    para("history")
    head("question")
    para("assumptions")
    y+=12
    p.rect(X,y,AREA,22,GHOST)
    cols=[0,80,175,225,288,369,426,520]
    for i,row in enumerate([d["header"],*d["rows"]]):
        for j,value in enumerate(row):
            lo,hi=cols[j:j+2]
            right=j in (0,1,2,3,4,5)
            x=X+hi-11 if right else X+lo+8
            winning=i>0 and j in (3,4,5) and d["header"][j].upper()==row[-1]
            bold=i==0 or j==6 or winning
            if winning:
                p.rect(X+lo,y,hi-lo,22,"#DCEFE9")
            color=INK if not i else SEA if bold else TEXT
            p.text(x,y+15,value,10 if not i else 11,color,bold,right,area=hi-lo-14)
        y+=22
        p.line(X,y,W-X,y,INK if i==4 else RULE,.75 if i==4 else .4)
    y+=5
    para("example_cost")
    head("lesson")
    para("action")
    y+=17
    begin=y
    lines=wrap(d["measured"],10.4,False,AREA-24)
    p.rect(X,y,AREA,10.4*1.36*len(lines)+16,TINT)
    y+=5
    para("measured",10.4,INK,12,AREA-24)
    y+=11
    p.line(X,begin,X,y,SEA,2.1)
    check(y<729,"height "+str(y))
    p.line(X,738,W-X,738,INK,.9)
    p.text(X,756,d["sources"],9.2,MUTED)
    c.showPage()
    c.save()
    raw=buf.getvalue()
    doc=PdfReader(BytesIO(raw))
    check(len(doc.pages)==1 and doc.metadata.author=="" and not doc.attachments,"metadata")
    cell=doc.pages[0]
    embedded=set()
    fonts(cell["/Resources"],embedded)
    check(len(embedded)==2 and clean(cell.extract_text())==clean("".join(p.record)),"font or text")
    print("one page",len(p.record),"text runs",round(y,1),"pt",digest(raw))
    return raw


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    raw=render(verify())
    dest=HERE/"developer.pdf"
    if args.write:
        dest.write_bytes(raw)
    check(dest.read_bytes()==raw,"field guide file mismatch")
