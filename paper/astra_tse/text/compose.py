"""Generate the journal sources for both bylines. No downloads or TeX required."""
from argparse import ArgumentParser
from collections import defaultdict
import json
import re

from .measures import HERE, facts, require
from .references import bib_record, entry, escape, records, url
from .tables import FIGURES, tables

HEADER = r"""\RequirePackage[T1]{fontenc}
\documentclass[10pt,journal,compsoc]{IEEEtran}
\usepackage{amsmath,amssymb,booktabs,graphicx,xcolor,mathpazo,courier}
\usepackage[scaled=.95]{helvet}
\usepackage{cite,array}
\usepackage[hidelinks]{hyperref}
\urlstyle{same}
\hypersetup{pdfauthor={@byline},pdftitle={@title}}
\interdisplaylinepenalty=2500
\setlength{\emergencystretch}{1.3em}
\begin{document}
\markboth{Research manuscript, @date}{@running}
\title{@heading}
\author{@byline}
\IEEEtitleabstractindextext{\begin{abstract}@abstract\end{abstract}
\begin{IEEEkeywords}@keywords\end{IEEEkeywords}}
\maketitle
\IEEEdisplaynontitleabstractindextext
"""

FORMULAS = {
    "posterior": r"\Pr(\text{request}=z\mid \text{display}=z,h)=\frac{h}{h+(1-h)}=h.",
    "ceiling": r"A_{\max}=p-\left(p-\tfrac{1}{2}\right)\frac{C}{N}.",
    "screen": r"\frac{J}{K}-\frac{1}{2}=\frac{S-N}{2K}.",
    "value": r"R_0-R_r=\frac{N-C}{N}\left(R_0-R_d\right).",
}
TYPES = {"equation": "eq", "table": "tab", "figure": "fig"}
MARK = re.compile(r"\{\{([a-z0-9_]+)\}\}")
SPECIAL = re.compile(r"(\[@[\w,]+\]|\[\[(?:fig|tab|eq|sup):[a-z0-9_-]+\]\]|\$[^$]+\$|\*\*.+?\*\*|\x60[^\x60]+\x60)")


def signed_cell(s):
    return re.sub(r"(?<!\w)-(?=\d)", lambda _: r"\ensuremath{-}", escape(s))


def render_table(key, number, tab):
    caption = tab["caption"]
    md = [f"**Table {number}.** {caption}", ""]
    left = tab["left"]
    layout = "l"*left + "r"*(len(tab["columns"])-left)
    kind = "table*" if tab["wide"] else "table"
    tex = [r"\begin{" + kind + r"}[!tb]", r"\centering",
           r"\caption{" + escape(caption) + r"}\label{tab:" + key + "}",
           r"\footnotesize\setlength{\tabcolsep}{" + str(tab["pad"]) + r"pt}\renewcommand{\arraystretch}{1.12}",
           r"\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}" + layout + r"@{}}", r"\toprule"]
    for i, row in enumerate([tab["columns"], *tab["rows"]]):
        md.append("| "+" | ".join(row)+" |")
        if not i:
            md.append("| "+" | ".join("---" if k == "l" else "---:" for k in layout)+" |")
        if i == 1 or i-1 in tab["rules"]:
            tex.append(r"\midrule")
        cells = [signed_cell(k) for k in row]
        if not i or row[0] == "Total":
            cells = [r"\textbf{" + x + "}" for x in cells]
        tex.append(" & ".join(cells) + r" \\")
    md += ["", tab["note"]]
    tex += [r"\bottomrule", r"\end{tabular*}\par\vspace{2pt}",
            r"\parbox{\linewidth}{\footnotesize\raggedright " + escape(tab["note"]) + "}",
            r"\end{" + kind + "}"]
    return "\n".join(md), "\n".join(tex)


def render_figure(key, number, fig):
    path = "figures/" + key
    kind = "figure*" if fig["wide"] else "figure"
    caption = fig["caption"]
    md = f"![{caption}]({path}.png)\n\n**Figure {number}.** {caption}"
    tex = "\n".join([r"\begin{" + kind + r"}[!tb]", r"\centering",
                     r"\includegraphics[width=\linewidth]{" + path + ".pdf}",
                     r"\caption{" + escape(caption) + r"}\label{fig:" + key + "}",
                     r"\end{" + kind + "}"])
    return md, tex


def json_text(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


class Article:
    def __init__(self, blind, guide):
        self.blind = blind
        self.meta = json.loads((HERE / "metadata.json").read_bytes())
        self.guide = guide
        self.appendices = {}
        self.claims = facts()
        self.data = {"tab": tables(), "fig": FIGURES, "eq": FORMULAS}
        self.ordinal = {tag: {} for tag in self.data}
        self.available = records()
        self.cited = {}
        self.calls = defaultdict(list)
        self.mentions = defaultdict(list)
        self.used = set()
        self.section = "Abstract"
        self.title = self.meta["title"]
        self.byline = "Anonymous authors" if blind else ", ".join(self.meta["authors"])
        self.abstract = self.expand((HERE / "abstract.md.in").read_text().strip())
        self.body = []
        for path in sorted(HERE.glob("[0-9][0-9]-*.md.in")):
            for text in path.read_text().strip().split("\n\n"):
                if text.startswith("## "):
                    self.section = text[3:]
                if text.startswith("@") and text != "@archive":
                    kind, name = text[1:].split()
                    tag = TYPES[kind]
                    require(name in self.data[tag] and name not in self.ordinal[tag], "float " + name)
                    self.ordinal[tag][name] = len(self.ordinal[tag]) + 1
                self.body.append(self.expand(text))
        for tag in self.ordinal:
            require(set(self.ordinal[tag]) == set(self.data[tag]), "unplaced artifact " + tag)
        require(set(self.calls) == set(self.claims), "unreferenced claim " +
                str(set(self.claims) - set(self.calls)))
        require(100 <= len(self.abstract.split()) <= 200 and not SPECIAL.search(self.abstract),
                "IEEE abstract constraints")

    def expand(self, text):
        def replace(hit):
            key = hit.group(1)
            self.calls[key].append(self.section)
            return self.claims[key]["display"]
        result = MARK.sub(replace, text)
        require("{{" not in result and "}}" not in result, "unresolved fact")
        return result

    def inline(self, text):
        md, tex = [], []
        for i, s in enumerate(SPECIAL.split(text)):
            if i % 2 == 0:
                require(not re.search(r"\[\[|\]\]|\[@|\*\*|[$\x60]", s), "damaged markup " + s[:70])
                plain, lit = s, escape(s)
            elif s.startswith("[@"):
                ids = s[2:-1].split(",")
                for ref in ids:
                    require(ref in self.available, "reference " + ref)
                    self.cited.setdefault(ref, len(self.cited)+1)
                    self.mentions[ref].append(self.section)
                plain = "[" + ", ".join(str(self.cited[r]) for r in ids) + "]"
                lit = r"\cite{" + ",".join(ids) + "}"
            elif s.startswith("[[sup:"):
                key = s[6:-2]
                label = self.guide[key]
                self.appendices.setdefault(key,dict(label=label,sections=[]))["sections"].append(self.section)
                plain, lit = f"[{label}](../supplement/guide.md#{key})", label
            elif s.startswith("[["):
                tag, key = s[2:-2].split(":")
                self.used.add((tag, key))
                ix = self.ordinal[tag][key]
                plain = {"fig": f"Fig. {ix}", "tab": f"Table {ix}", "eq": f"({ix})"}[tag]
                lit = (r"\eqref{eq:" + key + "}" if tag == "eq" else
                       ("Fig." if tag == "fig" else "Table") + r"~\ref{" + tag + ":" + key + "}")
            elif s.startswith("$"):
                plain = lit = s
            elif s.startswith("**"):
                plain, lit = s, r"\textbf{" + escape(s[2:-2]) + "}"
            else:
                code = escape(s[1:-1]).replace(r"\_", r"\_\allowbreak{}").replace(".", r".\allowbreak{}")
                plain, lit = s, r"\texttt{" + code + "}"
            md.append(plain)
            tex.append(lit)
        return "".join(md), "".join(tex)

    def render(self, item):
        if item.startswith("## "):
            self.section = heading = item[3:]
            style = "section*" if heading in ("Data and code availability", "Acknowledgment") else "section"
            return item, "\\" + style + "{" + escape(heading) + "}"
        if item.startswith("### "):
            return item, r"\subsection{" + escape(item[4:]) + "}"
        if item.startswith("* "):
            rows = [self.inline(line.removeprefix("* ")) for line in item.splitlines()]
            plain = "\n".join("* " + p for p, _ in rows)
            tex = "\n".join([r"\begin{itemize}", *(r"\item " + t for _, t in rows), r"\end{itemize}"])
            return plain, tex
        if item == "@archive":
            if self.blind:
                return self.inline("The byline-free companion includes the exact source records used here.")
            link = self.meta["repository"] + "/tree/" + self.meta["snapshot"] + "/paper/astra_next"
            sentence = "The preceding public revision contains the original experiment and an earlier analysis."
            plain = sentence.replace("preceding public revision", "[preceding public revision](" + link + ")")
            tex = sentence.replace("preceding public revision", r"\href{" + url(link) +
                                   "}{preceding public revision}")
            return plain, tex
        if item.startswith("@"):
            kind, key = item[1:].split()
            tag = TYPES[kind]
            ix, data = self.ordinal[tag][key], self.data[tag][key]
            if tag == "eq":
                return ("$$\n" + data + r"\tag{" + str(ix) + "}\n$$",
                        r"\begin{equation}\label{eq:" + key + "}\n" + data + "\n" + r"\end{equation}")
            if tag == "fig":
                return render_figure(key, ix, data)
            return render_table(key, ix, data)
        return self.inline(item)

    def produce(self):
        self.section = "Abstract"
        keywords = ", ".join(self.meta["keywords"])
        md = ["# " + self.title, self.byline, "## Abstract", self.abstract, "**Index terms** " + keywords]
        top = HEADER
        for key, v in dict(title=self.title, byline=self.byline, date=self.meta["date"],
                           running=self.meta["running"], abstract=self.abstract, keywords=keywords).items():
            top = top.replace("@" + key, escape(v))
        top = top.replace("@heading", escape(self.title).replace("? ", "?"+r"\\ "))
        tex = [top.rstrip()]
        for item in self.body:
            plain, lit = self.render(item)
            md.append(plain)
            tex.append(lit)
        require(all((tag, k) in self.used for tag in self.ordinal for k in self.ordinal[tag]),
                "missing reference to figure, equation or table")
        require(self.available.keys() == self.cited.keys(), "unused sources")
        md.append("## References")
        split = self.meta.get("split_before_reference")
        if split:
            require(1 < split <= len(self.cited), "reference column break")
            tex.append(r"\IEEEtriggeratref{" + str(split) + "}")
        tex.append(r"\begin{thebibliography}{99}\raggedright\interlinepenalty=10000\relax")
        bib, links = [], []
        for key, i in self.cited.items():
            data = self.available[key]
            plain, lit, link = entry(data)
            links.append(link)
            md.append(f"[{i}] {plain}")
            tex.append(r"\bibitem{" + key + "}" + lit)
            bib.append(bib_record(key, data))
        tex.append(r"\end{thebibliography}" + "\n" + r"\end{document}")
        index = dict(ordinal=self.ordinal, names=self.cited, links=links, figures=FIGURES,
                     tables=self.data["tab"], abstract_words=len(self.abstract.split()),
                     references=self.mentions, supplement=self.appendices)
        claims = {k: dict(v, sections=self.calls[k]) for k, v in self.claims.items()}
        return ("\n\n".join(md) + "\n", "\n\n".join(tex) + "\n",
                "\n\n".join(bib) + "\n", json_text(index), json_text(claims))


def sources():
    from ..supplement.compose import contents
    from ..supplement.model import index_by_key
    guide = index_by_key(contents())
    data = {}
    byline = json.loads((HERE/"metadata.json").read_bytes())["authors"]
    for name in (("article", "review") if byline else ("review",)):
        md, tex, bib, idx, measures = Article(name == "review", guide).produce()
        data[name+".md"] = md
        data[name+".tex"] = tex
        for file, body in (("article.bib", bib), ("index.json", idx), ("claims.json", measures)):
            require(data.setdefault(file, body) == body, "blind copies differ on " + file)
    return data


def build(write=False):
    data = sources()
    for name, expected in data.items():
        path = HERE / name
        if write:
            path.write_text(expected, encoding="utf-8")
        require(path.read_text(encoding="utf-8") == expected, "stale article source " + name)
    index = json.loads(data["index.json"])
    print(len(json.loads(data["claims.json"])), "facts,", len(index["names"]), "references,",
          index["abstract_words"], "abstract words")


if __name__ == "__main__":
    flags = ArgumentParser(description=__doc__)
    flags.add_argument("--write", action="store_true")
    build(flags.parse_args().write)
