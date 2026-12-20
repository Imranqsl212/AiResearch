"""Typeset the common text for submission and for an illustrated reader copy.

Word is double-spaced with continuous lines and separate TIFF figures. The
reader copy includes illustrations and is rendered to PDF for author review.
"""
from __future__ import annotations

from datetime import datetime,timezone
from io import BytesIO
from pathlib import Path
import re
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Inches,Pt,RGBColor

BASE = Path(__file__).resolve().parents[1]
ART = BASE/"manuscript/article.md"
OUT = BASE/"output"
TEMP = BASE.parents[1]/".research-state/caller-lab"
FONT = "Times New Roman"
LINK = "12516F"
SOFT = "475668"
RULE = "BCCBCE"
ACCENT = "084C6B"
INLINE = re.compile(r"(\*\*[^*]+\*\*|\[[^\]]+\]\(https?://[^)]+\)|\x60[^\x60]+\x60)")


def tag(node,key,**opts):
    child = OxmlElement("w:"+key)
    for k,v in opts.items():
        child.set(qn("w:"+k),str(v))
    node.append(child)
    return child


def style(doc,name,size,bold=False,before=0,after=5,spacing=1.2,color="000000",keep=False):
    if name not in doc.styles:
        st = doc.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
        st.base_style = doc.styles["Normal"]
    else:
        st = doc.styles[name]
    st.font.name = FONT
    st.font.size = Pt(size)
    st.font.bold = bold
    st.font.italic = False
    st.font.color.rgb = RGBColor.from_string(color)
    rpr = st.element.get_or_add_rPr()
    for element in rpr.findall(qn("w:rFonts")):
        for prop in tuple(element.attrib):
            if "theme" in prop.lower():
                del element.attrib[prop]
        for key in ("ascii","hAnsi","cs","eastAsia"):
            element.set(qn("w:"+key),FONT)
    for prop in ("pBdr","contextualSpacing"):
        p = st.element.get_or_add_pPr()
        for existing in p.findall(qn("w:"+prop)):
            p.remove(existing)
    pf = st.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = spacing
    pf.keep_with_next = keep
    pf.keep_together = keep
    pf.widow_control = True
    return st


def setup(illustrated):
    doc = Document()
    s = doc.sections[0]
    s.page_width,s.page_height = Inches(8.5),Inches(11)
    s.left_margin=s.right_margin=s.top_margin=s.bottom_margin=Inches(1)
    s.header_distance=s.footer_distance=Inches(.45)
    if not illustrated:
        counter = OxmlElement("w:lnNumType")
        for k,v in dict(countBy=1,restart="continuous",distance=290).items():
            counter.set(qn("w:"+k),str(v))
        s._sectPr.insert_element_before(counter,"w:cols","w:docGrid")
    pf = 1.12 if illustrated else 2
    style(doc,"Normal",12,False,0,6 if illustrated else 0,pf)
    style(doc,"Title",18,True,0,6,1.1,keep=True)
    style(doc,"Heading 1",15,True,11,6,1.1,keep=True)
    style(doc,"Heading 2",13,True,9,5,1.1,keep=True)
    style(doc,"Heading 3",12,True,7,5,1.1,keep=True)
    style(doc,"Caption",10.5 if illustrated else 11,False,3,6,1.1 if illustrated else 1.5)
    style(doc,"Table title",11,True,7,4,1.12,keep=True)
    style(doc,"Table text",10.5,False,0,0,1.08)
    style(doc,"Reference",11 if illustrated else 12,False,0,4 if illustrated else 0,pf)
    style(doc,"Running",10.5,False,0,5,1.15,SOFT)
    style(doc,"Page",10,False,0,0,1.1,SOFT)
    style(doc,"Figure",11,False,6,2,1.0,keep=True)
    hdr = s.header.paragraphs[0]
    hdr.style = "Page"
    tag(hdr._p.get_or_add_pPr(),"suppressLineNumbers",val=1)
    hdr.add_run("Python defaults and caller behavior")
    hdr.paragraph_format.tab_stops.add_tab_stop(Inches(6.45),WD_TAB_ALIGNMENT.RIGHT)
    hdr.add_run().add_tab()
    hdr.add_run("Author review copy")
    f = s.footer.paragraphs[0]
    f.style = "Page"
    tag(f._p.get_or_add_pPr(),"suppressLineNumbers",val=1)
    f.alignment = Align.CENTER
    tag(f.add_run()._r,"fldChar",fldCharType="begin")
    ins = tag(f.add_run()._r,"instrText")
    ins.set(qn("xml:space"),"preserve")
    ins.text = " PAGE "
    tag(f.add_run()._r,"fldChar",fldCharType="separate")
    f.add_run("1")
    tag(f.add_run()._r,"fldChar",fldCharType="end")
    doc.core_properties.author = ""
    doc.core_properties.last_modified_by = ""
    doc.core_properties.created = doc.core_properties.modified = datetime(2026,12,20,tzinfo=timezone.utc)
    doc.core_properties.comments = ""
    doc.core_properties.subject = "Paired evaluation of program setting decisions"
    return doc


def inline(p,text):
    for s in INLINE.split(text):
        if not s:
            continue
        if s.startswith("**"):
            p.add_run(s[2:-2]).bold=True
        elif s.startswith("[") and "](http" in s:
            label,href = s[1:-1].split("](",1)
            link = OxmlElement("w:hyperlink")
            link.set(qn("r:id"),p.part.relate_to(href,RT.HYPERLINK,is_external=True))
            r = p.add_run(label)
            r.font.color.rgb = RGBColor.from_string(LINK)
            r.font.underline = True
            link.append(r._r)
            p._p.append(link)
        elif s.startswith(chr(96)):
            p.add_run(s[1:-1]).italic=True
        else:
            p.add_run(s)


def table(doc,txt):
    values = [[s.strip() for s in row.strip("|").split("|")] for row in txt.splitlines()]
    align = values.pop(1)
    n = len(align)
    assert all(len(r)==n for r in values),values
    marks = [x.endswith(":") for x in align]
    raw = [max(len(w) for s in col for w in s.split()) for col in zip(*values,strict=True)]
    desired = [max(min(24,max(map(len,col))),raw[i])+1.8 for i,col in enumerate(zip(*values,strict=True))]
    widths = [Inches(6.48*d/sum(desired)) for d in desired]
    t = doc.add_table(rows=len(values),cols=n)
    t.autofit = False
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j,width in enumerate(widths):
        t.columns[j].width = width
    prop = t._tbl.tblPr
    b = tag(prop,"tblBorders")
    for side in ("top","left","bottom","right","insideH","insideV"):
        tag(b,side,val="single",sz=5 if side in ("top","bottom") else 3,color=RULE)
    margins = tag(prop,"tblCellMar")
    for side,v in (("top",62),("bottom",62),("left",78),("right",78)):
        tag(margins,side,w=v,type="dxa")
    for i,cells in enumerate(values):
        pr = t.rows[i]._tr.get_or_add_trPr()
        tag(pr,"cantSplit")
        if not i:
            tag(pr,"tblHeader",val=1)
        for j,s in enumerate(cells):
            cell = t.cell(i,j)
            cell.width=widths[j]
            cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if i==0 or i%2==0:
                tag(cell._tc.get_or_add_tcPr(),"shd",fill="DDE8ED" if not i else "F5F8FA",val="clear")
            p = cell.paragraphs[0]
            p.style = "Table text"
            p.paragraph_format.keep_with_next=i<len(values)-1
            p.alignment=Align.RIGHT if marks[j] else Align.LEFT
            inline(p,s)
            if i==0:
                for r in p.runs:
                    r.bold=True


def write(doc,path):
    raw = BytesIO()
    doc.save(raw)
    path.parent.mkdir(parents=True,exist_ok=True)
    with ZipFile(raw) as inp,ZipFile(path,"w") as out:
        for n in inp.namelist():
            out.writestr(ZipInfo(n),inp.read(n),compress_type=ZIP_DEFLATED,compresslevel=6)


def build(text,illustrated=False):
    doc = setup(illustrated)
    refs = False
    for s in text.strip().split("\n\n"):
        s = s.strip()
        if not s:
            continue
        if s.startswith("# "):
            doc.core_properties.title=s[2:]
            doc.add_paragraph(s[2:],style="Title")
        elif s.startswith("##"):
            level = len(s)-len(s.lstrip("#"))-1
            label = s.lstrip("# ").strip()
            refs=label=="References"
            p = doc.add_heading(label,level)
            if label=="Introduction" and not illustrated:
                p.paragraph_format.page_break_before = True
        elif s.startswith("|"):
            table(doc,s)
        elif s.startswith("**Fig "):
            if illustrated:
                number = int(re.match(r"[*][*]Fig (\d+)\.",s)[1])
                p = doc.add_paragraph(style="Figure")
                p.alignment=Align.CENTER
                shape = p.add_run().add_picture(str(TEMP/"plots"/f"Fig{number}.png"),width=Inches(6.30))
                shape._inline.docPr.set("descr",s.replace("**",""))
            p = doc.add_paragraph(style="Caption")
            p.paragraph_format.keep_together=True
            inline(p,s)
        elif s.startswith("**Table "):
            inline(doc.add_paragraph(style="Table title"),s)
        elif s.startswith(("**Running title","**Short title","**Keywords","**Author information")):
            inline(doc.add_paragraph(style="Running"),s)
        else:
            p = doc.add_paragraph(style="Reference" if refs else "Normal")
            if refs:
                p.paragraph_format.left_indent=Inches(.23)
                p.paragraph_format.first_line_indent=Inches(-.23)
                p.paragraph_format.keep_together=True
            if s.startswith(("**S1 File","**S2 File")):
                p.paragraph_format.keep_together=True
            inline(p,s)
    return doc


if __name__=="__main__":
    source = ART.read_text(encoding="utf-8")
    write(build(source),OUT/"Manuscript.docx")
    write(build(source,True),TEMP/"Reader.docx")
