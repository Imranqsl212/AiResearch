"""Check the paper text, two journal versions, figures and illustrated PDF."""
from pathlib import Path
from zipfile import ZipFile
import csv
import json
import re
import sys
import xml.etree.ElementTree as ET
from docx import Document
from docx.oxml.ns import qn
from PIL import Image
import pypdfium2 as pdf
from .paper_tables import create
from .previous_tables import rebuild

HERE=Path(__file__).resolve().parent
STUDY=HERE.parents[1]
OUT=STUDY/"output"/"Expanded"
STATS=OUT/"Statistics"
SCRATCH=STUDY.parents[1]/".research-state"/"github-sample-v2"/"render-work"
TEXT=(HERE/"article.md").read_text()


def require(test,msg):
    if not test:
        raise ValueError(msg)


def normalized(s):
    return re.sub(r"\s+"," ",s.strip()).replace("\u00ad","").replace("\u2011","-")


def check_text():
    before,after=TEXT.split("\n## References\n")
    refs,extra=after.split("\n## Supporting information\n")
    numbers=[int(n) for n in re.findall(r"^(\d+)\. ",refs,re.M)]
    mentioned=[]
    for group in re.findall(r"\[([0-9, ]+)\]",before):
        for n in group.split(","):
            if int(n) not in mentioned:
                mentioned.append(int(n))
    require(numbers==mentioned==list(range(1,len(numbers)+1)),("citation order",numbers,mentioned))
    require(len(re.findall(r"^\*\*S\d File\.",extra,re.M))==6,"supplements")
    abstract=TEXT.split("## Abstract\n")[1].split("**Keywords.")[0]
    require(130<=len(abstract.split())<=300,"abstract length")
    require(all(marker not in TEXT for marker in ("@@","TODO","TBD","{{","/Users/","????","�")),"placeholder")
    for k in ("Fig","Table"):
        ids=[int(n) for n in re.findall(r"^\*\*"+k+r" (\d+)\.",before,re.M)]
        require(ids==list(range(1,len(ids)+1)),("legend order",k))
        for i in ids:
            require(len(re.findall(k+" "+str(i)+r"\b",before))>=2,("missing callout",k,i))
    require("1,680" in TEXT and "535,505" in TEXT and "5,760" in TEXT,"prior counts")
    tables=[p for p in before.split("\n\n") if p.startswith("|")]
    legacy=rebuild(STUDY/"output/Combined/S4_File.zip",STUDY/"output/Extended/S5_File.zip")
    require(tables[:5]==list(legacy),"earlier tables differ from S4 and S5")
    require(tables[5:]==list(create(STATS)),"expanded table cells differ from analysis")
    return len(numbers),len(re.findall(r"^\*\*Table ",TEXT,re.M)),len(abstract.split())


def check_word(path,illustrated,n_tables):
    doc=Document(path)
    require(len(doc.tables)==n_tables and len(doc.inline_shapes)==(4 if illustrated else 0),"asset placement")
    require(not doc.core_properties.author and not doc.core_properties.last_modified_by,"author not approved")
    if not illustrated:
        counter=doc.sections[0]._sectPr.find(qn("w:lnNumType"))
        require(counter is not None and counter.get(qn("w:restart"))=="continuous","line numbers")
        require(doc.styles["Normal"].paragraph_format.line_spacing==2,"double spacing")
    urls=set(re.findall(r"\]\((https?://[^)]+)\)",TEXT))
    related={x.target_ref for x in doc.part.rels.values() if x.is_external}
    require(urls==related,("link targets",urls-related,related-urls))
    source_tables=[s for s in TEXT.split("\n\n") if s.startswith("|")]
    for src,t in zip(source_tables,doc.tables,strict=True):
        expected=[[normalized(x) for x in line.strip("|").split("|")]
                  for j,line in enumerate(src.splitlines()) if j!=1]
        actual=[[normalized(c.text) for c in row.cells] for row in t.rows]
        require(expected==actual,("table data",path.name,expected[:2],actual[:2]))
    with ZipFile(path) as z:
        entries=z.namelist()
        require(not any(re.search("comment|externalLink",k,re.I) for k in entries),"draft residue")
        xml=z.read("word/document.xml")
        require(b"/Users/" not in xml and b"<w:ins " not in xml and b"<w:del " not in xml,
                "residue in document")
        root=ET.fromstring(xml)
        body=root.find(qn("w:body"))
        paras=[normalized("".join(t.text or "" for t in p.iter(qn("w:t"))))
               for p in body.findall(qn("w:p"))]
    print(path.name,len(paras),"paragraphs",n_tables,"tables",len(related),"links")
    return sorted(p for p in paras if p and p!="Figure legends")


def check():
    count,n_tables,words=check_text()
    print(count,"references",words,"abstract words")
    a=check_word(SCRATCH/"Study.docx",True,n_tables)
    b=check_word(OUT/"PLOS_ONE"/"Manuscript.docx",False,n_tables)
    c=check_word(OUT/"Vector"/"Manuscript_Vector.docx",False,n_tables)
    require(a==b==c,"text mismatch")
    toc=Document(OUT/"Vector"/"Graphical_entry.docx")
    require(len(toc.inline_shapes)==1,"graphical entry")
    for i in range(1,5):
        with Image.open(OUT/"figures"/f"Fig{i}.tif") as im:
            require(tuple(round(v) for v in im.info["dpi"])==(300,300) and
                  im.mode=="RGB" and im.info["compression"]=="tiff_lzw","TIFF")
            im.verify()
    for name in ("Study","Manuscript","Manuscript_Vector","Graphical_entry"):
        with pdf.PdfDocument(SCRATCH/"render"/(name+".pdf")) as doc:
            if name=="Graphical_entry":
                require(len(doc)==1,"graphical abstract pages")
            else:
                require(len(doc)>10,"missing pages")
            length=[]
            body=[]
            for page in doc:
                textpage=page.get_textpage()
                text=normalized(textpage.get_text_bounded())
                require(text and "\ufffd" not in text,("page text",name,len(body)))
                length.append(len(text))
                body.append(text)
                textpage.close()
                page.close()
            if name!="Graphical_entry":
                full=" ".join(body)
                require(all(x in full for x in ("535,505","1,680","S6 File","Fig 4.","Data and code availability")),
                        ("missing text in PDF",name))
            print(name,len(doc),"pages",sorted(enumerate(length,1),key=lambda x:x[1])[:3])
    require((OUT/"Study.pdf").read_bytes()==(SCRATCH/"render"/"Study.pdf").read_bytes(),"reader copy")


def render(name):
    folder=SCRATCH/"proof"/name
    folder.mkdir(exist_ok=True,parents=True)
    with pdf.PdfDocument(SCRATCH/"render"/(name+".pdf")) as doc:
        for i,page in enumerate(doc,1):
            bitmap=page.render(scale=96/72)
            bitmap.to_pil().save(folder/f"{i:02d}.png",compress_level=2)
            bitmap.close()
            page.close()
        print(name,len(doc),"pages rasterized at 96 dpi",flush=True)


if __name__=="__main__":
    if len(sys.argv)>1:
        render(sys.argv[1])
    else:
        check()
