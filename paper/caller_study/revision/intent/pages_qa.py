"""Render page proofs at a bounded resolution, checking against source text."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import re
from unicodedata import normalize

from PIL import Image,ImageDraw
import pypdfium2 as pdf
from pypdf import PdfReader

from .stats import check

def plain(s):
    s=re.sub(r'\[([^\]]+)\]\(https?://[^)]+\)',r'\1',s)
    s=re.sub(r'[*|#\x60]','',s)
    return s

def word(s):
    return Counter(re.findall(r'\w+',normalize("NFKC",s).lower()))

def check_pages(fn,dest,source=None,proof=None):
    dest.mkdir(exist_ok=True,parents=True)
    doc=pdf.PdfDocument(str(fn))
    if proof:
        for pn in proof:
            check(1<=pn<=len(doc),"page range")
            p=doc[pn-1]
            img=p.render(scale=1.45).to_pil().convert("RGB")
            img.save(dest/f"{fn.stem}-{pn}.png")
            img.close()
            p.close()
        print(fn.name,"pages",*proof)
        doc.close()
        return
    w,h,gap=249,322,8
    bare=[]
    page_info=[]
    for start in range(0,len(doc),12):
        sheet=Image.new("RGB",(4*(w+gap)+gap,3*(h+gap)+gap),(198,210,216))
        for k in range(start,min(start+12,len(doc))):
            p=doc[k]
            width,height=p.get_size()
            t=p.get_textpage()
            content=t.get_text_bounded().replace("\r","").strip()
            check(len(content)>25,("empty page",k+1))
            bare.append(content)
            lines=content.splitlines()
            txt=t.count_chars()
            out=[]
            for i in range(txt):
                if t.get_text_range(i,1,errors="ignore").strip():
                    left,bottom,right,top=t.get_charbox(i)
                    if min(left,bottom,width-right,height-top)<12:
                        out.append(i)
            check(not out,("ink near page edge",k+1,out[:5]))
            page_info.append([k+1,len(content),lines[1][:78],lines[-2][-76:]])
            t.close()
            pixels=p.render(scale=.83).to_pil().convert("RGB")
            pixels.thumbnail((w,h),Image.Resampling.LANCZOS)
            sheet.paste(pixels,(gap+k%4*(w+gap),gap+(k-start)//4*(h+gap)))
            pixels.close()
            p.close()
        sheet.save(dest/f"{fn.stem}-all-{start+1}.png")
        sheet.close()
    doc.close()
    reader=PdfReader(fn)
    check(len(reader.pages)==len(bare),"page count")
    links=sum(len(p.get("/Annots",[])) for p in reader.pages)
    full="\n".join(bare)
    check(all(x not in full for x in ("{{","}}","[@","\ufffd")),"unresolved text")
    missed=[]
    if source:
        wanted=word(plain(source.read_text()))
        got=word(full)
        missed=(wanted-got).most_common()
    report={"pages":page_info,"links":links,"missing_words":missed}
    (dest/(fn.stem+"-check.json")).write_text(json.dumps(report,ensure_ascii=False,indent=2))
    (dest/(fn.stem+"-check.txt")).write_text(full)
    print(fn.name,len(bare),"pages",links,"links",len(missed),"possible wrap differences",missed[:10])

if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("pdf",type=Path)
    ap.add_argument("scratch",type=Path)
    ap.add_argument("--source",type=Path)
    ap.add_argument("--proof",nargs="+",type=int)
    a=ap.parse_args()
    check_pages(a.pdf,a.scratch,a.source,a.proof)
