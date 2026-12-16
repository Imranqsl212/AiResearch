"""Compile both TMLR modes, checking the tables, captions, links and displayed graphics."""
import argparse
from io import BytesIO
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

from pypdf import PdfReader

from ..article.build import BAD,DIR,EPOCH,clean,fonts
from ..article.vector import inspect
from ..record import check,digest
from .compose import HERE,materialize


def labels(path):
    page = PdfReader(path).pages[0]
    return [args for args,op in page.get_contents().operations if op in (b"Tj",b"TJ")]


def validate(content,folder,draft):
    doc = PdfReader(BytesIO(content))
    index = json.loads((DIR/"index.json").read_bytes())
    title = " ".join(s.split(" ",1)[1] for s in (DIR/"blind.md").read_text().split("\n\n",2)[:2])
    check(doc.metadata.author=="Anonymous authors" and doc.metadata.title==title,"metadata")
    check(not doc.attachments and not doc.is_encrypted,"document envelope")
    texts,links,seen = [],set(),set()
    for p in doc.pages:
        check((round(p.mediabox.width),round(p.mediabox.height))==(612,792),"page size")
        fonts(p["/Resources"],seen)
        t = p.extract_text()
        check(len(t)>700 and "??" not in t and "\ufffd" not in t,"page text")
        texts.append(clean(t))
        for obj in p.annotations or []:
            note = obj.get_object()
            act = note["/A"] if "/A" in note else {}
            if "/URI" in act:
                links.add(str(act["/URI"]))
    check(clean(title+"Anonymous authors") in texts[0],"title or byline")
    check(("Localformattingproof.Thisstudyhasnotbeensubmitted." in texts[0])==draft,
          "local proof notice")
    check(("UnderreviewassubmissiontoTMLR" in texts[0])!=draft,"template mode")
    body = "".join(texts)
    for term in ("Use of AI assistance","OpenAI Codex (GPT-6)","Vulić","Human–Agent"):
        check(clean(term) in body,"lost text "+term)
    wanted = set(re.findall(r"\\href\{([^}]+)\}",(DIR/"blind.tex").read_text()))
    check(len(wanted)==len(index["bibliography"]) and links==wanted,"bibliography link drift")
    locations = {"table":{},"figure":{}}
    cells = 0
    for kind,mapping in locations.items():
        for i,key in enumerate(index["order"][kind],1):
            if kind=="table":
                t = index["tables"][key]
                block = t["caption"]+"".join("".join(row) for row in t["rows"])
                cells += sum(map(len,t["rows"]))
            else:
                block = index["figures"][key]
                file = "figures/"+key+".pdf"
                check(labels(DIR/file)==labels(folder/file),"changed graphic text "+key)
            needle = clean(f"{kind.title()} {i}: "+block)
            numbers = [n for n,page in enumerate(texts,1) if needle in page]
            check(len(numbers)==1,"altered or split "+key)
            mapping[key] = numbers[0]
    artwork = inspect(doc,locations["figure"],folder/"figures",widths=(468,468*.66))
    return dict(pages=len(texts),tables=locations["table"],cells=cells,figures=artwork,
                references=len(links),embedded_fonts=sorted(seen),sha256=digest(content))


def build(folder,name,bundle,fetch):
    command = [os.getenv("TECTONIC","tectonic"),"--untrusted","--keep-logs","--keep-intermediates"]
    env = dict(os.environ,SOURCE_DATE_EPOCH=EPOCH,TZ="UTC")
    if bundle:
        env["TECTONIC_CACHE_DIR"] = str(folder.resolve()/"cache")
        command.extend(["--bundle",str(bundle.resolve())])
    if not fetch:
        command.append("--only-cached")
    t = subprocess.run([*command,name+".tex"],cwd=folder,env=env,capture_output=True,text=True,errors="replace")
    notes = t.stdout+"\n"+t.stderr
    (folder/(name+".txt")).write_text(notes)
    check(t.returncode==0,notes[-1800:])
    log = (folder/(name+".log")).read_text(errors="replace")
    errors = [l for l in log.splitlines() if BAD.search(l)]
    check(not errors,"TeX errors "+str(errors))
    check("Warning" not in (folder/(name+".blg")).read_text(),"BibTeX warnings")
    content = (folder/(name+".pdf")).read_bytes()
    return content,validate(content,folder,name=="draft")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("style",type=Path,help="Folder containing original tmlr.sty and tmlr.bst")
    p.add_argument("--work",type=Path,help="New local directory for sources, logs and both modes")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--bundle",type=Path,help="Local private TeX cache")
    group.add_argument("--fetch",action="store_true",help="Allow missing public TeX resources to download")
    p.add_argument("--write",action="store_true",help="Update the local proof and receipt")
    args = p.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        folder = args.work or Path(tmp)/"proof"
        check(not folder.exists(),"use a fresh work directory")
        materialize(folder,args.style)
        content,receipt = build(folder,"draft",args.bundle,args.fetch)
        _,review = build(folder,"anonymous",args.bundle,args.fetch)
        check(receipt["cells"]==review["cells"],"mode drift")
        data = (json.dumps({"local_proof":receipt,"template_test":review},sort_keys=True,indent=2)+"\n").encode()
        for name,value in (("draft.pdf",content),("checks.json",data)):
            if args.write:
                (HERE/name).write_bytes(value)
            check((HERE/name).read_bytes()==value,"out of date "+name)
        for r in (receipt,review):
            print(r["pages"],"pages",r["cells"],"cells",r["references"],"links",r["sha256"])


if __name__=="__main__":
    main()
