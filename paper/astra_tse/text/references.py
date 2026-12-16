"""Use one ordered bibliography for PDF, Markdown and the portable BibTeX file."""
import json
import re

from .measures import ROOT, require

BIB = ROOT / "reference/literature.json"
ESCAPES = {"&": r"\&", "%": r"\%", "_": r"\_", "#": r"\#", "{": r"\{", "}": r"\}",
           "~": r"\textasciitilde{}", "^": r"\textasciicircum{}", "$": r"\$",
           "“": chr(96)*2, "”": "''", "’": "'", "á": r"\'{a}", "é": r"\'{e}", "ü": r'\"{u}',
           "\\": r"\textbackslash{}", "–": "--", "−": r"\ensuremath{-}"}


def escape(txt):
    return "".join(ESCAPES.get(c, c) for c in txt)


def url(text):
    require(re.fullmatch(r"https://[^\s{}\\]+", text), "URL " + text)
    return text.replace("%", r"\%").replace("#", r"\#")


def short_name(record):
    given, family = record
    forms = []
    for term in given.split():
        forms.append("-".join(p[0].upper() + "." for p in term.split("-") if p))
    return " ".join([*forms, family])


def byline(data):
    if "org" in data:
        return data["org"]
    names = [short_name(author) for author in data["authors"]]
    if len(names) > 6:
        return names[0]+" et al."
    if len(names) == 1:
        return names[0]
    join = ", and " if len(names) > 2 else " and "
    return ", ".join(names[:-1]) + join + names[-1]


def entry(data):
    """The link resolves to the record or full text. DOIs also ship as plain metadata."""
    names = byline(data)
    title = data["title"]
    link = data["url"]
    if "doi" in data and not link.startswith("https://aclanthology.org"):
        link = "https://doi.org/" + data["doi"]
    fields = []
    if data["kind"] == "online":
        fields.extend(["Online", "accessed Dec. 16, 2026"])
    elif data.get("preprint"):
        fields.extend(["arXiv:"+data["preprint"], "preprint", str(data["year"])])
    else:
        fields.append(data["short"])
        if "status" in data:
            fields.append(data["status"])
        if "volume" in data:
            fields.append("vol. "+data["volume"])
        if "number" in data:
            fields.append("no. "+data["number"].replace("-", "–"))
        if "pages" in data:
            fields.append("pp. "+data["pages"].replace("-", "–"))
        if "article" in data:
            fields.append("Art. no. "+data["article"])
        fields.append(str(data["year"]))
    text = names + ", “[" + title + "](" + link + "),” " + ", ".join(fields) + "."
    tex_fields = [escape(k) for k in fields]
    if "venue" in data:
        tex_fields[0] = r"\emph{" + tex_fields[0] + "}"
    quoted = title.replace("“", chr(96)).replace("”", "'")
    tex = (escape(names + ", “") + r"\href{" + url(link) + "}{" + escape(quoted) +
           "}," + "'' " + ", ".join(tex_fields) + ".")
    if data["kind"] == "online":
        tex += r" \url{" + link + "}."
    elif "doi" in data:
        # Preserve a printed identifier in addition to the clickable title.
        tex += r" DOI \nolinkurl{" + data["doi"] + "}."
        text += " DOI " + data["doi"] + "."
    return text, tex, link


def bib_record(key, data):
    fields = {}
    if "org" in data:
        fields["author"] = "{"+data["org"]+"}"
    else:
        fields["author"] = " and ".join(f"{last}, {first}" for first, last in data["authors"])
    fields["title"] = "{" + escape(data["title"]) + "}"
    if "venue" in data:
        fields["journal" if data["kind"] == "article" else "booktitle"] = data["venue"]
    for item in ("volume", "number", "pages", "year", "doi", "url"):
        if item in data:
            content = str(data[item])
            fields[item] = content.replace("-", "--") if item in ("pages", "number") else content
    if "article" in data:
        fields["eid"] = data["article"]
    if "accessed" in data:
        fields["note"] = "Accessed December 16, 2026"
    if "status" in data:
        fields["note"] = data["status"].capitalize()
    if "preprint" in data:
        fields["archivePrefix"] = "arXiv"
        fields["eprint"] = data["preprint"]
    kind = data["kind"].replace("online", "misc")
    lines = [f"  {k} = {{{v}}}" for k, v in fields.items()]
    return f"@{kind}{{{key},\n" + ",\n".join(lines) + "\n}"


def records():
    refs = json.loads(BIB.read_bytes())
    for id_, x in refs.items():
        require(id_.isalnum() and x["title"] and x.get("authors", x.get("org")), "reference " + id_)
        require(x.get("year") or x.get("accessed") == "2026-12-16", "date " + id_)
        if "doi" in x:
            require(re.fullmatch(r"10\.\d{4,9}/[\w./-]+", x["doi"]), "DOI " + id_)
    require(len({m["title"] for m in refs.values()}) == len(refs), "duplicate reference")
    return refs
