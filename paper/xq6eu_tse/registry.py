"""Read the BibTeX entries back against selected registry fields, offline.

Optional --collect requests only the DOIs already in this edition and three
related DOI links from the previous paper. It never follows redirects. Raw
responses can include extra metadata. Retain only the relevant public fields.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from records import HERE, ROOT, SRC, decode, instant, render, require, sha, tabulate, wire

RECEIPT = HERE/"evidence/registry.jsonl"
TITLE_CHECK = HERE/"evidence/subtitles.jsonl"
CONFERENCE = HERE/"evidence/conferences.jsonl"
ADDITIONS = ("staats","maton","yin","liuorder","defer")
PRIOR = {"earlier_scam":"10.1109/SCAM59687.2023.00030",
         "earlier_mining":"10.1145/2597073.2597074",
         "earlier_duplicates":"10.1145/3133908"}


def parse_entries(source):
    """Read just the strict single-line field format used in references.bib."""
    entries = {}
    for block in source.strip().split("\n\n"):
        first, *rows, last = block.splitlines()
        pair = re.fullmatch(r"@([a-z]+)\{([a-z0-9_]+),", first)
        require(pair and last == "}" and rows, "unexpected entry")
        kind, name = pair.groups()
        require(name not in entries, "duplicate entry " + name)
        fields = {"kind":kind}
        for index, row in enumerate(rows):
            m = re.fullmatch(r"  ([a-zA-Z]+) = \{(.+)\}(,?)", row)
            require(m and (index+1 < len(rows)) == bool(m[3]), "field formatting")
            field, value, _ = m.groups()
            require(field not in fields, "duplicate field "+field)
            if field == "title":
                require(value[0]+value[-1] == "{}", "protected title")
                value = value[1:-1]
            if field != "url":
                value = re.sub(r"\\([&#_%])", r"\1", value).replace(chr(96)*2,"“").replace("''","”")
                value = value.replace(r"{\'c}","ć")
                if field == "title":
                    value = value.replace("--","–")
            fields[field] = value
        require(set(fields) >= {"author","year","title","url"}, "missing bibliographic fields")
        entries[name] = fields
    return entries


def identifiers(entries):
    """The initial DOI panel includes He et al.'s archive, checked alongside the issued record."""
    found = {}
    for key, record in entries.items():
        if key=="trap":
            require(record.get("doi")=="10.18653/2026.emnlp-main.157" and
                    record.get("eprint")=="2610.05170", "separate He identifiers")
            found[key] = "10.48550/arXiv."+record["eprint"]
        elif "doi" in record:
            found[key] = record["doi"]
        elif record.get("note","").startswith("Preprint DOI "):
            found[key] = record["note"].removeprefix("Preprint DOI ")
    require(entries.keys() - found.keys() == {"pragml","mck","selcode","franc"} and
            set(ADDITIONS)<=found.keys() and len(found.keys()-set(ADDITIONS))==38,
            "DOI coverage")
    old = (ROOT/SRC/"article.md").read_text(encoding="utf8")
    require(all("https://doi.org/"+k in old for k in PRIOR.values()), "earlier identifiers")
    found.update(PRIOR)
    require(len({s.casefold() for s in found.values()}) == len(found), "duplicate identifier")
    return dict(sorted(found.items()))


def agency(doi):
    require(re.fullmatch(r"10\.[0-9]+/[A-Za-z0-9._/-]+", doi) and ".." not in doi, "DOI")
    return "DataCite" if doi.startswith(("10.48550/","10.17605/")) else "Crossref"


def pick(obj, keys):
    return {k:obj[k] for k in keys.split() if obj.get(k) is not None}


def project(raw, doi):
    data = decode(raw)
    if agency(doi) == "Crossref":
        item = data["message"]
        require(item["DOI"].casefold() == doi.casefold(), "resolved DOI")
        entry = pick(item, "DOI title subtitle type container-title issued published-print published-online "
                           "publisher edition-number page article-number issue volume")
        entry["author"] = [pick(a, "given family") for a in item["author"]]
    else:
        item = data["data"]["attributes"]
        require(item["doi"].casefold() == doi.casefold(), "resolved DOI")
        entry = pick(item, "doi publicationYear publisher version")
        entry["titles"] = [pick(t,"title") for t in item["titles"]]
        entry["creators"] = [pick(a,"givenName familyName" if a.get("familyName") else "name")
                             for a in item["creators"]]
    return entry


def collect(links, path):
    with path.open("xb") as fp:
        for k, doi in links.items():
            service = agency(doi)
            base = ("https://api.datacite.org/dois/" if service=="DataCite"
                    else "https://api.crossref.org/works/")
            stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
            raw = subprocess.check_output(["/usr/bin/curl","-q","--proto","=https","--silent",
                                           "--show-error","--fail","--connect-timeout","10","--max-time","25",
                                           "--max-filesize","1048576",base+doi], timeout=30)
            obs = dict(key=k,doi=doi,service=service,at=stamp,bytes=len(raw),sha256=sha(raw),
                       fields=project(raw, doi))
            fp.write(wire(obs)+b"\n")
            fp.flush()
            print(k, service, len(raw), flush=True)
            time.sleep(1)


# Independent of the bibliography generator. Preserve both years.
PROCEEDINGS = {
    "ambig": ("International Conference on Learning Representations", "2026", None),
    "zheng": ("International Conference on Learning Representations", "2024", None),
    "prag": ("Advances in Neural Information Processing Systems", "2020", "33"),
    "evalplus": ("Advances in Neural Information Processing Systems", "2023", "36"),
    "trap": ("Proceedings of the 2026 Conference on Empirical Methods in Natural Language Processing",
             "2026", None),
}


def check_fields(k, bib, response):
    if response["service"] == "Crossref":
        f = response["fields"]
        venue = f["container-title"][0]
        date = f["issued"]["date-parts"][0][0]
        authors = [r["family"]+", "+r["given"] for r in f["author"]]
        require(f["DOI"].casefold() == response["doi"].casefold(), "Crossref DOI")
        title = ": ".join([*f["title"],*f.get("subtitle",[])])
        require(bib["title"] == title and bib["year"]==str(date), "title or year "+k)
        kind, place = {"journal-article":("article","journal"),
                       "proceedings-article":("inproceedings","booktitle"),
                       "book":("book","series")}[f["type"]]
        require(bib["kind"] == kind and bib[place] == venue, "publication outlet "+k)
        if kind == "book":
            require(bib["publisher"] == f["publisher"], "publisher")
        for name, field in (("volume","volume"),("number","issue")):
            require(bib.get(name) == f.get(field), "journal field "+k)
        if f.get("article-number"):
            require(bib["note"]=="Art. "+str(f["article-number"]), "article ID "+k)
        else:
            require(bib.get("pages","").replace("--","-")==f.get("page",""), "pages "+k)
        scope = "issued record"
    else:
        f = response["fields"]
        date = f["publicationYear"]
        require(f["doi"].casefold() == response["doi"].casefold(), "DataCite DOI")
        require(bib["title"] == f["titles"][0]["title"], "archive title "+k)
        authors = []
        for a in f["creators"]:
            if "familyName" in a:
                authors.append(a["familyName"]+", "+a["givenName"])
            else:
                require(k=="osf" and a["name"]=="Imran Zakirov", "unknown creator")
                authors.append("Zakirov, Imran")
        if k in PROCEEDINGS:
            venue, year, volume = PROCEEDINGS[k]
            require((bib["booktitle"],bib["year"],bib.get("volume")) == (venue,year,volume)
                    and bib["kind"] == "inproceedings" and date <= int(year), "preprint vs proceedings")
            scope = "preprint DOI with separate conference citation"
        elif k=="libbench":
            require(bib["year"]==str(date)=="2026" and bib["kind"]=="misc" and
                    bib["howpublished"]=="Accepted at NeurIPS, Evaluations and Datasets Track"
                    and bib["note"]=="Preprint DOI "+response["doi"] and
                    not {"pages","volume","doi","booktitle"}.intersection(bib),
                    "preprint and acceptance")
            scope = "preprint DOI with separate conference program"
        else:
            require(bib["howpublished"]==f["publisher"] and bib["year"]==str(date)
                    and bib["kind"]=="misc", "archive date or publisher")
            scope = "registration" if k=="osf" else "preprint"
        if k != "osf":
            item = f["doi"].lower().removeprefix("10.48550/arxiv.")
            versioned = item+"v"+str(f["version"])
            require(f["publisher"] == "arXiv" and bib["eprint"] == item, "eprint "+k)
            if k not in PROCEEDINGS and k!="libbench":
                require(bib["note"]=="arXiv:"+versioned, "preprint version "+k)
            if k in ("trap","libbench"):
                require(versioned=={"trap":"2610.05170v1","libbench":"2606.25402v2"}[k]
                        and bib["archivePrefix"]=="arXiv", "cited preprint version")
            if bib["url"].startswith("https://arxiv.org/abs/"):
                require(bib["url"].split("/")[-1] in (item,versioned), "linked version "+k)
    require(bib["author"].split(" and ") == authors, "author order "+k)
    return scope, len(authors), date


def check_earlier(k, response, text):
    f, doi = response["fields"], response["doi"]
    require(f["DOI"].casefold() == doi.casefold() and PRIOR[k] == doi, "archival DOI")
    cited, = (line for line in text.splitlines() if "https://doi.org/"+doi in line)
    title = f["title"][0].casefold()
    year = f["issued"]["date-parts"][0][0]
    require(title in cited.casefold() and str(year) in cited, "earlier title or date")
    byline = cited.casefold().split(title)[0]
    names = [a["family"].casefold() for a in f["author"]]
    printed = names[:6] if k=="earlier_duplicates" else names
    require(all(n in byline for n in printed), "earlier byline")
    order = sorted(range(len(printed)),key=lambda i:byline.index(printed[i]))
    if k=="earlier_mining":
        require(order == [0,3,1,4,2,5], "earlier author order differs from documented discrepancy")
        scope = "earlier order differs from Crossref"
    elif k=="earlier_duplicates":
        require(order == list(range(6)) and "et al." in byline, "abbreviated authors")
        scope = "earlier first six surnames"
    else:
        require(order == list(range(len(names))), "earlier author order")
        scope = "earlier family names"
    return scope, len(printed), year


def title_fields(records, path=TITLE_CHECK):
    """Preserve historical receipts verbatim and check subtitles separately."""
    fields = {r["key"]:r for r in records if r["service"]=="Crossref" and r["key"] not in PRIOR}
    check = list(map(decode,path.read_bytes().splitlines()))
    # The ICSE NIER entry was checked after the first signature list was sealed.
    # Accept a full sorted replay or the original ordered panel plus that record.
    require([r["key"] for r in check] in (sorted(fields),sorted(set(fields)-{"defer"})+["defer"])
            and len(check)==len(fields),"subtitle inventory")
    prev = None
    for row in check:
        name = row["key"]
        saved = fields[name]
        when = instant(row["at"])
        require((prev is None or prev<=when) and row["doi"]==saved["doi"] and
                row["title"]==saved["fields"]["title"] and 0<row["bytes"]<=1048576 and
                re.fullmatch("[a-f0-9]{64}",row["sha256"]),"title receipt "+name)
        extra = row["subtitle"]
        require(isinstance(extra,list) and len(extra)<=1 and all(type(x) is str and x.strip()
                for x in extra) and extra==saved["fields"].get("subtitle",extra),"subtitle "+name)
        prev = when
    return {r["key"]:r["subtitle"] for r in check}


def conference_fields(entries, path=CONFERENCE):
    """Read only factual metadata about two later conference confirmations."""
    issued, poster = map(decode,path.read_bytes().splitlines())
    require(instant(issued["at"]) <= instant(poster["at"]) and
            all(type(r["bytes"]) is int and 0<r["bytes"]<=1048576 and
                re.fullmatch("[a-f0-9]{64}",r["sha256"]) for r in (issued,poster)), "conference receipts")
    h = entries["trap"]
    require((issued["key"], issued["service"]) == ("trap","Crossref") and
            h["doi"]==issued["doi"]=="10.18653/2026.emnlp-main.157" and
            h["url"]=="https://aclanthology.org/2026.emnlp-main.157/" and
            issued["fields"]["subtitle"]==[] and h["pages"]=="3613--3637", "EMNLP record")
    require(check_fields("trap",h,issued)==("issued record",5,2026), "EMNLP identity")
    lib = entries["libbench"]
    f = poster["fields"]
    authors = [a.split(", ") for a in lib["author"].split(" and ")]
    require((poster["key"],poster["service"])==("libbench","NeurIPS") and
            poster["url"]==lib["url"]=="https://neurips.cc/virtual/2026/poster/139459" and
            f["creditText"]=="NeurIPS "+lib["year"] and f["name"]==lib["title"] and
            f["datePublished"].startswith(lib["year"]+"-") and
            authors[-1]==["van Deursen","Arie"] and len(authors)==5 and
            f["authors"]==[given+" "+family for family,given in authors[:-1]]+["Arie v Deursen"],
            "NeurIPS poster metadata")


def evaluate(entries, path):
    expected = identifiers(entries)
    conference_fields(entries)
    old = (ROOT/SRC/"article.md").read_text(encoding="utf8")
    records = list(map(decode,path.read_bytes().splitlines()))
    # Append new receipts without rewriting the December 26 observations.
    extension = ("askassume", "howard", "libbench", "ordera", "specpath", "letier", "dongvoi")+ADDITIONS
    initial = sorted(set(expected).difference(extension))
    observed = [r["key"] for r in records]
    require(set(extension) <= set(expected) and observed in (initial + list(extension), list(expected)),
            "registry order or coverage")
    subtitles = title_fields(records)
    report = []
    prev = None
    for i,r in enumerate(records,1):
        k, doi = r["key"], r["doi"]
        when = instant(r["at"])
        require((prev is None or prev<=when) and r["service"]==agency(doi)
                and doi == expected[k] and 0<r["bytes"]<=1048576
                and re.fullmatch("[a-f0-9]{64}",r["sha256"]), "receipt "+k)
        prev = when
        earlier=k in PRIOR
        record = dict(r,fields=dict(r["fields"],subtitle=subtitles[k])) if k in subtitles else r
        scope,n,year = check_earlier(k,r,old) if earlier else check_fields(k,entries[k],record)
        report.append(dict(key=k,edition="earlier" if earlier else "journal",doi=doi,
                           service=r["service"],checked_names=n,scope=scope,registry_year=year,
                           cited_year=year if earlier else entries[k]["year"],line=i,
                           receipt_sha256=sha(wire(r))))
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    actions=p.add_mutually_exclusive_group()
    actions.add_argument("--write",action="store_true")
    actions.add_argument("--collect",type=Path,help="optional network capture, requires a new destination")
    args=p.parse_args()
    entries=parse_entries((HERE/"references.bib").read_text(encoding="utf8"))
    if args.collect:
        collect(identifiers(entries),args.collect)
    rows=evaluate(entries,args.collect or RECEIPT)
    if not args.collect:
        render(HERE/"results/registry.csv",tabulate(rows),args.write)
    print("DOI metadata checks",len(rows)-len(PRIOR),"journal entries and",len(PRIOR),"earlier references.")
    print("Separate publication checks: EMNLP proceedings DOI and NeurIPS poster listing.")
    print("The 2014 mining paper has a different author order in the earlier draft.")


if __name__=="__main__":
    main()
