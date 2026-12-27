"""Bind individual numerical selectors to the positions where they appear.

Default and --write use only stdlib. --pdf reads the supplied PDFs using
PDFium. --prove additionally collects both endpoints of every selector from
a fresh instrumented TeX build in a separate directory, without networking.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
import re
import shutil
import sys
from tempfile import TemporaryDirectory

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from claims import INDEX,build as source_claims
from records import HERE, decode, file_hash, pretty, render, require, sha, tabulate

DOCS=("manuscript","appendix")
TABLE="results/project_rows.tex"
TEX=tuple(name+".tex" for name in DOCS)+(TABLE,)
INPUTS=(*TEX,"style.tex","results/values.tex","references.bib",
        *(f"figures/{p}.pdf" for p in ("intervals","projects","suites","receiver","design","contributions","policies","layout")))
FILE=HERE/"evidence/printed.json"
CSV=HERE/"results/printed.csv"
PDF=HERE/"output/pdf"
SP=F(7200,7227*65536)  # 1/65536 TeX pt, in PDF points

# A non-immediate write records the coordinates when shipout decides the
# actual placement. Source line order alone fails for floats and two columns.
MARKS=r"""
\newcommand{\locateval}[2]{\ifvmode\leavevmode\fi\pdfsavepos\write16{XBEGIN#1:\the\pdflastxpos,\the\pdflastypos,\thepage.}\xval{#2}\pdfsavepos\write16{XEND#1:\the\pdflastxpos,\the\pdflastypos,\thepage.}}
"""


def values():
    check_abstract((HERE/"manuscript.tex").read_text(encoding="utf8"))
    rows,defs=source_claims(TEX)
    require(tabulate(rows)==(HERE/"results/claims.csv").read_bytes() and
            defs==(HERE/"results/values.tex").read_bytes(),"outdated claim data")
    return rows


def identities():
    return {f:file_hash(HERE/f) for f in (*INPUTS,"results/claims.csv",
            *(f"output/pdf/{d}.pdf" for d in DOCS))}


def visible(text):
    # This is the deliberately small grammar produced by claims.typeset.
    return (text.replace("{}", "").replace(r"\ensuremath{","").replace(r"\code{","")
            .replace("}", "").replace(r"\_","_"))


def instrument(folder,rows):
    index=0
    for path in INPUTS:
        dest=folder/path
        dest.parent.mkdir(parents=True,exist_ok=True)
        if path=="style.tex":
            dest.write_text((HERE/path).read_text(encoding="utf8")+MARKS,encoding="utf8")
        elif path in TEX:
            def mark(m):
                nonlocal index
                r=rows[index]
                require((r["document"],r["key"])==(path,m[1]),"selector order")
                index+=1
                return r"\locateval{"+str(index)+"}{"+m[1]+"}"
            dest.write_text(INDEX.sub(mark,(HERE/path).read_text(encoding="utf8")),encoding="utf8")
        else:
            shutil.copyfile(HERE/path,dest)
    require(index==len(rows),"unmarked selector")


def positions(log):
    found={}
    for side,n,x,y,page in re.findall(r"X(BEGIN|END)(\d+):(\d+),(\d+),(\d+)\.",log):
        key=int(n),side
        require(key not in found,"duplicated selector mark")
        found[key]=(int(page),int(x),int(y))
    for n in sorted({i for i,_ in found}):
        require((n,"BEGIN") in found and (n,"END") in found,"incomplete selector")
        a,x,y=found[n,"BEGIN"]
        b,u,v=found[n,"END"]
        require(a==b and y==v and x<u,"wrapped or empty selector")
        yield n,[a,x,y,u]


def scaled_table(path,page):
    """The sole resizebox scales around a point in the translated PDF frame."""
    import pypdf
    sheet=pypdf.PdfReader(path,strict=True).pages[page-1]
    matrices=[list(map(str,args)) for args,op in sheet.get_contents().operations if op==b"cm"]
    require(len(matrices)==2,"recheck resized tabular transform")
    return matrices


def prove(rows,bundle):
    from document_check import build
    placed=[None]*len(rows)
    with TemporaryDirectory(prefix="xq6eu-proof-") as tmp:
        work=Path(tmp)
        instrument(work,rows)
        build(work,bundle,source=work)
        for name in DOCS:
            pdf=name+".pdf"
            require(file_hash(work/pdf)==file_hash(PDF/pdf),"instrumentation changed "+pdf)
            log=(work/(name+".log")).read_text(encoding="utf8")
            for n,span in positions(log):
                require(1<=n<=len(rows) and placed[n-1] is None and document(rows[n-1])==name,
                        "unknown or duplicate anchor ID")
                placed[n-1]=span
    require(all(placed),"unprinted value")
    page,={s[0] for s,r in zip(placed,rows,strict=True) if r["document"]==TABLE}
    return dict(pins=identities(),positions=placed,
                resize=scaled_table(PDF/"appendix.pdf",page),macro=sha(MARKS.encode()))


def document(row):
    return "appendix" if row["document"]==TABLE else Path(row["document"]).stem


def box(span,resize=None):
    require(len(span)==4 and all(type(n) is int for n in span),"non-integer position")
    page,start,base,end=span
    left,y,right=(t*SP for t in (start,base,end))
    if resize:
        translation,scale=(list(map(F,args)) for args in resize)
        require(len(translation)==len(scale)==6 and translation[:4]==[1,0,0,1]
                and scale[1:3]==[0,0] and 0<scale[0]==scale[3]<=1,"table transform")
        def adjust(v,dim):
            return translation[dim]+scale[dim]+scale[0]*(v-translation[dim])
        left,y,right=adjust(left,4),adjust(y,5),adjust(right,4)
    require(page>0 and 0<left<right<612 and right-left>1 and 2<y<786,"out of page bounds")
    return [page,*[f"{float(n):.4f}" for n in (left,y,right)]]


def ledger(rows,proof):
    require(proof["pins"]==identities() and proof["macro"]==sha(MARKS.encode()),
            "the PDFs, tables, markup or marking method changed")
    require(proof["resize"] and len(proof["positions"])==len(rows),"missing proof record")
    from statements import index,inventory
    defs,docs=inventory()
    mapping={doc+".tex":index(defs,len(lines),doc) for doc,lines in docs.items()}
    out=[]
    lines=defaultdict(list)
    for n,(r,span) in enumerate(zip(rows,proof["positions"],strict=True),1):
        page,left,base,right=box(span,proof["resize"] if r["document"]==TABLE else None)
        filename=document(r)+".pdf"
        lines[filename,page,base].append((float(left),float(right)))
        claim="roster" if r["document"]==TABLE else mapping[r["document"]][int(r["line"])]["id"]
        out.append(dict(occurrence=n,claim=claim,pdf=filename,page=page,left=left,baseline=base,right=right,
                        printed=visible(r["tex"]),key=r["key"],source=r["document"],
                        line=r["line"],column=r["column"]))
    for intervals in lines.values():
        ordered=sorted(intervals)
        require(all(i[1]<=j[0] for i,j in zip(ordered,ordered[1:])),"overlapping positions")
    return out


def check_abstract(source, rendered=None):
    """Use the common range of the two general guides for this draft.

    One selector represents one numerical token in this abstract. Check the
    rendered count separately, since a PDF extractor can split a hyphenation.
    A single paragraph of prose with inline numerical selectors, percentages
    and punctuation is sufficient. Reject other TeX rather than guessing.
    """
    start, end = r"\begin{abstract}", r"\end{abstract}"
    require(source.count(start) == source.count(end) == 1 and source.index(start) < source.index(end),
            "missing or duplicate abstract")
    body = source.split(start)[1].split(end)[0].strip()
    prose = re.sub(r"\\xval\{[a-zA-Z0-9_:./-]+\}", "0", body).replace(r"\%", "")
    require(not re.search(r"\n\s*\n|[\\{}$%#&_^~]", prose), "abstract must be a single paragraph of prose")
    for label, text in (("source", prose), ("PDF", rendered)):
        if text is not None:
            require(150 <= len(text.split()) <= 200, f"{label} abstract length outside 150-200 words")


def check_review_pages(doc, pages, *, note=HERE/"AUTHOR_REVIEW.md"):
    """Check the current handoff, including pages without numerical anchors."""
    row = re.findall(r"^\| Format and cost \| (.+?) \|$", note.read_text(encoding="utf8"), re.M)
    require(len(row) == 1, "missing or duplicate author layout row")
    match = re.match(r"The text and references occupy ([1-9]\d*) draft pages, "
                     r"with ([1-9]\d*) pages in a separate technical appendix\.", row[0])
    require(match and doc in DOCS and type(pages) is int and
            int(match[1 + DOCS.index(doc)]) == pages,
            f"author review disagrees with {doc} PDF page count")


def read_values(rows,proof):
    import pypdfium2 as pdfium
    page,={r["page"] for r in rows if r["source"]==TABLE}
    require(scaled_table(PDF/"appendix.pdf",page)==proof["resize"],"table coordinates")
    for doc in DOCS:
        name=doc+".pdf"
        file=pdfium.PdfDocument(PDF/name)
        try:
            check_review_pages(doc, len(file))
            group=defaultdict(list)
            for r in rows:
                if r["pdf"]==name:
                    require(1<=r["page"]<=len(file),"page not present")
                    group[r["page"]].append(r)
            for n in group:
                sheet=file[n-1]
                text=sheet.get_textpage()
                try:
                    for r in group[n]:
                        x,y,u=(float(r[k]) for k in ("left","baseline","right"))
                        raw=text.get_text_bounded(x+.2,y-2,u-.2,y+6)
                        shown=raw.strip().replace("−","-").replace("’","'").replace("‘","'")
                        require(shown==r["printed"],
                                f"{name} page {n}, {r['key']}, {r['printed']!r} vs {shown!r}")
                finally:
                    text.close()
                    sheet.close()
        finally:
            file.close()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true",help="derive the CSV from the saved position record")
    p.add_argument("--pdf",action="store_true",help="check each location in the two original PDFs")
    p.add_argument("--prove",action="store_true",help="also rebuild both instrumented drafts offline")
    p.add_argument("--bundle",type=Path,help="local Tectonic bundle")
    p.add_argument("--capture",type=Path,help="write new evidence to an unused path")
    args=p.parse_args()
    require(not args.bundle or args.prove,"--bundle needs --prove")
    require(not args.capture or (args.prove and not args.write and not args.capture.exists()),
            "--capture needs --prove and an unused path, without --write")
    rows=values()
    proof=prove(rows,args.bundle) if args.prove else decode(FILE.read_bytes())
    mapped=ledger(rows,proof)
    if args.pdf or args.prove:
        read_values(mapped,proof)
        print("Read every marked value from the corresponding region of the supplied PDFs.")
    if args.capture:
        with args.capture.open("xb") as f:
            f.write(pretty(proof))
    else:
        require(pretty(proof)==FILE.read_bytes(),"printed position evidence changed")
        render(CSV,tabulate(mapped),args.write)
    print(len(mapped),"source positions matched to the printed edition.")


if __name__=="__main__":
    main()
