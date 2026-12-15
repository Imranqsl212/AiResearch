"""Compile the editable IEEEtran sources and verify the actual PDF contents."""
import argparse
from io import BytesIO
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unicodedata

from pypdf import PdfReader

from ..record import ROOT,check,digest
from .compose import artifacts,DIR
from .values import FIGURES
from .vector import inspect

OUTPUT = ROOT/"output"/"pdf"
BAD = re.compile(r"Overfull|Missing character|Rerun to get|undefined (?:citations|references)|"
                 r"Font Warning|multiply defined|[Uu]ndefined control sequence|could not represent|"
                 r"unable to generate|Missing font|destination with the same identifier|[Cc]itation .+ undefined")
EPOCH = "1797292800"


def clean(s):
    s = unicodedata.normalize("NFKC",s).replace("−","-").replace("–","-").replace("’","'")
    return re.sub(r"\s+","",s)


def fonts(res,seen):
    for obj in res.get("/Font",{}).get_object().values() if "/Font" in res else ():
        f = obj.get_object()
        name = str(f.get("/BaseFont",""))
        targets = f["/DescendantFonts"] if "/DescendantFonts" in f else [f]
        for item in targets:
            desc = item.get_object()["/FontDescriptor"]
            check(any(k in desc for k in ["/FontFile","/FontFile2","/FontFile3"]),"unembedded font "+name)
            seen.add(name.split("+")[-1])
    for z in res["/XObject"].values() if "/XObject" in res else ():
        sub = z.get_object()
        if sub.get("/Subtype")=="/Form" and "/Resources" in sub:
            fonts(sub["/Resources"],seen)


def validate(name,content):
    doc = PdfReader(BytesIO(content))
    check(not doc.is_encrypted and not doc.attachments,"document envelope")
    check(1<=len(doc.pages)<=12,"case outside planned page budget")
    expected = (DIR/"authors.txt").read_text().strip() if name=="study" else "Anonymous authors"
    lead,subtitle = (DIR/(name+".md")).read_text().split("\n\n",2)[:2]
    title = lead.removeprefix("# ")+" "+subtitle.removeprefix("## ")
    check(doc.metadata.author==expected and doc.metadata.title==title,"metadata")
    index = json.loads((DIR/"index.json").read_bytes())
    texts,links,embedded = [],set(),set()
    for p in doc.pages:
        check((round(p.mediabox.width),round(p.mediabox.height))==(612,792),"paper size")
        fonts(p["/Resources"],embedded)
        t = p.extract_text()
        check(len(t)>700 and "??" not in t and "\ufffd" not in t,"empty page or unresolved link")
        texts.append(clean(t))
        for obj in p.annotations or []:
            note = obj.get_object()
            act = note["/A"] if "/A" in note else {}
            if "/URI" in act:
                href = str(act["/URI"])
                check(href.startswith("https://"),"non-https link")
                links.add(href)
    check(clean(expected) in texts[0] and clean(title) in texts[0],"title and byline")
    check("ACKNOWLEDGMENTS" in "".join(texts).upper() and clean("OpenAI Codex (GPT-6)") in "".join(texts),"AI disclosure")
    links_wanted = set(re.findall(r"\\href\{([^}]+)\}",(DIR/(name+".tex")).read_text()))
    check(len(links_wanted)==len(index["bibliography"]) and links==links_wanted,"bibliography link drift")
    locations = {}
    for k,t in index["tables"].items():
        tag = "TABLE"+str(index["order"]["table"].index(k)+1)
        block = clean(tag+t["caption"]+"".join("".join(row) for row in t["rows"]))
        where = [i+1 for i,s in enumerate(texts) if block in s]
        if len(where)!=1:
            observed = [s[s.index(tag):s.index(tag)+len(block)] for s in texts if tag in s]
            for s in observed:
                j = next((i for i,(x,y) in enumerate(zip(block,s)) if x!=y),len(s))
                print("Difference near",j,block[max(0,j-30):j+50],"PDF",s[max(0,j-30):j+50])
        check(len(where)==1,"table absent, changed or split "+k)
        locations[k] = where[0]
    figures = {}
    for i,k in enumerate(index["order"]["figure"],1):
        cap = clean("Fig. "+str(i)+". "+FIGURES[k][1])
        pages = [j+1 for j,t in enumerate(texts) if cap in t]
        check(len(pages)==1,"altered caption "+k)
        figures[k] = pages[0]
    return dict(pages=len(texts),references=len(links),tables=locations,figures=figures,
                artwork=inspect(doc,figures),embedded_fonts=sorted(embedded),sha256=digest(content))


def build(name,folder,bundle,fetch):
    exe = os.getenv("TECTONIC","tectonic")
    extra = ["--bundle",str(bundle.resolve())] if bundle else []
    if not fetch:
        extra.append("--only-cached")
    out = folder.resolve()
    out.mkdir(parents=True,exist_ok=True)
    env = dict(os.environ,SOURCE_DATE_EPOCH=EPOCH,TZ="UTC")
    if bundle:
        env["TECTONIC_CACHE_DIR"] = str(out/"texcache")
    command = [exe,"--untrusted","--keep-logs","--outdir",str(out),*extra,name+".tex"]
    t = subprocess.run(command,env=env,cwd=DIR,capture_output=True,text=True,errors="replace")
    notes = t.stdout+"\n"+t.stderr
    (out/(name+".txt")).write_text(notes)
    if t.returncode:
        raise RuntimeError(notes[-1800:])
    log = (out/(name+".log")).read_text(errors="replace")
    errors = [line for line in log.splitlines() if BAD.search(line)]
    check(not errors,"TeX errors "+str(errors))
    data = (out/(name+".pdf")).read_bytes()
    return data,validate(name,data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true",help="Rebuild into output/pdf")
    parser.add_argument("--compare",action="store_true",help="Build again and require identical bytes")
    parser.add_argument("--work",type=Path,help="Persistent folder for TeX and dependency logs")
    parser.add_argument("--bundle",type=Path,help="Local Tectonic resource bundle")
    parser.add_argument("--fetch",action="store_true",help="Allow TeX resource downloads")
    parser.add_argument("--blind-only",action="store_true")
    args = parser.parse_args()
    files = artifacts(args.blind_only)
    for name,source in files.items():
        check((DIR/name).read_text()==source,"refresh editable source "+name)
    if args.write:
        OUTPUT.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for name in (["blind"] if args.blind_only else ["study","blind"]):
            target = OUTPUT/(name+".pdf")
            if args.write or args.compare:
                data,details = build(name,args.work or Path(tmp),args.bundle,args.fetch)
                if args.compare:
                    check(data==target.read_bytes(),"PDF bytes differ "+name)
                if args.write:
                    target.write_bytes(data)
            else:
                details = validate(name,target.read_bytes())
            print(name,json.dumps(details,sort_keys=True))


if __name__=="__main__":
    main()
