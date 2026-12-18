"""One content model for the technical supplement, Markdown and both PDF copies."""
import csv
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from hashlib import sha256
import gzip
import json
from pathlib import Path
from functools import lru_cache

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OLDER = ROOT.parent/"astra_next"
TEXT = ROOT/"text"
SERIES = ("pickrelease_t", "release_t", "release_t_read",
          "pickrelease_m", "release_m", "release_m_read", "release_c", "release_c_read")
COMPLETE = SERIES[:6]
RAW = ("pickrelease_t", "release_t", "pickrelease_m", "release_m")
LABELS = dict(zip(SERIES, ("Qwen3 A/B", "Qwen3 lit.", "Qwen3 rec.", "Ministral A/B",
                           "Ministral lit.", "Ministral rec.", "Coder lit.", "Coder rec.")))
Q, L, REC, M, ML, MR, C, CR = SERIES


def require(ok, why):
    if not ok:
        raise ValueError("Supplement check failed for "+str(why))


@lru_cache(None)
def read(name):
    """File paths in evidence notes are relative to the journal directory."""
    source = ROOT/name
    raw = source.read_bytes()
    if name.endswith(".gz"):
        raw = gzip.decompress(raw)
        name = name[:-3]
    if name.endswith(".csv"):
        return list(csv.DictReader(raw.decode("utf-8").splitlines()))
    if name.endswith(".json"):
        return json.loads(raw)
    if name.endswith(".jsonl"):
        return [json.loads(line) for line in raw.splitlines()]
    return raw.decode("utf-8")


def tab(source):
    return read("results/"+source+".csv")


def result(source="summary"):
    return read("results/"+source+".json")


def study(name):
    return read("../astra_next/"+name)


def text_file(name):
    return read("text/"+name)


def percent(x, base=None, digits=2):
    if x is None:
        return "—"
    x = Fraction(str(x))
    if base is not None:
        require(base, "percentage denominator")
        x /= base
    return f(100*x, digits)


def f(value, digits=2):
    number = Fraction(str(value))
    dec = Decimal(number.numerator)/Decimal(number.denominator)
    rounded = dec.quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP)
    return format(rounded if rounded else abs(rounded), f".{digits}f")


def interval(bounds, digits=2):
    a, b = (f(v, digits) for v in bounds)
    return "["+a+", "+b+"]"


def cell_bounds(bounds):
    return "–".join(map(str, bounds))


def paired(records, a, b):
    values = [r for r in records if r[a] == b]
    require(len(values) == 1, (a, b))
    return values[0]


def short_date(s):
    return s.replace("T", " ").split(".")[0].removesuffix("+00:00")


def data_digest(source):
    return sha256((ROOT/source).read_bytes()).hexdigest()


@dataclass
class Page:
    key: str
    section: str
    title: str
    lead: str
    sources: list
    blocks: list = field(default_factory=list)

    def add(self, kind, **content):
        self.blocks.append(dict(kind=kind, **content))

    def p(self, text):
        self.add("paragraph", text=text)

    def h(self, text):
        self.add("heading", text=text)

    def note(self, text):
        self.add("note", text=text)

    def code(self, *lines):
        self.add("code", lines=list(lines))

    def table(self, title, header, rows, widths, left=1, note="", rules=(), density="normal"):
        data = [[str(x) for x in row] for row in rows]
        require(title and data and all(len(row) == len(header) == len(widths) for row in data),
                (self.key, title, "shape"))
        require(all(w > 0 for w in widths) and 0 <= left <= len(widths) and
                density in ("normal", "compact", "spaced"), (self.key, "columns"))
        self.add("table", title=title, header=header, rows=data, widths=widths, left=left,
                 description=note, rules=list(rules), density=density)

    def link(self, title, entries):
        self.add("links", title=title, entries=entries)


def index_by_key(pages):
    by_id = {p.key: "S"+str(n) for n, p in enumerate(pages, 1)}
    require(len(by_id) == len(pages), "duplicate page")
    return by_id


def md_cell(value):
    return value.replace("|", r"\|").replace("\n", " ")


def markdown(pages):
    numbers = index_by_key(pages)
    meta = text_file("metadata.json")
    lines = ["# Technical supplement", "", meta["title"], ""]
    for page in pages:
        lines.extend([f'<a id="{page.key}"></a>', "",
                      f"## {numbers[page.key]}. {page.title}", "", page.lead, ""])
        for block in page.blocks:
            kind = block["kind"]
            if kind == "heading":
                lines.append("### "+block["text"])
            elif kind == "paragraph":
                lines.append(block["text"])
            elif kind == "note":
                lines.append("> "+block["text"])
            elif kind == "code":
                lines.extend(["~~~text", *block["lines"], "~~~"])
            elif kind == "links":
                lines.extend(["### "+block["title"], ""])
                for key, label in block["entries"]:
                    lines.append(f"* [{numbers[key]} · {label}](#{key})")
            elif kind == "table":
                lines.extend(["**"+block["title"]+"**", ""])
                header = block["header"]
                ruler = ["---" if j < block["left"] else "---:" for j in range(len(header))]
                for row in (header, ruler, *block["rows"]):
                    lines.append("| "+" | ".join(map(md_cell, row))+" |")
                if block["description"]:
                    lines.extend(["", block["description"]])
            else:
                raise ValueError(kind)
            lines.append("")
        for src in page.sources:
            page_path = ROOT/src
            require(page_path.is_file(), (page.key, src))
        if page.sources:
            lines.extend(["Evidence · "+" · ".join(f"[{s}](../{s})" for s in page.sources), ""])
    return "\n".join(lines).rstrip()+"\n"
