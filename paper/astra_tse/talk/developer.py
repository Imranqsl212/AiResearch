"""Generate and validate the one-page handout using the supplement's embedded fonts."""
from argparse import ArgumentParser
from io import BytesIO
import json
from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas

from ..checks.layout import compact, resources
from ..distribution.packing import require, save_or_compare
from ..supplement.layout import (BODY, STRONG, INK, TEAL, GRAY, RUST, RULE,
                                 WIDTH, HEIGHT, COL, X, wrap, measure)
from .evidence import HERE, report

TITLE = "Will this test catch a changed default?"
LINK = "python3.11 -I -B -S paper/astra_tse/output/headline.zip --site R027 --prompts"


def page(data):
    record = data["buffer"]
    versions = data["letters"]["versions"]
    require(versions == ["0.6.2","1.1.2"], "MessagePack versions")
    buffer = BytesIO()
    pdf = Canvas(buffer, pagesize=(WIDTH, HEIGHT), invariant=True,
                 initialFontName=BODY, pageCompression=1)
    pdf.setTitle(TITLE)
    pdf.setCreator("Default decisions study")
    pdf.setAuthor("")
    seen, boxes = [], []

    def line(value, x, y, size=11, font=BODY, color=INK, right=False):
        width = measure(value,font,size)
        if right:
            x -= width
        rect = (x,y-size,x+width,y+0.25*size)
        require(rect[0]>=X-.1 and rect[2]<=WIDTH-X+.1 and
                rect[1]>12 and rect[3]<HEIGHT-12, ("width",value,rect))
        for a,b,c,d in boxes:
            require(rect[0]>=c or rect[2]<=a or rect[1]>=d or rect[3]<=b,
                    ("collision",value,rect,(a,b,c,d)))
        boxes.append(rect)
        pdf.setFont(font,size)
        pdf.setFillColor(HexColor(color))
        pdf.drawString(x, HEIGHT-y, value)
        seen.append(value)

    def para(value, y, x=X, width=COL, size=11.2, leading=15.2, color=INK):
        for item in wrap(value,width,BODY,size):
            line(item,x,y,size,BODY,color)
            y += leading
        return y

    def rule(y):
        pdf.setStrokeColor(HexColor(RULE))
        pdf.setLineWidth(.6)
        pdf.line(X,HEIGHT-y,WIDTH-X,HEIGHT-y)

    def step(num, heading, copy, y):
        line(str(num),X,y,14,STRONG,TEAL)
        line(heading,X+29,y,14,STRONG)
        return para(copy,y+21,X+29,COL-29)+11

    line("SOFTWARE MAINTENANCE",X,41,9,STRONG,TEAL)
    line("A field guide to testing library upgrades",WIDTH-X,41,9,BODY,GRAY,True)
    rule(53)
    line(TITLE,X,91,22.5,STRONG)
    y = para("An old reader expects the same encoding for bytes and text. A newer client needs to tell "
             "them apart. Before editing a default, decide which contract this test should enforce.",119,
             size=12.2,leading=17.4,color=GRAY)
    y = step(1,"Find an input that exposes the choice.",
             "The MessagePack Python packer defaults to False for use_bin_type in "+versions[0]+
             " and True in "+versions[1]+". The integer list in the distributed buffer test "
             "cannot expose this choice. We tried two more inputs.", y+13)
    xs = [X+29, X+193, X+341]
    for x,item in zip(xs,["Input list","False","True"],strict=True):
        line(item,x,y,10.6,STRONG,TEAL)
    rule(y+7)
    for k,literal in (("integer","[1, 2]"),("text",'[1, "2"]'),("bytes",'[1, b"2"]')):
        y += 24
        for x,value in zip(xs,[literal,*record["bytes_by_setting"][k]],strict=True):
            line(value,x,y,11,STRONG if k=="bytes" else BODY,RUST if k=="bytes" else INK)
    rule(y+10)
    y = para("Hexadecimal output from the two Python implementations. Both give these bytes when "
             "the effective setting and the list agree.", y+27,X+29,COL-29,9.5,13.3,GRAY)
    y = step(2,"Fix the expected result independently.",
             "For a client that needs binary data, expect 92 01 c4 01 32 on the last input. "
             "Leave the setting implicit in the code under test. Give the reference an explicit True "
             "or compare with those exact bytes. Check that the alternative file fails.",y+13)
    y = step(3,"Change the request and repeat.",
             "For the legacy reader, expect 92 01 a1 32 instead. The winning file should change. "
             "Swap any A and B labels and check that the same physical file still wins. "
             "If both files pass, the test cannot select a default for this input.",y+5)
    rule(y-4)
    line("Why the reference matters",X,y+19,12,STRONG,TEAL)
    y = para("We linked four recorded Qwen3 letter choices to the byte-list test. When both sides "
             "inherited the same default, all four passed. With the reference fixed to the more likely "
             "request, only two passed. The model saw a binding and a sampling rule. It never saw "
             "these test runs.",y+40)
    require(y<695, ("text length", y))
    rule(701)
    line("Inspect the original requests from the study folder with CPython 3.11",X,721,9.8,STRONG)
    line(LINK,X,739,9.4,BODY,TEAL)
    line("Can a Model Infer a Requested Default?   RQ3 and supplement S73.   Study case R027.",X,762,9,BODY,GRAY)
    pdf.showPage()
    pdf.save()
    raw = buffer.getvalue()
    doc = PdfReader(BytesIO(raw),strict=True)
    require(len(doc.pages)==1 and doc.metadata.title==TITLE and not doc.metadata.author, "handout")
    sheet = doc.pages[0]
    require(compact(sheet.extract_text())==compact(" ".join(seen)), "missing text")
    fonts = set()
    resources(sheet["/Resources"],fonts)
    require(len(fonts)==2 and not doc.attachments, "embedded fonts")
    return raw


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    data = report()
    require(data==json.loads((HERE/"evidence.json").read_bytes()),"stale talk")
    save_or_compare(HERE/"developer.pdf",page(data),cli.parse_args().write)


if __name__=="__main__":
    main()
