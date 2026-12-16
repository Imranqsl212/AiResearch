"""Build the fallback typesetting source from the very same audited paper."""
from pathlib import Path
import re
from unittest.mock import patch

from ..article import compose as a
from ..record import check, digest

HERE = Path(__file__).resolve().parent
STYLE = {
    "tmlr.sty":"816214ff5919aa457b6b443bee52b15d9561421417b7f8a50cc84651519f0002",
    "tmlr.bst":"306fd454cf40771bee01293eeb98d2c1cd5f4e11ed0cd7296b335f354fc45206",
}
HEAD = r"""\documentclass[10pt]{article}
\usepackage{tmlr}
\usepackage{amsmath,amssymb,booktabs,graphicx,array}
\usepackage[hidelinks]{hyperref}
\usepackage{url}
\hypersetup{pdfauthor={Anonymous authors},pdftitle={@title}}
\setlength{\emergencystretch}{1.2em}
\title{@heading}
\author{Anonymous authors\\Local formatting proof. This study has not been submitted.}
\begin{document}
\maketitle
\begin{abstract}
@abstract
\end{abstract}"""
DRAFT = "\\PassOptionsToPackage{preprint}{tmlr}\n\\input{anonymous.tex}\n"


def bibliography(source):
    # Retain the one audited destination per entry. Render software and preprint status for misc.
    entries = []
    for key in source.cites:
        item = source.refs[key]
        d = item["fields"]
        tex = a.reference(item)[1]
        url, = re.findall(r"\\href\{([^}]+)\}",tex)
        keep = [l.rstrip(",") for l in item["bib"].splitlines()[1:-1]
                if not l.lstrip().startswith(("url =","doi ="))]
        if item["kind"]=="misc":
            if "booktitle" in d:
                keep.append("  howpublished = {"+a.escape(d["booktitle"])+"}")
            if "eprint" in d:
                keep.append("  howpublished = {arXiv:"+d["eprint"]+"}")
                if "note" not in d:
                    keep.append("  note = {Preprint}")
        keep.append("  url = {"+url+"}")
        entries.append(item["bib"].splitlines()[0]+"\n"+",\n".join(keep)+"\n}")
    bib = ("\n\n".join(entries)+"\n").replace("ć",r"{\'c}").replace("–","--")
    check(bib.isascii(),"unencoded BibTeX input")
    return bib


def text():
    source = a.Source((a.DIR/"opening.md.in").read_text().strip()+"\n\n"+(a.DIR/"source.md.in").read_text().strip())
    _,tex = source.render("Anonymous authors")
    check(tex==(a.DIR/"blind.tex").read_text(),"rebuild the primary manuscript first")
    title,subtitle,abstract = [s.split(" ",1)[1] for s in source.blocks[:3]]
    head = (HEAD.replace("@title",a.escape(title+" "+subtitle))
            .replace("@heading",a.escape(title)+r"\\ "+a.escape(subtitle))
            .replace("@abstract",a.escape(abstract)))
    body = tex.split(r"\IEEEdisplaynontitleabstractindextext",1)[1].split(r"\begin{thebibliography}",1)[0]
    for i,key in enumerate(source.order["table"],1):
        data = source.tables[key]
        original = a.table_block(key,i,data)[1]
        native = a.table_block(key,i,dict(data,wide=False,pad=1.8 if data["wide"] else 3))[1]
        if len(data["rows"][0])<=8:
            native = native.replace(r"\footnotesize",r"\small")
        check(body.count(original)==1,"table identity "+key)
        body = body.replace(original,native)
    body = (body.replace(r"\cite{",r"\citep{").replace("Fig.~","Figure~")
            .replace("{figure*}","{figure}").replace("[!tb]","[!tbp]")
            .replace(r"width=\linewidth]{figures/faults",r"width=.66\linewidth]{figures/faults")
            .replace(r"\section*{Acknowledgments}",r"\subsubsection*{Use of AI assistance}"))
    end = "\\bibliography{references}\n\\bibliographystyle{tmlr}\n\\end{document}\n"
    return {"anonymous.tex":head+"\n\n"+body.strip()+"\n\n"+end,
            "draft.tex":DRAFT,"references.bib":bibliography(source)}


def materialize(folder,style):
    from ..article import figures as f
    from ..article.handoff import draw
    import json

    class Chart(f.Figure):
        def size(self,points):
            return max(points,8.74) if self.w==f.WIDTH else points

        def text_width(self,text,size,bold=False):
            return super().text_width(text,self.size(size),bold)

        def text(self,x,y,s,size=9,*args,**options):
            return super().text(x,y,s,self.size(size),*args,**options)

    folder.mkdir(parents=True,exist_ok=True)
    for name,expected in STYLE.items():
        data = (style/name).read_bytes()
        check(digest(data)==expected,"unverified template file "+name)
        (folder/name).write_bytes(data)
    for name,value in text().items():
        (folder/name).write_text(value)
    with patch.object(f,"OUT",folder/"figures"),patch.object(f,"Figure",Chart):
        f.OUT.mkdir(exist_ok=True)
        f.decision()
        f.effects()
        draw(Chart("handoff",f.WIDTH,228),json.loads((f.ROOT/"mailbox_control/results.json").read_bytes()))
        f.faults()
