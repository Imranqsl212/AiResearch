"""One article source, two formats and two bylines. Standard library only."""
from hashlib import sha256
from pathlib import Path
import json
import re
import unicodedata

from .values import DIR,FIGURES,EQUATIONS,tables
from ..record import ROOT,check

LATEX = r"""\RequirePackage[T1]{fontenc}
\documentclass[10pt,journal,compsoc]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,xcolor,mathpazo,courier}
\usepackage[scaled=.95]{helvet}
\usepackage{cite,balance,array}
\usepackage[hidelinks]{hyperref}
\hypersetup{pdfauthor={@author},pdftitle={@title}}
\interdisplaylinepenalty=2500
\setlength{\emergencystretch}{1.2em}
\begin{document}
\markboth{Research manuscript, December 2026}{Execution history and code revision}
\title{@heading}
\author{@author}
\IEEEtitleabstractindextext{\begin{abstract}@abstract\end{abstract}
\begin{IEEEkeywords}Program repair, test oracles, code generation, empirical software engineering\end{IEEEkeywords}}
\maketitle
\IEEEdisplaynontitleabstractindextext
"""
# Macros belong only in math spans. Escape the rest as data in both the text and tables.
ESC = {"#":r"\#","%":r"\%","&":r"\&","_":r"\_","$":r"\$","{":r"\{","}":r"\}",
       "−":r"\ensuremath{-}", "–":"--","—":"---","×":r"\ensuremath{\times}","’":"'",
       "“":"''","”":"''","≈":r"\ensuremath{\approx}","≤":r"\ensuremath{\leq}",
       "≥":r"\ensuremath{\geq}","→":r"\ensuremath{\rightarrow}","£":r"\pounds{}",
       "½":r"\ensuremath{\frac12}"}
ESC["“"] = chr(96)*2
ESC.update({"ć":r"\'{c}", "ü":r'\"{u}',"é":r"\'{e}","ö":r'\"{o}'})
SPECIAL = re.compile(r"(@[ctf]\([a-z0-9_,]+\)|\$[^$\n]+\$|~[^~\n]+~|\*\*[^*\n]+\*\*)")


def escape(text):
    return "".join(ESC.get(c,c) for c in text)


def value(s):
    # Local reference records have one braced field per line.
    s = s.replace(r"{\'c}","ć").replace(r'{\"u}',"ü").replace(r"{\'a}","á")
    s = s.replace(r"{\"o}","ö").replace(r"{\'e}","é").replace(r"{\v{s}}","š")
    s = s.replace("{","").replace("}","").replace("--","–").replace(r"\&","&")
    return unicodedata.normalize("NFC",s.replace(r"\_","_"))


def references():
    refs = {}
    for p in (ROOT.parent/"astra/related/sources.bib",ROOT/"related/sources.bib",
              ROOT/"test_sources/sources.bib",ROOT/"usage_evidence/sources.bib",
              ROOT/"release_calls/sources.bib"):
        for item in re.finditer(r"^@(\w+)\{([^,\s]+),\n(.*?)^\}",p.read_text(),re.M|re.S):
            kind,key,entry = item.groups()
            fields = {k:value(v) for k,v in re.findall(r"^\s*(\w+) = \{(.*)\},?$",entry,re.M)}
            check(key not in refs and all(k in fields for k in ("title","author","year")),"reference "+key)
            refs[key] = dict(kind=kind,fields=fields,bib=item[0])
    return refs


def initials(person):
    terms = person.split()
    if terms[-2:] == ["Van", "Roy"]:
        terms[-2:] = ["Van Roy"]
    return " ".join("-".join(p[0]+"." for p in t.split("-") if p) for t in terms[:-1])+" "+terms[-1]


def reference(item):
    d = item['fields']
    persons = [initials(a) for a in d["author"].split(" and ")]
    people = persons[0]+" et al." if len(persons)>6 else (
        ", ".join(persons[:-1])+(", and " if len(persons)>2 else " and ")+persons[-1]
        if len(persons)>1 else persons[0])
    venue = d.get("journal",d.get("booktitle",""))
    pub = []
    if venue:
        pub.append(venue)
    if not venue and "eprint" in d:
        pub += ["arXiv:"+d["eprint"],"preprint"]
    for field,label in (("volume","vol. "),("number","no. "),("pages","pp. "),("eid","Art. ")):
        if field in d:
            num = d[field]
            if field=="pages" and "–" not in num:
                label = "Art. " if venue=="AI" or (num.isdigit() and len(num)>4) else "p. "
            pub.append(label+num)
    pub.append(d["year"])
    url = "https://doi.org/"+d["doi"] if "doi" in d else d["url"]
    if d.get("doi")=="10.18653/2026.emnlp-main.37":
        url = d["url"]
    info = ", ".join(pub)+"."
    check(not any("\\" in s for s in (people,info,d["title"])),"unparsed BibTeX "+d["title"])
    plain = f"{people}, “[{d['title']}]({url}),” {info}"
    title = escape(d["title"])
    tex = (escape(people)+", "+chr(96)*2+r"\href{"+url.replace("%",r"\%")+"}{"+title+"},'' "+escape(info))
    return plain,tex


def number(row):
    return str(row)


def table_block(name,idx,data):
    rows,cap = data['rows'],data['caption']
    m = [f"**Table {number(idx)}.** {cap}","","| "+" | ".join(rows[0])+" |",
         "| "+" | ".join(["---"]*data["left"]+["---:"]*(len(rows[0])-data["left"]))+" |"]
    m += ["| "+" | ".join(r)+" |" for r in rows[1:]]
    kind = "table*" if data["wide"] else "table"
    layout = "l"*data["left"]+"r"*(len(rows[0])-data["left"])
    pagewidth = r"\textwidth" if data["wide"] else r"\columnwidth"
    t = [r"\begin{"+kind+r"}[!tb]",r"\centering",r"\caption{"+escape(cap)+r"}\label{tab:"+name+"}",
         r"\footnotesize\setlength{\tabcolsep}{"+str(data["pad"])+r"pt}\renewcommand{\arraystretch}{1.13}",
         r"\begin{tabular*}{"+pagewidth+r"}{@{\extracolsep{\fill}}"+layout+r"@{}}",r"\toprule"]
    for i,row in enumerate(rows):
        if i in data["separators"]:
            t.append(r"\midrule")
        cells = [escape(c) for c in row]
        if i==0:
            cells = [r"\textbf{"+c+"}" for c in cells]
        else:
            cells = [s if j<data["left"] else re.sub(r"(?<![\w])-(?=\d)",r"\\ensuremath{-}",s)
                     for j,s in enumerate(cells)]
        t.append(" & ".join(cells)+r" \\")
        if not i:
            t.append(r"\midrule")
    t += [r"\bottomrule",r"\end{tabular*}",r"\end{"+kind+"}"]
    return "\n".join(m),"\n".join(t)


def figure_block(name,idx):
    wide,cap = FIGURES[name]
    kind = "figure*" if wide else "figure"
    p = "figures/"+name
    plain = f"![Figure {idx}. {cap}]({p}.png)\n\n**Figure {idx}.** {cap}"
    tex = "\n".join([r"\begin{"+kind+r"}[!tb]",r"\centering",
                     r"\includegraphics[width=\linewidth]{"+p+".pdf}",
                     r"\caption{"+escape(cap)+r"}\label{fig:"+name+"}",
                     r"\end{"+kind+"}"])
    return plain,tex


class Source:
    def __init__(self,text):
        self.tables = tables()
        self.refs = references()
        self.blocks = [x.replace("\n"," ") for x in text.strip().split("\n\n") if x.strip()]
        self.cites = {}
        self.order = {k:[] for k in ("table","figure","equation")}
        for block in self.blocks:
            if block.startswith("!"):
                k,name = block[1:].split()
                check(name not in self.order[k],"duplicate block")
                self.order[k].append(name)
        self.used = {"table":set(),"figure":set()}

    def inline(self,txt):
        md,tex = [],[]
        for i,t in enumerate(SPECIAL.split(txt)):
            if not i%2:
                check(not re.search(r"@[ctf]\(|[$~]|\*\*",t),"broken inline markup "+t[:50])
                m,l = t,escape(t)
            elif t.startswith("@c"):
                keys = t[3:-1].split(",")
                for k in keys:
                    check(k in self.refs,"missing ref "+k)
                    self.cites.setdefault(k,len(self.cites)+1)
                m = "["+", ".join(str(self.cites[k]) for k in keys)+"]"
                l = r"\cite{"+",".join(keys)+"}"
            elif t.startswith("@"):
                key = t[3:-1]
                kind,short,tag = ("figure","Fig.","fig") if t[1]=="f" else ("table","Table","tab")
                self.used[kind].add(key)
                num = 1+self.order[kind].index(key)
                m = short+" "+(number(num) if kind=="table" else str(num))
                l = short+r"~\ref{"+tag+":"+key+"}"
            elif t.startswith("~"):
                m,l = chr(96)+t[1:-1]+chr(96),r"\texttt{"+escape(t[1:-1])+"}"
            elif t.startswith("**"):
                m,l = t,r"\textbf{"+escape(t[2:-2])+"}"
            else:
                m,l = t,t
            md.append(m)
            tex.append(l)
        return "".join(md),"".join(tex)

    def render(self,authors):
        lead,subtitle,abstract = self.blocks[:3]
        check(lead.startswith("# ") and subtitle.startswith(": ") and abstract.startswith("Abstract. "),"header")
        title,subtitle,abstract = lead[2:],subtitle[2:],abstract[len("Abstract. "):]
        check(100<=len(abstract.split())<=200 and "@" not in abstract and "$" not in abstract,"abstract")
        mr = [lead,"## "+subtitle,authors,"### Abstract",abstract]
        start = (LATEX.replace("@title",escape(title+" "+subtitle))
                 .replace("@heading",escape(title)+r"\\ "+escape(subtitle))
                 .replace("@author",escape(authors)).replace("@abstract",escape(abstract)))
        tr = [start]
        section = sub = 0
        for block in self.blocks[3:]:
            if block=="## Acknowledgments":
                m,t = block,r"\section*{Acknowledgments}"
            elif block.startswith("## "):
                section += 1
                sub = 0
                m,t = "## "+str(section)+"   "+block[3:],r"\section{"+escape(block[3:])+"}"
            elif block.startswith("### "):
                sub += 1
                m,t = "### "+str(section)+"."+str(sub)+"   "+block[4:],r"\subsection{"+escape(block[4:])+"}"
            elif block.startswith("!"):
                kind,name = block[1:].split()
                idx = 1+self.order[kind].index(name)
                if kind=="figure":
                    m,t = figure_block(name,idx)
                elif kind=="table":
                    m,t = table_block(name,idx,self.tables[name])
                else:
                    expr = EQUATIONS[name]
                    m = "$$\n"+expr+r"\tag{"+str(idx)+"}\n$$"
                    t = r"\begin{equation}"+expr+r"\label{eq:"+name+r"}\end{equation}"
            else:
                m,t = self.inline(block)
            mr.append(m)
            tr.append(t)
        check(all(set(self.order[k])==v for k,v in self.used.items()),"missing table or figure citation")
        mr += ["## References"]
        tr += [r"\begin{thebibliography}{99}",r"\raggedright"]
        for key,i in self.cites.items():
            m,t = reference(self.refs[key])
            mr.append(f"[{i}] "+m)
            tr.append(r"\bibitem{"+key+"} "+t)
        tr += [r"\end{thebibliography}",r"\end{document}"]
        return "\n\n".join(mr)+"\n","\n\n".join(tr)+"\n"

    def index(self):
        from ..claims import crosswalk
        return {"bibliography":self.cites,"order":self.order,"claims":crosswalk(self.order),
                "tables":{k:self.tables[k] for k in self.order["table"]},
                "figures":{k:FIGURES[k][1] for k in self.order["figure"]},
                "equations":{k:EQUATIONS[k] for k in self.order["equation"]}}


def artifacts(blind_only=False):
    source = Source((DIR/"opening.md.in").read_text().strip()+"\n\n"+(DIR/"source.md.in").read_text().strip())
    out = {}
    for filename,byline in (("blind","Anonymous authors"),("study",None)):
        if not byline:
            if blind_only:
                continue
            byline = (DIR/"authors.txt").read_text().strip()
        md,tex = source.render(byline)
        out[filename+".md"] = md
        out[filename+".tex"] = tex
    out["article.bib"] = "\n\n".join(source.refs[k]['bib'] for k in source.cites)+"\n"
    out["index.json"] = json.dumps(source.index(),sort_keys=True,indent=2,ensure_ascii=False)+"\n"
    return out


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    parser.add_argument("--blind-only",action="store_true")
    args = parser.parse_args()
    for name,content in artifacts(args.blind_only).items():
        path = DIR/name
        if args.write:
            path.write_bytes(content.encode())
        check(content.encode()==path.read_bytes(),"article drift "+name)
        print(name,len(content.split()),"words",sha256(content.encode()).hexdigest()[:16])


if __name__=="__main__":
    main()
