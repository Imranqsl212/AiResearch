"""Check editorial export invariants. Visual inspection and author review remain necessary."""
from collections import Counter
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from .tables import compile_text,ROOT

OUT = ROOT/"output"
SOURCE = ROOT/"manuscript"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/package/2006/relationships}"


def require(predicate,msg):
    if not predicate:
        raise ValueError(msg)


def numbered(prefix,blocks):
    return [int(re.match(re.escape(prefix)+r" (\d+)\.",s)[1]) for s in blocks if s.startswith(prefix+" ")]


def editorial(text):
    require(text==compile_text(),"recompile the manuscript")
    require(not re.search(r"\{\{|\}\}|\b(?:TODO|FIXME|TBD)\b",text),"unfinished reference")
    title = text.splitlines()[0].removeprefix("# ")
    require(20<len(title)<250,"title")
    running = re.search(r"\*\*(?:Short|Running) title\.?\*\*\s*(.+)",text)[1]
    require(len(running)<40,"short title")
    a = text.split("## Abstract\n\n",1)[1].split("\n\n",1)[0]
    require(100<=len(a.split())<=300 and "[" not in a and "\n" not in a,"abstract")
    words = re.search(r"\*\*Keywords\.?\*\*\s*(.+)",text)[1].split(",")
    require(1<=len(words)<=7,"keywords")
    main,after = text.split("## References\n\n")
    refs,extra = after.split("## Supporting information\n\n")
    refnums = [int(x) for x in re.findall(r"(?m)^(\d+)\. ",refs)]
    require(refnums==list(range(1,len(refnums)+1)),"reference numbering")
    first = {}
    for cite in re.findall(r"\[([\d, –-]+)\]",main):
        for atom in cite.replace("–","-").split(","):
            a1,*a2 = map(int,atom.split("-"))
            for n in range(a1,(a2 or [a1])[0]+1):
                first.setdefault(n,len(first)+1)
    require(list(first)==refnums,"reference omission or order "+str(list(first)))
    require("**S1 File." in extra and "S1 File" in main,"supplement")
    require((OUT/"S1_File.zip").stat().st_size<10_000_000,"large supplement")
    blocks = text.strip().split("\n\n")
    figs = numbered("**Fig",blocks)
    tabs = numbered("**Table",blocks)
    require(figs==[1,2,3] and tabs==list(range(1,len(tabs)+1)),"figure or table order")
    for i,b in enumerate(blocks):
        if b.startswith(("**Fig ","**Table ")):
            key = b[2:].split(".")[0]
            require(key in blocks[i-1],"need a preceding callout for "+key)
            if b.startswith("**Table "):
                require(blocks[i+1].startswith("| "),"missing table")
    print(len(a.split()),"abstract words,",len(words),"keywords,",len(refnums),"references,",
          len(tabs),"tables,",len(figs),"figures.")
    return title,blocks


def extract(node):
    return "".join(t.text or "" for t in node.iter(W+"t"))


def docx(path,title,blocks,vector=False):
    with ZipFile(path) as package:
        require(package.testzip() is None,"Word archive")
        doc = ET.fromstring(package.read("word/document.xml"))
        markup = package.read("word/document.xml")
        require(b"/Users/" not in markup and b"w:del " not in markup and b"w:ins " not in markup,
                "local details or tracked changes")
        options = doc.find(".//"+W+"lnNumType")
        require(options is not None and options.get(W+"restart")=="continuous","line numbering")
        require(not any(n.startswith("word/media/") for n in package.namelist()),"separate figures")
        styles = ET.fromstring(package.read("word/styles.xml"))
        normal, = [n for n in styles.iter(W+"style") if n.get(W+"styleId")=="Normal"]
        require(normal.find(".//"+W+"spacing").get(W+"line")=="480","double spacing")
        links = ET.fromstring(package.read("word/_rels/document.xml.rels"))
        actual = [x.get("Target") for x in links.iter(R+"Relationship") if x.get("TargetMode")=="External"]
        expected = set(re.findall(r"\]\((https://[^)]+)\)","\n".join(blocks)))
        require(set(actual)==expected,"reference hyperlinks")
        cells = []
        for t in doc.iter(W+"tbl"):
            cells.append([[extract(c) for c in r.findall(W+"tc")] for r in t.findall(W+"tr")])
        tables = []
        for block in blocks:
            if block.startswith("| "):
                tables.append([[c.strip() for c in row.strip("|").split("|")]
                               for i,row in enumerate(block.splitlines()) if i!=1])
        require(cells==tables,"exported table values")
        source = []
        for block in blocks:
            if block.startswith("| "):
                continue
            line = re.sub(r"\[([^]]+)\]\(https://[^)]+\)",r"\1",block)
            source.append(line.lstrip("# ").replace("**","").replace(chr(96),""))
        actual = [extract(x) for x in doc.find(W+"body").findall(W+"p") if extract(x)]
        if vector:
            source.append("Figure legends")
            require(actual.index("Figure legends")>actual.index("References"),"list of figure legends")
            require(Counter(source)==Counter(actual),"Vector manuscript text")
        else:
            require(source==actual,"PLOS manuscript text")
        require(actual[0]==title,"lost title")
    print(path.name,"matches the text, tables and external links.")


if __name__=="__main__":
    text = (SOURCE/"article.md").read_text()
    title,parts = editorial(text)
    docx(OUT/"Manuscript.docx",title,parts)
    docx(OUT/"Vector/Manuscript_Vector.docx",title,parts,True)
