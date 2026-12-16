"""Check the delivered slides against the recorded choices using only Python 3.11."""
from argparse import ArgumentParser
from fractions import Fraction
from io import BytesIO
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from .evidence import HERE, require, report

NS = {
    "a":"http://schemas.openxmlformats.org/drawingml/2006/main",
    "c":"http://schemas.openxmlformats.org/drawingml/2006/chart",
    "p":"http://schemas.openxmlformats.org/presentationml/2006/main",
}


def xml(archive, name):
    return ET.fromstring(archive.read(name))


def text(node):
    return "".join(t.text or "" for t in node.findall(".//a:t",NS))


def chart_data(data):
    L = data["letters"]
    E = L["evidence"]
    M = data["migration"]
    series = []
    for label,name in (("Explicit order","direct"),("Inference","evidence")):
        success = L[name]["correct"]
        series.append((label,[Fraction(a,b) for a,b in zip(success,L["denominators"],strict=True)]))
    yield 3, ["240 prompts","120 opposite pairs","60 installations"], series
    groups = E["same"],E["both_wrong"],E["correct"][1]
    yield 4, ["Same reply","Both wrong","Both right"], [
        ("Share of pairs",[Fraction(value,sum(groups)) for value in groups])]
    rules = ("Fixed choice","Correct probabilities","Reversed probabilities")
    yield 6, ["All 56 comparisons","14 require opposite files","42 other comparisons"], [
        (label,[Fraction(M[k]["totals"][i],M[k]["n"]) for k in ("all","opposite","remaining")])
        for i,label in enumerate(rules)]


def verify_chart(deck, n, page, categories, expected):
    prefix = f"ppt/slides/charts/chart{n}.xml"
    source = f"ppt/embeddings/chart-data-snapshot-{n:03}.xlsx"
    doc = xml(deck,prefix)
    refs = xml(deck,f"ppt/slides/_rels/slide{page}.xml.rels")
    require(any(r.get("Target","").endswith(f"charts/chart{n}.xml") for r in refs),
            ("missing chart",page))
    rels = xml(deck,f"ppt/slides/charts/_rels/chart{n}.xml.rels")
    require(any(r.get("Target","").endswith(source.removeprefix("ppt/")) for r in rels),
            ("wrong sheet",page))
    with ZipFile(BytesIO(deck.read(source))) as book:
        sheet = xml(book,"xl/worksheets/sheet1.xml")
    cells = {x.get("r"):"".join(x.itertext()) for x in sheet.iter() if x.tag.endswith("}c")}
    require(cells["A6"].startswith("Source: Can a Model Infer a Requested Default?") and
            ("results/holdout.csv" if page==6 else "results/matched.csv") in cells["A6"],
            ("source credit",page))
    require(not any(t.tag.endswith("}f") for t in sheet.iter()),"literal chart data expected")
    series = doc.findall(".//c:barChart/c:ser",NS)
    points = 0
    for i,(group,(name,values)) in enumerate(zip(series,expected,strict=True)):
        cat_col, val_col = chr(65+2*i),chr(66+2*i)
        require(group.findtext("c:tx/c:v",namespaces=NS)==cells[val_col+"1"]==name, "series title")
        for col, part, values0 in ((cat_col,"cat",categories),(val_col,"val",values)):
            side = group.find("c:"+part,NS)
            address = side.findtext(".//c:f",namespaces=NS)
            require(address.endswith("!$"+col+"$2:$"+col+"$4"), ("chart data range",address))
            pairs = side.findall(".//c:pt",NS)
            for j,(node,desired) in enumerate(zip(pairs,values0,strict=True)):
                actual = node.findtext("c:v",namespaces=NS)
                embedded = cells[col+str(j+2)]
                require(int(node.get("idx"))==j, "nonsequential category")
                if part=="cat":
                    require(actual==embedded==desired, (actual,embedded,desired))
                else:
                    # Excel has finite decimal precision. Check the full underlying share
                    # to half the smallest stored decimal, before slide display rounding.
                    require(Fraction(actual)==Fraction(embedded) and
                            abs(Fraction(actual)-desired)<=Fraction(1,2*10**10),
                            ("wrong figure",page,desired,actual,embedded))
                    points += 1
    return points


def notes(deck, i):
    root = xml(deck,f"ppt/notesSlides/notesSlide{i}.xml")
    paras = root.findall(".//p:txBody/a:p",NS)
    values = [text(p) for p in paras]
    require(values[0]=="Notes" and values.count("Sources")==1, ("notes",i))
    k = values.index("Sources")
    require(k>=4 and values[k-2:k]==["",""] and values[k+1:], ("note sections",i))
    for j,p in enumerate(paras):
        if j in (0,k):
            B = p.find(".//a:rPr",NS)
            require(B is not None and B.get("b")=="1" and
                    p.find(".//a:buChar",NS) is None, "bold notes heading")
        elif values[j]:
            require(p.find(".//a:buChar",NS) is not None, "note bullet")
    return values


def verify(path):
    data = report()
    require(data==json.loads((HERE/"evidence.json").read_bytes()), "talk data")
    with ZipFile(path) as deck:
        require(not deck.testzip() and len(set(deck.namelist()))==len(deck.namelist()),"archive")
        for pattern,n in ((r"ppt/slides/slide\d+\.xml",7),(r"ppt/embeddings/.*\.xlsx",3),
                          (r"ppt/notesSlides/notesSlide\d+\.xml",7)):
            require(sum(bool(re.fullmatch(pattern,x)) for x in deck.namelist())==n,pattern)
        pages = {}
        for i in range(1,8):
            page = xml(deck,f"ppt/slides/slide{i}.xml")
            pages[i] = text(page)
            notes(deck,i)
            require(len(page.findall(".//a:tbl",NS))==int(i in (2,5)),("native table",i))
            require(len(page.findall(".//c:chart",NS))==int(i in (3,4,6)),("native chart",i))
        for i,phrases in {
            2:("9 times in 10","1 time in 10","A, switch to False","B, keep True"),
            3:("50 of 60","all four optimal inferences at none","after collection"),
            4:("107 of 120","1 of 60"),
            5:("All four","Only two",*data["buffer"]["bytes_by_setting"]["bytes"]),
            6:("14 of 56","25%","15%","35%","No model saw"),
            7:("no collected responses",),
        }.items():
            require(all(s in pages[i] for s in phrases), ("stale takeaway",i))
        total = sum(verify_chart(deck,n,*args) for n,args in enumerate(chart_data(data),1))
        require(total==18,"chart count")
    print(f"Checked 7 slides and note sections, 2 tables and {total} plotted values in 3 chart workbooks.")


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("path",nargs="?",type=Path,default=HERE/"default-decisions.pptx")
    verify(cli.parse_args().path)
