"""Build bounded, deterministic local review bundles and check their delivered bytes."""
import re
import tempfile
import zipfile
from pathlib import Path
from pypdf import PdfReader
from io import BytesIO
from .replay import HERE,inputs,command,check_manifest,sha256
from .render import AUTHOR

ROOT=HERE.parents[1]
OUT=HERE/"dist"
ID=re.compile(r"Zakirov|Iosifova|Kramich|Imranqsl212|AiResearch\b|/Users/|/home/|[\w.-]+@[\w.-]+\.\w+",re.I)


def assemble(blind):
    found={p.as_posix():(ROOT/p).read_bytes() for p in inputs()}
    for p in (ROOT/"analysis/runner_history_panel_20261208_v2").glob("*amendment.*"):
        found[str(p.relative_to(ROOT))]=p.read_bytes()
    for p in HERE.rglob("*"):
        rel=p.relative_to(HERE)
        if not p.is_file() or p.is_symlink() or p.suffix not in (".py",".md",".json",".jsonl",".src",".pdf",".bib",".csv",".png",".html"):
            continue
        if rel.parts[0] in {"history","review","dist","talk","communication"} or p.name in {
                "pack.py","anonymous.pdf","anonymous.md","REVIEW.md","README-local.md","render.py","release.py"}:
            continue
        data=p.read_bytes()
        if blind:
            if p.name=="manuscript.pdf":
                data=(HERE/"anonymous.pdf").read_bytes()
            if p.name in ("manuscript.src","manuscript.md"):
                data=data.replace(AUTHOR.encode(),b"Anonymous review copy")
        found[p.relative_to(ROOT).as_posix()]=data
    found["paper/astra/requirements.txt"]=(HERE/"requirements.txt").read_bytes()
    found["VERA-NOTICE.txt"]=(HERE/"communication/VERA-NOTICE.txt").read_bytes()
    found["README.md"]=(HERE/"REVIEW.md").read_bytes()
    for k,v in found.items():
        if k.endswith(".png"):
            from PIL import Image
            data=str(Image.open(BytesIO(v)).info)
        elif k.endswith(".pdf"):
            pdf=PdfReader(BytesIO(v))
            data=str(pdf.metadata)+" ".join(p.extract_text() for p in pdf.pages)
            if pdf.attachments:
                raise ValueError(k)
        else:
            data=v.decode("utf-8",errors="ignore")
        if blind and (m:=ID.search(k+" "+data)):
            raise ValueError((k,m.group()))
        if zipfile.is_zipfile(BytesIO(v)) or ".git" in Path(k).parts:
            raise ValueError(k)
    found["SHA256SUMS"]="".join(sha256(v).hexdigest()+"  "+k+"\n" for k,v in sorted(found.items())).encode()
    OUT.mkdir(exist_ok=True)
    out=OUT/("anonymous.zip" if blind else "authors.zip")
    with zipfile.ZipFile(out,"w") as z:
        for k,v in sorted(found.items()):
            z.writestr(zipfile.ZipInfo(k,(2026,12,13,0,0,0)),v,compress_type=zipfile.ZIP_DEFLATED)
    with tempfile.TemporaryDirectory() as tmp,zipfile.ZipFile(out) as z:
        z.extractall(tmp)
        check_manifest(Path(tmp))
        command(tmp,"-m","paper.astra.replay")
        check_manifest(Path(tmp))
    print(out.name,sha256(out.read_bytes()).hexdigest(),flush=True)


if __name__=="__main__":
    assemble(True)
    assemble(False)
