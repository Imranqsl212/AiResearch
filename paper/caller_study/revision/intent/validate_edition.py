"""Cross-check the content of both editors' files and the proof against the article."""
from __future__ import annotations
from argparse import ArgumentParser
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from PIL import Image
from .manuscript import HERE,WORK,OUTPUT
from .stats import check

W="{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
def normalize(x):
    return " ".join(x.split())

def text(p):
    return "".join(x.text or "" for x in p.iter(W+"t"))

def flattened(markdown,vector=False):
    blobs=markdown.strip().split("\n\n")
    if vector:
        legends=[s for s in blobs if s.startswith("**Fig ")]
        blobs=[s for s in blobs if s not in legends]
        k=blobs.index("## Supporting information")
        blobs[k:k]=["## Figure legends",*legends]
    for item in blobs:
        if item.startswith("|"):
            for line in item.splitlines():
                if not re.fullmatch(r"[| :\-]+",line):
                    for value in line.strip("|").split("|"):
                        yield value.strip()
            continue
        item=re.sub(r"\[([^\]]+)\]\(https?://[^)]+\)",r"\1",item)
        yield item.lstrip("# ").replace("**","").replace(chr(96),"")

def compare(docx,raw,count,kind):
    with ZipFile(docx) as z:
        check(z.testzip() is None,"bad docx")
        body=ET.fromstring(z.read("word/document.xml"))
        rel=ET.fromstring(z.read("word/_rels/document.xml.rels"))
    links={x.attrib["Target"] for x in rel if x.attrib.get("TargetMode")=="External"}
    targets=set(re.findall(r"\]\((https?://[^)]+)\)",raw))
    check(links==targets,"citation links differ")
    paras=[normalize(text(p)) for p in body.iter(W+"p") if text(p).strip()]
    expect=[normalize(x) for x in flattened(raw,kind=="vector") if x.strip()]
    for i,(a,b) in enumerate(zip(expect,paras,strict=True)):
        check(a==b,(kind,i,"source text differs",a[:96],b[:96]))
    check(len(list(body.iter(W+"tbl")))==count,"table count")
    if kind in ("plos","vector"):
        line,=body.iter(W+"lnNumType")
        check(line.get(W+"restart")=="continuous" and line.get(W+"countBy")=="1","line numbering")
        check(not list(body.iter(W+"drawing")),"unexpected inline drawings")
        captions=[int(m[1]) for s in paras if (m:=re.match(r"^Fig ([0-9]+)\. ",s))]
        check(captions==[1,2,3,4],"legend numbers or order")
        supp=[int(z[1]) for p in paras if (z:=re.match(r"^S([0-9]+) File\.",p))]
        check(supp==list(range(1,13 if kind=="plos" else 10)),"supplement captions")
    if kind=="study":
        check(len(list(body.iter(W+"drawing")))==4,"missing illustration")
    print(docx.name,len(expect),"text units",count,"tables",len(links),"distinct links, exact")

def proof(folder=None):
    root=folder or OUTPUT
    work=folder or WORK/"render"
    article=((folder/"article-preview.md") if folder else (HERE/"article.md")).read_text()
    supplement=((folder/"s7-preview.md") if folder else (HERE/"supplement.md")).read_text()
    plos=(work/"plos_upload_text.md").read_text()
    vector=(work/"vector_upload_text.md").read_text()
    short=article.split("**Short title.** ",1)[1].splitlines()[0]
    check(0<len(short)<40 and len(article.split("**Keywords.** ")[1].splitlines()[0].split(","))<=7,"Vector title or keywords")
    check(len(article.split("## Abstract")[1].split("**Keywords.")[0].strip().split())<=300,"abstract limit")
    legends=[line for line in article.splitlines() if line.startswith("**Fig ")]
    check(len(legends)==4 and all("OpenAI Codex (GPT-6)" in s for s in legends),"figure method disclosure")
    disclosure=" The authors report no external funding."
    check(disclosure in article and "funding" not in plos.lower(),"PLOS funding belongs on submission form")
    check(plos.split("## Supporting information")[0].replace("S1–S4 and S10–S12","S1–S4")==
          article.split("## Supporting information")[0].replace(disclosure,""),"unexpected PLOS change")
    check(vector.split("## Abstract")[1]==article.split("## Abstract")[1].replace(disclosure,""),"Vector body")
    front=vector.split("## Abstract")[0]
    check(all(x in front for x in (disclosure,short,"Acknowledgments","Ethics.","Permissions.",
              "Competing interests.","Availability of data and code.","Patient consent")),"Vector title page")
    with ZipFile(root/"Vector/Corresponding_author_profile.docx") as z:
        profile=text(ET.fromstring(z.read("word/document.xml")))
        check(all(key in profile for key in ("Institutional email","Institutional profile","Google Scholar",
                  "Recent publications","ORCID",article.splitlines()[0][2:])),"profile template")
    compare(root/"PLOS_ONE/Manuscript.docx",plos,5,"plos")
    compare(root/"Vector/Manuscript_Vector.docx",vector,5,"vector")
    compare(work/"Study.docx",article,5,"study")
    compare(work/"S7_File.docx",supplement,supplement.count("**Table S7."),"supplement")
    with ZipFile(root/"Vector/Graphical_entry.docx") as z:
        xml=ET.fromstring(z.read("word/document.xml"))
        check(len(list(xml.iter(W+"drawing")))==1,"graphical entry")
        paras=[text(p) for p in xml.iter(W+"p")]
        check(paras[1]==article.splitlines()[0][2:],"TOC title")
        check(len(paras[3].split())<=80 and len(re.findall(r"[.!?](?:\s|$)",paras[3]))<=3,"TOC length")
    with Image.open(root/"Vector/Graphical_abstract.tif") as img:
        check(tuple(round(x/dpi*25.4,1) for x,dpi in zip(img.size,img.info["dpi"]))==(50.,60.),"physical size")
    for j in range(1,5):
        p=root/f"figures/Fig{j}.tif"
        if folder and not p.exists():
            p=OUTPUT/f"figures/Fig{j}.tif"
        with Image.open(p) as im:
            check(im.mode=="RGB" and 789<=im.width<=2250 and im.height<=2625 and
                  tuple(map(round,im.info["dpi"]))==(300,300) and p.stat().st_size<10_000_000,"dimensions")
            im.verify()
    print("All figure dimensions and graphical entry verified")

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--preview",type=Path)
    proof(p.parse_args().preview)
